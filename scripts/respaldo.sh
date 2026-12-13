#!/usr/bin/env bash
# Copia de seguridad de las 6 bases de los microservicios (RNF-04). Ejecutar en el servidor:
#   bash scripts/respaldo.sh
# Para hacerlo cada día a las 2 a. m.:  sudo crontab -e  →  0 2 * * * cd /home/julio/clinica && bash scripts/respaldo.sh
# Crea respaldos/microservicios-AAAA-MM-DD-HHMM.tar.gz con un .sql por base y borra los de más de 30 días.
set -euo pipefail
cd "$(dirname "$0")/.."
DOCKER="docker"; docker info >/dev/null 2>&1 || DOCKER="sudo docker"
# Lee solo lo necesario del .env (sin ejecutarlo: algunos valores tienen espacios)
DB_PASSWORD=$(grep -E '^DB_PASSWORD=' .env | cut -d= -f2-)
umask 077
mkdir -p respaldos
nombre="microservicios-$(date +%F-%H%M)"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for db in ms_usuario ms_cita ms_resultado ms_auditoria; do            # PostgreSQL
  $DOCKER compose exec -T postgres pg_dump -U postgres --no-owner "$db" > "$tmp/$db.sql"
done
for db in ms_analisis ms_pago; do                                      # MySQL
  $DOCKER compose exec -T -e MYSQL_PWD="$DB_PASSWORD" mysql \
    mysqldump -uroot --single-transaction --routines --triggers --hex-blob "$db" > "$tmp/$db.sql"
done
tar -czf "respaldos/$nombre.tar.gz" -C "$tmp" .
chmod 600 "respaldos/$nombre.tar.gz"
find respaldos -name 'microservicios-*.tar.gz' -mtime +30 -delete      # conserva 30 días
echo "Respaldo creado: respaldos/$nombre.tar.gz ($(du -h "respaldos/$nombre.tar.gz" | cut -f1))"
