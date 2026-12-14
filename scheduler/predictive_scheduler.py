import time
import requests
from kubernetes import client, config

# Configurations
PROMETHEUS_URL = "http://prometheus-kube-prometheus-prometheus.monitoring.svc:9090"
QUERY = "flask_request_rate"  # Metric showing requests per second
THRESHOLD_RPS = 2.0           # If traffic exceeds 2 RPS, we pre-warm
POLL_INTERVAL = 5             # Poll Prometheus every 5 seconds

def get_current_rps():
    """Queries Prometheus to get the current request rate"""
    try:
        url = f"{PROMETHEUS_URL}/api/v1/query"
        response = requests.get(url, params={"query": QUERY}, timeout=3)
        data = response.json()
        if data["status"] == "success" and data["data"]["result"]:
            # Extract the metric value
            return float(data["data"]["result"][0]["value"][1])
    except Exception as e:
        print(f"Error querying Prometheus: {e}")
    return 0.0

def patch_knative_min_scale(min_scale):
    """Patches the Knative service minScale annotation using the K8s API"""
    try:
        # Load in-cluster config (since this runs inside Kubernetes) or local kubeconfig
        try:
            config.load_incluster_config()
        except config.ConfigException:
            config.load_kube_config()

        custom_api = client.CustomObjectsApi()
        
        # Knative Service parameters
        group = "serving.knative.dev"
        version = "v1"
        namespace = "default"
        plural = "services"
        name = "coldstart-service"

        # Get existing service configuration
        service = custom_api.get_namespaced_custom_object(group, version, namespace, plural, name)
        
        # Update minScale annotation
        annotations = service["spec"]["template"]["metadata"].setdefault("annotations", {})
        current_scale = annotations.get("autoscaling.knative.dev/minScale", "0")
        
        if current_scale != str(min_scale):
            print(f"Traffic shift detected! Patching minScale from {current_scale} to {min_scale}...")
            body = {
                "spec": {
                    "template": {
                        "metadata": {
                            "annotations": {
                                "autoscaling.knative.dev/minScale": str(min_scale)
                            }
                        }
                    }
                }
            }
            custom_api.patch_namespaced_custom_object(group, version, namespace, plural, name, body)
            print("Successfully updated scaling policy.")
        else:
            print(f"Current minScale ({current_scale}) matches required scaling state. No action needed.")
            
    except Exception as e:
        print(f"Error patching Knative service: {e}")

def main():
    print("=" * 60)
    # Start the scheduling loop
    print(" Starting Serverless Predictive Scheduler ")
    print("=" * 60)
    
    while True:
        rps = get_current_rps()
        print(f"Current traffic rate: {rps:.2f} requests/second")
        
        if rps >= THRESHOLD_RPS:
            print("Status: HIGH TRAFFIC PREDICTED -> Pre-warming container pool...")
            patch_knative_min_scale(1)  # Set minScale to 1 to bypass cold start
        else:
            print("Status: LOW TRAFFIC -> Setting scale policy to scale-to-zero...")
            patch_knative_min_scale(0)  # Revert minScale to 0 to save cluster resources
            
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    main()
