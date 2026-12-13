#!/usr/bin/env bash
# Configura el envío real de correos con una cuenta de Gmail (contraseña de aplicación).
# Uso (desde tu PC):  bash scripts/configurar-correo.sh tu-correo@gmail.com
# La contraseña se escribe oculta y viaja solo por SSH al .env del servidor (nunca queda en tu PC ni en git).
set -euo pipefail
CORREO="${1:?Indica tu Gmail: bash scripts/configurar-correo.sh tu-correo@gmail.com}"
SERVIDOR="${2:-labvirgen}"
CLAVE="${CLAVE_CORREO:-}"
if [[ -z "$CLAVE" ]]; then
  [[ -t 0 ]] || { echo "Ejecuta este script en una terminal (necesita que escribas la clave)."; exit 1; }
  read -rsp "Pega la contraseña de aplicación de 16 letras (no se verá) y pulsa Enter: " CLAVE; echo
fi
CLAVE="${CLAVE// /}"
[[ ${#CLAVE} -eq 16 ]] || { echo "La contraseña de aplicación debe tener 16 letras (tiene ${#CLAVE})."; exit 1; }

# Instrucciones que se ejecutan en el servidor. Los datos (correo y clave) llegan aparte, por la entrada estándar.
read -r -d '' REMOTO <<'FIN' || true
set -euo pipefail
IFS= read -r CORREO; IFS= read -r CLAVE
cd ~/clinica
cambiar() { if grep -q "^$1=" .env; then sed -i "s|^$1=.*|$1=$2|" .env; else echo "$1=$2" >> .env; fi; }
EML=$(mktemp)
printf 'From: Laboratorio Virgen de las Nieves <%s>\r\nTo: %s\r\nSubject: Prueba de correo del portal\r\n\r\nSi lees esto, el portal del laboratorio ya puede enviar correos reales.\r\n' "$CORREO" "$CORREO" > "$EML"
if ! curl -sS --url smtp://smtp.gmail.com:587 --ssl-reqd --mail-from "$CORREO" --mail-rcpt "$CORREO" \
     --user "$CORREO:$CLAVE" --upload-file "$EML" 2>/tmp/smtp-error.txt; then
  rm -f "$EML"; echo "ERROR: Gmail rechazó la contraseña ($(head -c 120 /tmp/smtp-error.txt)). No se cambió nada."; rm -f /tmp/smtp-error.txt; exit 1
fi
rm -f "$EML" /tmp/smtp-error.txt
cambiar MAIL_HOST smtp.gmail.com; cambiar MAIL_PORT 587; cambiar MAIL_AUTH true; cambiar MAIL_STARTTLS true
cambiar MAIL_USERNAME "$CORREO"; cambiar MAIL_PASSWORD "$CLAVE"; cambiar MAIL_FROM "$CORREO"
chmod 600 .env
# Recrea los microservicios que envían correos para que lean el .env nuevo
sudo docker compose up -d ms-usuario-service ms-cita-service ms-pago-service ms-resultado-service >/dev/null 2>&1
echo "LISTO: Gmail aceptó la clave, te envió un correo de prueba a $CORREO y el portal ya usa Gmail."
FIN
printf '%s\n%s\n' "$CORREO" "$CLAVE" | ssh "$SERVIDOR" "bash -c $(printf '%q' "$REMOTO")"
