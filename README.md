# Cold Start Optimization for Serverless Functions (Knative & Kubernetes)

An experimental study and implementation of serverless **cold start optimization** on Kubernetes using **Knative Serving**, **Kourier**, **Prometheus**, and **Grafana**, featuring a CPU-bound image resizing microservice implemented in both **Python (Flask + OpenCV)** and **Go**.

---

## 📁 Repository Structure

```text
coldstart-opt/
├── app/                               # Application variants & container builds
│   ├── python/
│   │   ├── app.py                     # Flask + OpenCV image resizer (with SIGTERM handling)
│   │   ├── Dockerfile                 # Baseline unoptimized Python Dockerfile
│   │   └── Dockerfile.optimized       # Optimized Python slim Dockerfile
│   └── go/
│       ├── main.go                    # Lightweight Go image resizer
│       └── Dockerfile                 # Multi-stage Go + Alpine Dockerfile (~12 MB)
├── k8s/                               # Kubernetes & Knative manifests
│   ├── service.yaml                   # Knative Service (scale-to-zero enabled)
│   └── monitoring/                    # Prometheus & Grafana observability manifests
│       ├── grafana-dashboard.yaml
│       ├── image-resizer-dashboard.yaml
│       ├── knative-monitor-scrape.yaml
│       ├── knative-monitor.yaml
│       └── prometheus-rule.yaml
├── scheduler/                         # Predictive pre-warming controller
│   └── predictive_scheduler.py        # Polls Prometheus RPS and adjusts Knative minScale
├── scripts/                           # Deployment, demo & monitoring helpers
│   ├── deploy.sh                      # Builds image (optimized | baseline | go) and deploys ksvc
│   ├── demo_coldstart.sh              # Interactive cold-start vs. warm-start curl demo
│   └── monitoring.sh                  # Port-forwards Prometheus (9090) & Grafana (3000)
├── tests/                             # Benchmarking & load-testing suite
│   ├── benchmark.py                   # Cold vs. warm latency benchmark runner
│   ├── benchmark_results.csv          # Recorded benchmark runs
│   ├── load_test.js                   # k6 concurrency ramp test (up to 500 VUs)
│   ├── locustfile.py                  # Locust HTTP load generator
│   └── assets/
│       └── test_image.jpg             # Sample JPEG payload used by demos and load tests
├── docs/                              # Reports & presentation guides
│   ├── project_report.md              # Full architecture & experimental report
│   ├── presentation_guide.md          # Step-by-step live demo walkthrough
│   ├── report.docx                    # Formatted Word project report
│   └── generate_docx.py               # Script to regenerate report.docx
├── .dockerignore
├── .gitignore
└── README.md
```

---

## 🚀 Quickstart

### 1. Deploy the Knative Service
Ensure Minikube and Knative Serving (with Kourier) are running, then deploy from the repository root:

```bash
# Deploy optimized Python image (default)
./scripts/deploy.sh

# Or deploy another variant:
./scripts/deploy.sh baseline
./scripts/deploy.sh go
```

### 2. Run the Interactive Cold vs. Warm Start Demo
```bash
./scripts/demo_coldstart.sh
```

### 3. Apply Monitoring & Open Dashboards
```bash
kubectl apply -f k8s/monitoring/
./scripts/monitoring.sh
```
- **Grafana:** `http://localhost:3000` (`admin` / `admin`)
- **Prometheus:** `http://localhost:9090`

### 4. Run Benchmarks & Load Tests
```bash
# Automated Cold vs. Warm Start latency benchmark
python3 tests/benchmark.py

# k6 concurrency stress test (ramping up to 500 users)
k6 run tests/load_test.js

# Locust load test UI (http://localhost:8089)
locust -f tests/locustfile.py --host=http://192.168.49.2:30113
```

### 5. Run the Predictive Pre-Warming Scheduler (Optional)
```bash
python3 scheduler/predictive_scheduler.py
```

---

## 📈 Key Benchmark Results

| Metric | Baseline Python (1.19 GB) | Optimized Python (363 MB) | Improvement |
| :--- | :--- | :--- | :--- |
| **Image Size** | 1.19 GB | 363 MB | **69.5% Reduction** |
| **Build Context** | 78.99 MB | 128.00 KB | **99.8% Reduction** |
| **Cold Start Latency** | 12,595.76 ms (12.6s) | 7,107.14 ms (7.1s) | **43.6% Faster** |
| **Warm Start Latency** | 9.45 ms | 12.66 ms | Negligible difference |

Switching to the compiled Go + Alpine image (`app/go/Dockerfile`, ~12 MB) further reduces cold start latency to **~1.36–1.67 seconds** (see [tests/benchmark_results.csv](tests/benchmark_results.csv)).

---

## 📚 Documentation

- [Full Project Report](docs/project_report.md)
- [Presentation & Demo Guide](docs/presentation_guide.md)
