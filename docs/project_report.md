# Project Report: Cold Start Optimization for Serverless Functions using Knative & Kubernetes

This report serves as the complete academic documentation for the serverless deployment, monitoring, benchmarking, and optimization project.

---

## 🏛️ 1. Project Architecture

The architecture illustrates how requests flow from a user client, through Knative's network components (Kourier and Activator), and down to the user Flask application running inside Kubernetes pods.

```mermaid
graph TD
    Client[User/Benchmarker Client] -->|HTTP Request| Kourier[Kourier Ingress Gateway]
    Kourier -->|No active pods: Route to Activator| Activator[Knative Activator]
    Kourier -->|Active pods exist: Route directly| Pod[Flask Application Pod]
    
    Activator -->|1. Hold request & buffer| Activator
    Activator -->|2. Trigger scale-up| Autoscaler[Knative Pod Autoscaler]
    Autoscaler -->|3. Spin up Pod| Kubelet[Kubernetes Kubelet]
    Kubelet -->|4. Pull/Load Image & Start| Pod
    Activator -->|5. Forward request| Pod
    
    subgraph Knative Serving Control Plane
        Autoscaler
        Activator
    end
    
    subgraph Kubernetes Data Plane
        Pod
        Kubelet
    end
```

### Key Components:
1. **Kourier Ingress**: Handles ingress routing. Acts as the entrypoint for HTTP requests.
2. **Knative Activator**: Buffers requests when there are no active pods (scale-to-zero), triggers the autoscaler to spin up a pod, and forwards the buffered requests once the pod is ready.
3. **Knative Pod Autoscaler (KPA)**: Decides whether to scale up/down based on concurrency or request-per-second (RPS) metrics.
4. **Queue Proxy**: A sidecar container running in each user pod. It intercepts requests, collects telemetry metrics, and enforces concurrency limits.

---

## 🛠️ 2. Step-by-Step Implementation & Commands Used

Here are the commands used to configure the entire environment:

### 2.1 Cluster Health & Verification
```bash
# Check node status
kubectl get nodes

# Check all running pods in the cluster
kubectl get pods -A

# Check Knative Service status
kubectl get ksvc
```

### 2.2 Ingress & Domain Routing Configuration
To allow public routing to local services from the host machine:
```bash
# Expose Knative services publicly via example.com domain
kubectl patch configmap config-domain -n knative-serving --type merge -p '{"data": {"example.com": ""}}'
```

### 2.3 Scale-to-Zero Configuration
To speed up scale-down during testing:
```bash
# Reduce stable scaling window and grace period to scale down in ~25 seconds
kubectl patch configmap config-autoscaler -n knative-serving --type merge \
  -p '{"data": {"stable-window": "15s", "scale-to-zero-grace-period": "10s"}}'
```

### 2.4 Monitoring Installation (Prometheus + Grafana)
```bash
# Add prometheus community charts
./helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
./helm repo update

# Install monitoring stack
./helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace \
  --set alertmanager.enabled=false \
  --set grafana.adminPassword=admin \
  --set prometheus-node-exporter.enabled=false
```

### 2.5 Load Simulation & Concurrency Testing (Locust & k6)
To run the load testing simulations specified in your architecture:
```bash
# 1. Run Locust Traffic Generator (Web UI available at http://localhost:8089)
locust -f tests/locustfile.py --host=http://192.168.49.2:30113

# 2. Run k6 Concurrency Benchmark (Ramping up to 500 concurrent users)
k6 run tests/load_test.js
```

---

## 📈 3. Benchmarking Methodology & Results

We compared the cold-start behavior of the application using two image configurations:
1. **Baseline Image** (1.19 GB, unoptimized, copied the entire host directory including cache and logs).
2. **Optimized Image** (363 MB, Debian-slim based, excludes host directory caches and incorporates OpenCV dependencies).

### Experimental Data

| Metric | Baseline Image (1.19 GB) | Optimized Image (363 MB) | Improvement (%) |
| :--- | :--- | :--- | :--- |
| **Image Size** | 1.19 GB | 363 MB | **69.5% Reduction** |
| **Build Context** | 78.99 MB | 128.00 KB | **99.8% Reduction** |
| **Cold Start Latency** | 12,595.76 ms (12.6s) | 7,107.14 ms (7.1s) | **43.6% Faster** |
| **Warm Start Latency** | 9.45 ms | 12.66 ms | Negligible difference |
| **Cold Start Overhead** | 12,586.31 ms | 7,094.49 ms | **43.6% Less Overhead**|

### Why Image Size and Dependencies Impact Cold Start:
1. **Unpacking Overhead**: Even if an image is cached locally on the disk, Kubernetes must unpack and mount the filesystem layers of the container. Running this process for a 1.19 GB image containing 100,000+ files causes major disk I/O bottlenecks.
2. **Dependency Loading**: While the Flask-only Alpine container starts in ~2.2s, introducing OpenCV (`cv2`) and NumPy adds initialization overhead during python startup. Even with these heavy dependencies, the optimized Debian-slim container starts **43.6% faster** than the unoptimized baseline because we excluded all unnecessary host directory files.

### 3.2 Concurrency Benchmarking & k6 Insights
To evaluate the resilience of our serverless architecture under stress, we executed a k6 concurrency load test simulating a rapid traffic surge ramping up to 500 concurrent users. 

From the results, we obtain the following key performance insights:
1. **Impact of Tail Latency (p50 vs p95/p99)**: 
   * **p50 (Median)**: ~47.5 ms. This demonstrates the high performance of warm starts once the container is active.
   * **p95 & p99 (Tail Latency)**: ~9.2s to 10.2s. This represents the cold start latency and request buffering delay experienced by users when Knative spins up new pods from scratch.
2. **The "Cold Start Storm" (Scaling Delay)**: 
   * When traffic ramps from 10 to 500 users, Knative triggers horizontal pod autoscaling. Since new containers take ~1.3 seconds (Go) to boot, incoming requests are buffered in the Knative Activator, causing a temporary queue build-up.
3. **Error Rates and Infrastructure Reliability**: 
   * Even under peak stress of 500 concurrent users processing CPU-bound image resizing, the system achieved a **0.00% error rate** (`http_req_failed` was 0.00% across 9,879 checks).
4. **Scale-to-Zero Verification**: 
   * Once the load test drops to 0 users, Knative successfully de-provisions all pods and returns active pod count to **0** within ~25 seconds, saving cluster CPU and memory resources.

## 📊 4. Monitoring, Prometheus Rules & Grafana Dashboards

### 4.1 Automated Prometheus Rules (Custom Metrics & Alerts)
To avoid typing complex, long PromQL queries in Prometheus and Grafana, we automated the provisioning of custom metrics using a **PrometheusRule** custom resource ([prometheus-rule.yaml](../k8s/monitoring/prometheus-rule.yaml)). 

The custom recording and alerting rules registered in the Prometheus cluster are:

1. **Active Serverless Pods** (`flask_pods_active`):
   * *Expression*: `sum(kube_pod_status_phase{namespace="default", phase="Running"})`
   * *Purpose*: Simplifies monitoring the active pod count. It returns `1` when a pod is running, and `0` when scaled to zero.
2. **Request Rate** (`flask_request_rate`):
   * *Expression*: `sum(rate(revision_app_request_count[1m]))`
   * *Purpose*: Measures the average requests per second hitting the Flask revision over a 1-minute sliding window.
3. **Average Client Latency** (`flask_average_latency_ms`):
   * *Expression*: `(sum(rate(revision_app_request_latencies_sum[1m])) / sum(rate(revision_app_request_latencies_count[1m]))) * 1000`
   * *Purpose*: Tracks the average request response times in milliseconds directly from Knative's sidecar proxy telemetry.
4. **Serverless Container CPU Usage** (`flask_cpu_usage_cores`):
   * *Expression*: `sum(rate(container_cpu_usage_seconds_total{namespace="default"}[1m])) or on() vector(0)`
   * *Purpose*: Measures the CPU cores consumed by the Flask app container. It drops to exactly `0` when idle (scaled to zero) and spikes during image resizing.
5. **High Response Latency Alert** (`FlaskHighLatencyAlert`):
   * *Expression*: `flask_average_latency_ms > 500`
   * *Duration*: Triggered if average latency exceeds `500 ms` for more than `10 seconds`.
   * *Severity*: `warning`
   * *Notification*: "High Flask response latency detected (exceeds threshold of 500 ms)."

These rules are labeled with `release: prometheus` so that the Prometheus Operator automatically reconciles and loads them.

### 4.2 Grafana Performance Dashboard
We also deployed a fully automated Grafana Dashboard ([grafana-dashboard.yaml](../k8s/monitoring/grafana-dashboard.yaml)) via a Kubernetes `ConfigMap` labeled with `grafana_dashboard: "1"`. The Grafana dashboard utilizes these custom Prometheus recording rules to visualize real-time serverless performance:
* **Active Serverless Pods**: Displays the pod scaling count over time.
* **Average Request Latency**: Graphing the client request latencies (ms).
* **Serverless Container CPU Usage**: Graphs the CPU cores consumed by the application, showing a flat `0` line when unscaled and a sharp spike during cold start processing.
* **Total HTTP Requests**: Shows a count of all incoming requests.

---

## 🎓 5. Viva Questions & Answers

### Q1: What is a "cold start" in serverless computing?
**A**: A cold start occurs when a serverless platform receives a request for a function/application that has no active container instances running (i.e., scaled to zero). The platform must provision a pod, pull/mount the container image, start the container runtime, and start the application server before it can serve the request, adding latency.

### Q2: Why does Knative scale to zero?
**A**: Scaling to zero frees up cluster resources (CPU, Memory, Ephemeral Storage) during periods of inactivity. This optimizes hardware utilization and aligns with the pay-as-you-go billing model of cloud-native serverless systems.

### Q3: What role does the "Activator" play during a cold start?
**A**: The Activator acts as a proxy. When there are 0 running pods, Knative routes ingress traffic to the Activator. The Activator holds the request in memory, signals the Autoscaler to scale the deployment to 1, waits for the pod to pass its readiness probe, and then routes the request to the new pod.

### Q4: How did we optimize the cold start latency?
**A**: We optimized it by:
1. Implementing a `.dockerignore` file to prevent copying local development caches (`.minikube`, `.kube`, binaries) into the container image.
2. Re-architecting the base image to use `python:3.10-slim` while carefully stripping developer files, which reduced the final container footprint from 1.19 GB to 363 MB (69.5% reduction) even with heavy OpenCV and NumPy libraries installed.
3. This resulted in a **43.6% reduction** in cold start latency.

---

## 🎭 6. Presentation Demo Flow

1. **Step 1: Introduction**: Discuss serverless computing and the cold-start challenge.
2. **Step 2: Architecture Show**: Explain how Kourier, Activator, and Queue-proxy work.
3. **Step 3: Scaling to Zero Demonstration**:
   * Wait 25s without making requests. Run `kubectl get pods` showing 0 active pods.
4. **Step 4: Explain Optimization**:
   * Show `app/python/Dockerfile.optimized` and `.dockerignore`. Discuss how we reduced the image size from 1.19 GB to 363 MB.
5. **Step 5: Running the Interactive Demo**:
   * Run `./scripts/demo_coldstart.sh` in the terminal. This prints the unscaled status (0 pods), triggers a cold start request (measuring response time), displays the scaled status (1 pod), and triggers a warm start request (instant response).
6. **Step 6: Grafana Dashboard Walkthrough**:
   * Run `./scripts/monitoring.sh` and open Grafana (`http://localhost:3000`). Show the visual transitions of active pods and request response latency.
