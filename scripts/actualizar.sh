#!/usr/bin/env bash
# Descarga la última versión desde GitHub y la vuelve a levantar sin perder datos.
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/respaldo.sh
git pull
docker compose up -d --build
docker image prune -f >/dev/null
echo "Actualizado."
