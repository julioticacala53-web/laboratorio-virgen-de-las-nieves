#!/usr/bin/env bash
# Publica en el servidor la última versión que está en GitHub, sin perder datos. Ejecutar DESDE TU PC:
#   bash scripts/actualizar.sh            (servidor por defecto: el atajo SSH "labvirgen")
# 1) comprueba que tus cambios ya están subidos a GitHub (git push),
# 2) saca un respaldo de las 6 bases en el servidor,
# 3) en el servidor: git pull de la rama microservicios y reconstruye los contenedores que cambiaron.
# En el servidor se puede hacer lo mismo a mano:  cd ~/clinica && git pull && sudo docker compose up -d --build
set -euo pipefail
cd "$(dirname "$0")/.."
SERVIDOR="${1:-labvirgen}"
RAMA="microservicios"

echo "==> Comprobando que tus cambios están en GitHub"
git fetch -q origin "$RAMA"
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "Tienes cambios sin guardar. Haz primero:  git add ... && git commit -m '...' && git push" >&2
  exit 1
fi
if [ "$(git rev-parse HEAD)" != "$(git rev-parse "origin/$RAMA")" ]; then
  echo "Tu versión no es la misma que la de GitHub. Haz primero:  git push origin $RAMA" >&2
  exit 1
fi

echo "==> Respaldo en el servidor"
ssh "$SERVIDOR" 'cd ~/clinica && bash scripts/respaldo.sh'

echo "==> Descargando la nueva versión desde GitHub (git pull)"
ssh "$SERVIDOR" "cd ~/clinica && git pull --ff-only origin $RAMA"

echo "==> Reconstruyendo (con 2 CPU puede tardar 10-20 minutos)"
ssh "$SERVIDOR" 'cd ~/clinica && sudo docker compose up -d --build && sudo docker image prune -f >/dev/null && sudo docker compose ps --format "{{.Name}}  {{.Status}}"'
echo "Actualizado a la versión $(git rev-parse --short HEAD)."
