#!/bin/bash

# Clear terminal screen
clear

echo "======================================================================"
echo "   Knative Serverless OpenCV Image Resizer Demo   "
echo "======================================================================"
echo "  User Uploads Image ➔ Flask API ➔ OpenCV Resizing ➔ Knative/K8s "
echo "======================================================================"
echo "This script demonstrates the exact difference between a"
echo "Cold Start (scaled down to 0) and a Warm Start (running) in a"
echo "real-world CPU-bound image processing pipeline."
echo "======================================================================"
echo ""

# Get Minikube IP
MINIKUBE_IP=$(kubectl get node minikube -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}' 2>/dev/null | tr -d '\r\n')
if [ -z "$MINIKUBE_IP" ]; then
  MINIKUBE_IP="192.168.49.2"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

URL="http://${MINIKUBE_IP}:30113/resize"
HEADER_HOST="Host: coldstart-service.default.example.com"
INPUT_IMG="$REPO_ROOT/tests/assets/test_image.jpg"
OUTPUT_IMG="$REPO_ROOT/tests/assets/resized_output.jpg"

# Ensure output is clean
rm -f "$OUTPUT_IMG"

# 1. Show idle state
echo "[Step 1] Checking current pod status..."
echo "Running: kubectl get pods"
kubectl get pods
echo ""
echo "Notice: If the pod count is 0, Knative is in its idle state"
echo "(scaled to zero) to save cluster memory and CPU resources."
echo "======================================================================"
echo ""

# Prompt user to trigger Cold Start
read -p "Press [Enter] to UPLOAD & RESIZE image (COLD START)..."

echo ""
echo "[Step 2] Uploading image and trigger OpenCV processing..."
echo "Input Image size: $(du -sh $INPUT_IMG | cut -f1)"
echo "Command: curl -X POST -F \"image=@$INPUT_IMG\" -w '\\nTime taken: %{time_total}s\\n' -o $OUTPUT_IMG -H '$HEADER_HOST' $URL"
echo "----------------------------------------------------------------------"
# Execute timed curl with image upload
curl -s -X POST -F "image=@$INPUT_IMG" -w "\nTime taken: %{time_total}s\n" -o "$OUTPUT_IMG" -H "$HEADER_HOST" "$URL"
echo "----------------------------------------------------------------------"
echo "Resized Output Image size: $(du -sh $OUTPUT_IMG | cut -f1) (Successfully downscaled by 50%)"
echo "Notice: This first request took a few seconds because Knative had to"
echo "boot the container from scratch. This delay is the COLD START."
echo "======================================================================"
echo ""

# 2. Check scaled up status
echo "[Step 3] Checking pod status now..."
echo "Running: kubectl get pods"
kubectl get pods
echo ""
echo "Notice: You see 1 running pod now! Knative scaled up the container"
echo "automatically to process the uploaded image."
echo "======================================================================"
echo ""

# Prompt user to trigger Warm Start
read -p "Press [Enter] to UPLOAD & RESIZE again (WARM START)..."

# Clean output for second run
rm -f "$OUTPUT_IMG"

echo ""
echo "[Step 4] Uploading image again to active pod..."
echo "Command: curl -X POST -F \"image=@$INPUT_IMG\" -w '\\nTime taken: %{time_total}s\\n' -o $OUTPUT_IMG -H '$HEADER_HOST' $URL"
echo "----------------------------------------------------------------------"
# Execute timed curl
curl -s -X POST -F "image=@$INPUT_IMG" -w "\nTime taken: %{time_total}s\n" -o "$OUTPUT_IMG" -H "$HEADER_HOST" "$URL"
echo "----------------------------------------------------------------------"
echo "Resized Output Image size: $(du -sh $OUTPUT_IMG | cut -f1)"
echo "Notice: This request was INSTANT (just milliseconds) because the pod"
echo "was already active and ready to resize. This is a WARM START."
echo "======================================================================"
echo ""
# Explain to guide

