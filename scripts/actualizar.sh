#!/usr/bin/env bash
# Sube la versión de tu PC al servidor y la vuelve a levantar sin perder datos. Ejecutar DESDE TU PC:
#   bash scripts/actualizar.sh            (servidor por defecto: el atajo SSH "labvirgen")
# 1) saca un respaldo de las 6 bases en el servidor, 2) copia el código por SSH (sin .env, respaldos
# ni carpetas compiladas), 3) reconstruye y reinicia los contenedores que cambiaron.
set -euo pipefail
cd "$(dirname "$0")/.."
SERVIDOR="${1:-labvirgen}"
echo "==> Respaldo en el servidor"
ssh "$SERVIDOR" 'cd ~/clinica && bash scripts/respaldo.sh'
echo "==> Copiando el código"
rsync -az --delete \
  --exclude '.git/' --exclude 'target/' --exclude 'node_modules/' --exclude 'dist/' --exclude '.idea/' \
  --exclude '.env' --exclude 'respaldos/' --exclude 'respaldos-servidor/' --exclude 'docs/' --exclude '.claude/' \
  ./ "$SERVIDOR":clinica/
echo "==> Reconstruyendo (con 2 CPU puede tardar 10-20 minutos)"
ssh "$SERVIDOR" 'cd ~/clinica && sudo docker compose up -d --build && sudo docker image prune -f >/dev/null && sudo docker compose ps --format "{{.Name}}  {{.Status}}"'
echo "Actualizado."
