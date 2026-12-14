import time
import requests
import csv
import subprocess
import os

URL = "http://192.168.49.2:30113"
HEADERS = {"Host": "coldstart-service.default.example.com"}
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "benchmark_results.csv")

def get_pod_count():
    try:
        cmd = "kubectl get pods -l serving.knative.dev/service=coldstart-service --no-headers 2>/dev/null | grep -v Terminating | wc -l"
        output = subprocess.check_output(cmd, shell=True).decode().strip()
        return int(output) if output else 0
    except Exception:
        return 0

def run_request(request_type):
    start_time = time.time()
    try:
        response = requests.get(URL, headers=HEADERS, timeout=30)
        end_time = time.time()
        latency = (end_time - start_time) * 1000  # in ms
        status_code = response.status_code
        upstream_time = response.headers.get("x-envoy-upstream-service-time", "N/A")
    except Exception as e:
        latency = -1
        status_code = 500
        upstream_time = "N/A"
        print(f"Request failed: {e}")
    
    return latency, status_code, upstream_time

def main():
    print("=" * 60)
    print(" Knative Serverless Cold Start Benchmark Tool ")
    print("=" * 60)
    
    # Check if CSV exists, write headers if not
    file_exists = os.path.exists(CSV_FILE)
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Timestamp", "Request_Type", "Total_Latency_ms", "Upstream_Latency_ms", "HTTP_Status", "Pods_Before"])
            
    # Phase 1: Wait for scale-to-zero
    print("\n[Phase 1] Waiting for service to scale to zero pods...")
    while True:
        pods = get_pod_count()
        print(f"Current pods: {pods}", end="\r")
        if pods == 0:
            break
        time.sleep(2)
    print("\nService has successfully scaled to zero.")
    
    # Wait another 5 seconds to ensure clean idle state
    time.sleep(5)
    
    # Phase 2: Trigger Cold Start Request
    print("\n[Phase 2] Triggering COLD START request...")
    cold_latency, cold_status, cold_upstream_time = run_request("Cold")
    print(f"-> Cold Start Completed.")
    print(f"   Total Client Latency: {cold_latency:.2f} ms")
    print(f"   Envoy Upstream Time:  {cold_upstream_time} ms")
    print(f"   HTTP Status:          {cold_status}")
    
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), "Cold", f"{cold_latency:.2f}", cold_upstream_time, cold_status, 0])
        
    # Phase 3: Trigger Warm Requests
    print("\n[Phase 3] Triggering WARM START requests (immediate follow-ups)...")
    warm_latencies = []
    for i in range(1, 6):
        time.sleep(1)  # small pause to simulate realistic requests
        pods = get_pod_count()
        latency, status, upstream_time = run_request("Warm")
        print(f"   Warm Request #{i}: Client Latency: {latency:.2f} ms | Upstream: {upstream_time} ms | Pods: {pods}")
        warm_latencies.append(latency)
        
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), "Warm", f"{latency:.2f}", upstream_time, status, pods])
            
    avg_warm = sum(warm_latencies) / len(warm_latencies)
    print("\n" + "=" * 60)
    print(" Benchmark Summary ")
    print("=" * 60)
    print(f"Cold Start Latency:      {cold_latency:.2f} ms (First request after scale-to-zero)")
    print(f"Average Warm Latency:    {avg_warm:.2f} ms")
    print(f"Cold Start Overhead:     {(cold_latency - avg_warm):.2f} ms")
    print(f"Results appended to:     {CSV_FILE}")
    print("=" * 60)

if __name__ == "__main__":
    main()
