#!/bin/bash
# Smoke test for toolbox on k3s
set -e

NAMESPACE="default"
APP_NAME="toolbox"
URL="https://toolbox.aldof.duckdns.org/status"

echo "=== Toolbox k3s smoke test ==="

# Check pod status
echo "Checking pod status..."
kubectl get pod -l app=$APP_NAME -n $NAMESPACE
kubectl wait --for=condition=Ready pod -l app=$APP_NAME -n $NAMESPACE --timeout=120s
echo "✓ Pod is Ready"

# Check service
echo "Checking service..."
kubectl get svc $APP_NAME -n $NAMESPACE
echo "✓ Service exists"

# Check IngressRoute
echo "Checking IngressRoute..."
kubectl get ingressroute $APP_NAME -n $NAMESPACE
echo "✓ IngressRoute exists"

# Health check
echo "Checking health endpoint..."
STATUS=$(curl -sk "$URL" | head -c 100)
echo "Response: $STATUS"

if echo "$STATUS" | grep -qi "ok\|healthy\|200"; then
    echo "✓ Health check passed"
else
    echo "✗ Health check failed: $STATUS"
    exit 1
fi

echo "=== All checks passed ==="
