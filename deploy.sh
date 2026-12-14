#!/bin/bash
set -e

echo "=========================================================="
echo " Starting Cold Start Project Deployment Script "
echo "=========================================================="

# 1. Point to Minikube's internal Docker daemon
echo "[Step 1] Loading Minikube Docker environment..."
# Check minikube IP using kubectl and clean any whitespaces
MINIKUBE_IP=$(kubectl get node minikube -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}' 2>/dev/null | tr -d '\r\n')
if [ -z "$MINIKUBE_IP" ]; then
  MINIKUBE_IP="192.168.49.2"
fi
echo "Minikube IP: $MINIKUBE_IP"

export DOCKER_TLS_VERIFY="1"
export DOCKER_HOST="tcp://${MINIKUBE_IP}:2376"
export DOCKER_CERT_PATH="/home/aishwarya/.minikube/certs"

# 2. Build the optimized Docker image
echo "[Step 2] Building optimized Alpine Docker image..."
docker build -t ko.local/coldstart-app:latest -f Dockerfile.optimized .

# 3. Apply Knative service manifest
echo "[Step 3] Applying Knative Service manifest..."
kubectl apply -f service.yaml

# 4. Wait for deployment to be ready
echo "[Step 4] Waiting for Knative Service to be ready..."
kubectl wait --for=condition=Ready ksvc/coldstart-service --timeout=90s

# 5. Display Service Info
echo ""
echo "=========================================================="
echo " Deployment Successful! "
echo "=========================================================="
kubectl get ksvc coldstart-service
echo "=========================================================="
