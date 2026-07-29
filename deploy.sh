#!/bin/bash
# Uso:
#   bash deploy.sh          → deploy completo
#   bash deploy.sh logs     → logs del app (últimas 80 líneas)

KEY="$HOME/Documents/Fazes/fazes"
SSH="ssh -i $KEY fazes@179.1.87.46"

case "${1:-deploy}" in
  logs)
    $SSH "docker logs norcargueros_web_1 --tail=80 2>&1"
    ;;
  deploy)
    set -e
    BRANCH=$(git rev-parse --abbrev-ref HEAD)
    echo "▶ Deploying '$BRANCH' to production..."
    GIT_SSH_COMMAND="ssh -i $KEY" git push server "$BRANCH:master"
    echo ""
    echo "✓ Deploy en curso — Docker reconstruyéndose en el servidor."
    echo "  Logs: bash deploy.sh logs"
    echo "  URL:  https://norcargueros.snapinboxhq.com (via Cloudflare Tunnel)"
    ;;
  *)
    echo "Uso: bash deploy.sh [deploy|logs]"
    ;;
esac
