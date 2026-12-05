#!/usr/bin/env bash
# Copia de seguridad de la base de datos (RNF-04). Uso: bash scripts/respaldo.sh
# Para hacerlo cada día a las 2 a. m.:  crontab -e  →  0 2 * * * cd ~/clinica && bash scripts/respaldo.sh
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; source .env; set +a
mkdir -p respaldos
archivo="respaldos/laboratorio-$(date +%F-%H%M).sql.gz"
docker compose exec -T db pg_dump -U "$DB_USER" "$DB_NAME" | gzip > "$archivo"
chmod 600 "$archivo"
find respaldos -name '*.sql.gz' -mtime +30 -delete    # conserva 30 días
echo "Respaldo creado: $archivo"
