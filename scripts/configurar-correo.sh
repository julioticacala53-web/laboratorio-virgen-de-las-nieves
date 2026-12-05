#!/usr/bin/env bash
# Configura el envío real de correos con una cuenta de Gmail (contraseña de aplicación).
# Uso (desde tu PC):  bash scripts/configurar-correo.sh tu-correo@gmail.com
# La contraseña se escribe oculta y viaja solo por SSH al .env del servidor (nunca queda en tu PC ni en git).
set -euo pipefail
CORREO="${1:?Indica tu Gmail: bash scripts/configurar-correo.sh tu-correo@gmail.com}"
SERVIDOR="${2:-labvirgen}"
read -rsp "Pega la contraseña de aplicación de 16 letras (no se verá) y pulsa Enter: " CLAVE; echo
CLAVE="${CLAVE// /}"
[[ ${#CLAVE} -eq 16 ]] || { echo "La contraseña de aplicación debe tener 16 letras (tiene ${#CLAVE})."; exit 1; }

printf '%s\n%s\n' "$CORREO" "$CLAVE" | ssh "$SERVIDOR" 'bash -s' <<'REMOTO'
set -euo pipefail
read -r CORREO; read -r CLAVE
cd ~/clinica
cambiar() { if grep -q "^$1=" .env; then sed -i "s|^$1=.*|$1=$2|" .env; else echo "$1=$2" >> .env; fi; }
# Prueba primero que Gmail acepte la contraseña (se envía un correo de prueba a ti mismo)
printf 'From: Laboratorio Virgen de las Nieves <%s>\r\nTo: %s\r\nSubject: Prueba de correo del portal\r\n\r\nSi lees esto, el portal ya puede enviar correos reales.\r\n' "$CORREO" "$CORREO" > /tmp/prueba.eml
if ! curl -s --url smtp://smtp.gmail.com:587 --ssl-reqd --mail-from "$CORREO" --mail-rcpt "$CORREO" \
     --user "$CORREO:$CLAVE" --upload-file /tmp/prueba.eml; then
  rm -f /tmp/prueba.eml; echo "Gmail rechazó el correo o la contraseña. Revisa que sea una contraseña de APLICACIÓN."; exit 1
fi
rm -f /tmp/prueba.eml
cambiar MAIL_HOST smtp.gmail.com; cambiar MAIL_PORT 587; cambiar MAIL_AUTH true; cambiar MAIL_STARTTLS true
cambiar MAIL_USERNAME "$CORREO"; cambiar MAIL_PASSWORD "$CLAVE"; cambiar MAIL_FROM "$CORREO"
chmod 600 .env
sudo docker compose up -d backend >/dev/null 2>&1
echo "Listo: se envió un correo de prueba a $CORREO y el portal ya usa Gmail."
REMOTO
