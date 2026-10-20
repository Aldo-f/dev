#!/bin/bash
# install.sh — Deploy qbittorrent to k3s
set -euo pipefail
K8S_DIR="/home/aldo/dev/08-infra-k3s/manifests/service-definitions/qbittorrent"
INGRESS_DIR="/home/aldo/dev/08-infra-k3s/manifests/ingress-configurations"
kubectl apply -f "$K8S_DIR/"
kubectl apply -f "$INGRESS_DIR/torrent.yaml"
kubectl apply -f "$INGRESS_DIR/torrent-qbittorrent.yaml"
kubectl rollout status deployment/qbittorrent --timeout=120s