#!/bin/bash
echo "=========================================================="
echo " Starting Monitoring Port-Forwarding Script "
echo "=========================================================="

# Kill any existing port-forwardings on ports 3000 and 9090
echo "[1/4] Cleaning up existing port-forwards..."
kill -9 $(lsof -t -i:3000) 2>/dev/null || true
kill -9 $(lsof -t -i:9090) 2>/dev/null || true
sleep 1

# Start Prometheus Port-Forward
echo "[2/4] Forwarding Prometheus to http://localhost:9090..."
kubectl port-forward -n monitoring svc/prometheus-kube-prometheus-prometheus 9090:9090 > /dev/null 2>&1 &
PROM_PID=$!

# Start Grafana Port-Forward
echo "[3/4] Forwarding Grafana to http://localhost:3000..."
# Get Grafana service name (sometimes it is prometheus-grafana)
GRAFANA_SVC=$(kubectl get svc -n monitoring -l app.kubernetes.io/name=grafana --no-headers -o custom-columns=":metadata.name" | head -n 1)
kubectl port-forward -n monitoring svc/${GRAFANA_SVC} 3000:80 > /dev/null 2>&1 &
GRAFANA_PID=$!

sleep 2

# Check if processes are running
if ps -p $PROM_PID > /dev/null && ps -p $GRAFANA_PID > /dev/null; then
    echo ""
    echo "=========================================================="
    echo " Port forwarding established! "
    echo "   Prometheus: http://localhost:9090 "
    echo "   Grafana:    http://localhost:3000 (Credentials: admin / admin)"
    echo "=========================================================="
    echo "Press Ctrl+C to stop forwarding and exit."
    
    # Wait for Ctrl+C
    trap "echo 'Stopping port-forwards...'; kill $PROM_PID $GRAFANA_PID; exit" INT
    wait
else
    echo "Error: Failed to establish port forwarding. Please check pod status."
    kill $PROM_PID $GRAFANA_PID 2>/dev/null || true
fi
