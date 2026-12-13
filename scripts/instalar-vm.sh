#!/usr/bin/env bash
# Prepara una VM Ubuntu 22.04/24.04 nueva para el portal (8 GB de RAM: son 14 contenedores) (ejecutar UNA vez con: bash scripts/instalar-vm.sh)
# - Instala Docker, crea swap de 2 GB (VM pequeñas), activa el firewall (22, 80, 443) y las actualizaciones de seguridad.
set -euo pipefail

echo "==> Actualizando el sistema"
sudo apt-get update -y && sudo DEBIAN_FRONTEND=noninteractive apt-get upgrade -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y ca-certificates curl git ufw unattended-upgrades fail2ban
sudo systemctl enable --now fail2ban   # bloquea IPs que intentan adivinar el acceso SSH

if ! command -v docker >/dev/null; then
  echo "==> Instalando Docker"
  curl -fsSL https://get.docker.com | sudo sh
  sudo usermod -aG docker "$USER"
fi

if ! swapon --show | grep -q /swapfile; then
  echo "==> Creando swap de 2 GB"
  sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

echo "==> Firewall: solo SSH, HTTP y HTTPS"
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 443/udp
sudo ufw --force enable

echo "==> Actualizaciones automáticas de seguridad"
sudo dpkg-reconfigure -f noninteractive unattended-upgrades

cat <<'MSG'

Listo. Ahora:
  1) Sal y vuelve a entrar por SSH (para usar docker sin sudo).
  2) cd clinica && cp .env.example .env && nano .env
       - SITE_ADDRESS y APP_URL con el DNS de la VM
       - DB_PASSWORD y JWT_SECRET:  openssl rand -base64 48
       - CLAVE_INTERNA (clave entre microservicios):  openssl rand -hex 24
  3) docker compose up -d --build      (tarda 10-20 minutos la primera vez)
  4) Abre https://TU-DNS  (el certificado HTTPS se obtiene solo en ~30 segundos)
MSG
