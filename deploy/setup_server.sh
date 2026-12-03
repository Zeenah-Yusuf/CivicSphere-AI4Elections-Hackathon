#!/usr/bin/env bash
set -euo pipefail
APP=/home/ubuntu/apps/civicsphere
cd "$APP"
if ! swapon --show | grep -q swapfile; then
  sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
  grep -q swapfile /etc/fstab || echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
fi
sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y python3-venv python3-pip curl gpg debian-keyring debian-archive-keyring apt-transport-https iptables-persistent ffmpeg
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements-server.txt
sudo cp deploy/civicsphere.service /etc/systemd/system/civicsphere.service
sudo systemctl daemon-reload
if ! command -v caddy >/dev/null; then
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo tee /etc/apt/sources.list.d/caddy-stable.list
  sudo apt-get update -y && sudo apt-get install -y caddy
fi
sudo cp deploy/Caddyfile /etc/caddy/Caddyfile
for p in 80 443; do
  sudo iptables -C INPUT -p tcp --dport $p -j ACCEPT 2>/dev/null || sudo iptables -I INPUT 1 -m state --state NEW -p tcp --dport $p -j ACCEPT
done
sudo netfilter-persistent save
echo "Setup done. Next: place .env, then run: sudo systemctl enable --now civicsphere && sudo systemctl restart caddy"
