# 🚀 Project Presentation Guide: Cold Start Optimization

Use this step-by-step handbook to present your Knative serverless application optimization project to your guide tomorrow. It covers all commands, explanation scripts, and URL dashboards.

---

## 📋 Summary of URLs & Credentials

| Tool / Service | Browser URL | Credentials (if prompted) | Description |
| :--- | :--- | :--- | :--- |
| **Image Resizer Web Page** | [http://coldstart-service.default.example.com:30113](http://coldstart-service.default.example.com:30113) | *None* | Interactive Flask/Go UI. Upload an image to resize it directly from your browser! |
| **Locust Traffic Generator** | [http://localhost:8089](http://localhost:8089) | *None* | Web interface for configuring and running load tests. |
| **Grafana Dashboard** | [http://localhost:3000](http://localhost:3000) | Username: `admin`<br>Password: `admin` | Shows real-time scaling of pods, request latency, and CPU/RAM usage. |
| **Prometheus Telemetry** | [http://localhost:9090](http://localhost:9090) | *None* | Underlying raw metrics data platform. |
| **Academic Report** | Open [project_report.md](./project_report.md) | *None* | Contains architecture diagrams and formal analysis. |

---

## 🛠️ Step 1: Pre-Flight Check (Run 10 mins before presentation)

Ensure Minikube is started and clean:

1. **Start Minikube**:
   ```bash
   minikube start
   ```
2. **Open your project folder**:
   ```bash
   cd ~/coldstart-opt
   ```
3. **Verify clean slate (no pods should be running)**:
   ```bash
   kubectl get pods
   ```
   *Expected Output: `No resources found in default namespace.`*

---

## 🏛️ Step 2: Show the "Scale-to-Zero" Idle State

Prove that serverless saves resources when idle.

1. **Check active pods**:
   ```bash
   kubectl get pods
   ```
   *Expected Output: `No resources found in default namespace.`*
   
   🗣️ **Say to your guide:** 
   > "Initially, as you can see, there are 0 pods running in our namespace. Knative automatically scaled our application down to absolute zero because there is no traffic, saving 100% of the CPU and RAM that would otherwise be wasted by an idle service."

2. **Show the Knative Service configuration**:
   ```bash
   kubectl get ksvc coldstart-service
   ```
   *Expected Output: Shows the service name, URL `http://coldstart-service.default.example.com` and READY status `True`.*

   🗣️ **Say to your guide:** 
   > "This command shows that our Knative Service is healthy and configured. It listens on the virtual domain `coldstart-service.default.example.com`. Even with 0 pods running, Knative's network layer (Kourier/Activator) is ready to intercept requests and spin up pods dynamically."

---

## 🐍 Step 3: Run the Python Baseline Demo (Cold vs. Warm Starts)

Demonstrate the initial cold-start delay in interpreted languages.

1. **Build and Deploy the Python baseline**:
   ```bash
   eval $(minikube docker-env)
   docker build -t ko.local/coldstart-app:latest -f app/python/Dockerfile.optimized app/python
   kubectl apply -f k8s/service.yaml
   ```
   *(Wait ~25 seconds for the pod to scale back down to zero).*

2. **Open the Image Resizer Web Page in Chrome**:
   * Open [http://coldstart-service.default.example.com:30113](http://coldstart-service.default.example.com:30113)
   * *Note: This domain resolves because we have already mapped it in `/etc/hosts`.*

3. **Execute the interactive demo script OR upload from the browser**:
   * **Option A: Terminal Demo (Recommended)**
     ```bash
     ./scripts/demo_coldstart.sh
     ```
     *Follow the prompts in the script by pressing **[Enter]**:*
     * **1st Enter (Cold Start request)**: Will take roughly **2 to 3 seconds** to respond.
     * **2nd Enter (Warm Start request)**: Will respond instantly in **~11 milliseconds**.

   * **Option B: Web UI Demo**
     * Select a JPG image on the Web Page and click "Resize Image".
     * **1st Upload (Cold Start)**: Browser spinner spins for 2-3 seconds while Knative spins up the Python container.
     * **2nd Upload (Warm Start)**: Instant response (11ms) since container is active in memory.

   🗣️ **Say to your guide:**
   > * **During the 1st request:** "The first image resize takes around 2-3 seconds. This is the **Cold Start** because Knative had to provision a container from scratch, start the Python runtime, load the heavy OpenCV library, and process the image."
   > * **During the 2nd request:** "The second request takes under 15 milliseconds. This is a **Warm Start** because the container is already running active in memory and ready to process requests instantly."

---

## 🐹 Step 4: Show the Go Optimization (80% Latency Reduction)

Demonstrate how compiled binaries and lightweight runtimes solve the cold-start overhead.

1. **Build and Deploy the Go version**:
   ```bash
   eval $(minikube docker-env)
   docker build -t ko.local/coldstart-app:latest -f app/go/Dockerfile app/go
   kubectl delete pod -l serving.knative.dev/service=coldstart-service
   ```
   🗣️ **Say to your guide:**
   > "We rewrote the image resizer application in Go. This compiled executable eliminates the Python interpreter startup overhead, shrinking our container footprint from a heavy **363MB (Python)** down to just **12MB (Go/Alpine)**."

2. **Run the automated benchmark comparison**:
   ```bash
   python3 tests/benchmark.py
   ```
   *The benchmark waits for the pods to scale down to zero, runs a Cold Start request, and runs 5 subsequent Warm Starts.*

   🗣️ **Say to your guide:**
   > "Our automated benchmark proves that Go's cold start time is only **~1.6 seconds** compared to Python's. This represents a **latency reduction of over 80%** while keeping warm latency at a lightning-fast 3-4 milliseconds."

---

## 📊 Step 5: Show Load Scaling & Grafana Dashboard

Demonstrate horizontal scaling under heavy traffic.

1. **Start the Port Forwarding (Run this command in a separate terminal tab)**:
   ```bash
   cd ~/coldstart-opt && ./scripts/monitoring.sh
   ```
   *(Keep this tab open).*

2. **Open the Grafana dashboard in your browser**:
   * Open [http://localhost:3000](http://localhost:3000)
   * Log in with Username: `admin` and Password: `admin`.
   * Under Dashboards, open the **Knative Serving / Revision Autoscaling** dashboard.

3. **Run the Load Simulator**:
   * **Option A: CLI Load Test (Using k6)**
     ```bash
     k6 run tests/load_test.js
     ```
   * **Option B: UI Load Test (Using Locust)**
     * Start the Locust server:
       ```bash
       locust -f tests/locustfile.py --host=http://192.168.49.2:30113
       ```
     * Open [http://localhost:8089](http://localhost:8089) in your browser.
     * Set the number of users (e.g., 500) and spawn rate, and watch traffic hit the API.

   🗣️ **Say to your guide:**
   > "We are executing a load test simulating up to 500 concurrent users. If you look at our Grafana dashboard, you can see Knative monitoring the incoming request rate and automatically scaling the pods horizontally to handle the load. Once the traffic ends, Knative scales the application back down to exactly 0 pods, ensuring zero resource waste."
