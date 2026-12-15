#!/usr/bin/env bash
# Sets up CivicSphere NG on a fresh Azure Ubuntu 24.04 VM: backend (FastAPI) + web app (Node) behind Caddy (HTTPS).
# Before running: copy the backend settings file to ~/civicsphere.env on this VM.
# Usage:  bash azure_setup.sh civicsphere-ng.southafricanorth.cloudapp.azure.com
# Safe to run again (it updates the code and restarts the services).
set -euo pipefail

DOMAIN="${1:?Give the DNS name, e.g. civicsphere-ng.southafricanorth.cloudapp.azure.com}"
APP="$HOME/apps/civicsphere"
REPO="https://github.com/Zeenah-Yusuf/CivicSphere-AI4Elections-Hackathon.git"
ME="$(whoami)"
[ -f "$HOME/civicsphere.env" ] || { echo "Missing ~/civicsphere.env (copy the backend .env first)"; exit 1; }

echo "== 1/8 System packages"
sudo apt-get update -y
sudo apt-get install -y python3-venv python3-pip python3-dev build-essential git curl ffmpeg \
  debian-keyring debian-archive-keyring apt-transport-https gnupg

echo "== 2/8 Node.js 22 and Caddy"
if ! command -v node >/dev/null || ! node -v | grep -q '^v22'; then
  curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
  sudo apt-get install -y nodejs
fi
if ! command -v caddy >/dev/null; then
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo tee /etc/apt/sources.list.d/caddy-stable.list >/dev/null
  sudo apt-get update -y && sudo apt-get install -y caddy
fi

echo "== 3/8 Swap (safety margin for the language model)"
if ! swapon --show | grep -q /swapfile; then
  sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

echo "== 4/8 Code"
mkdir -p "$HOME/apps"
[ -d "$APP/.git" ] || git clone "$REPO" "$APP"
cd "$APP" && git pull --ff-only
cp "$HOME/civicsphere.env" "$APP/.env" && chmod 600 "$APP/.env"
grep -q "https://$DOMAIN" .env || sed -i "s#^CORS_ORIGINS=\(.*\)#CORS_ORIGINS=\1,https://$DOMAIN#" .env
mkdir -p private/evidence models

echo "== 5/8 Python environment (CPU-only PyTorch, much smaller download)"
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip wheel
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
python -m scripts.train_triage
HF_HUB_OFFLINE=0 python - <<'PY'
from sentence_transformers import SentenceTransformer
SentenceTransformer("BAAI/bge-m3")
print("language model downloaded")
PY
deactivate

echo "== 6/8 Web app (built for this server, API on the same address)"
cd "$APP/frontend"
echo "VITE_API_BASE_URL=https://$DOMAIN" > .env
npm install --no-audit --no-fund
NITRO_PRESET=node-server npm run build
cd "$APP"

echo "== 7/8 Services"
sudo tee /etc/systemd/system/civicsphere.service >/dev/null <<EOF
[Unit]
Description=CivicSphere NG API
After=network-online.target
Wants=network-online.target

[Service]
User=$ME
WorkingDirectory=$APP
Environment=HF_HUB_OFFLINE=1
ExecStart=$APP/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
sudo tee /etc/systemd/system/civicsphere-web.service >/dev/null <<EOF
[Unit]
Description=CivicSphere NG web app
After=network-online.target

[Service]
User=$ME
WorkingDirectory=$APP/frontend
Environment=PORT=3000
Environment=HOST=127.0.0.1
Environment=NODE_ENV=production
ExecStart=/usr/bin/node $APP/frontend/.output/server/index.mjs
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
sudo tee /etc/caddy/Caddyfile >/dev/null <<EOF
$DOMAIN {
    encode gzip
    @api path /v1/* /docs /docs/* /openapi.json /redoc
    handle @api {
        reverse_proxy 127.0.0.1:8000
    }
    handle {
        reverse_proxy 127.0.0.1:3000
    }
}
EOF
sudo systemctl daemon-reload
sudo systemctl enable civicsphere civicsphere-web caddy >/dev/null
sudo systemctl restart civicsphere civicsphere-web caddy

echo "== 8/8 Waiting for the API to load the model (up to 5 minutes)"
for i in $(seq 1 60); do
  if curl -fs http://127.0.0.1:8000/v1/health >/dev/null; then echo "API is up"; break; fi
  sleep 5
done
curl -s -o /dev/null -w "API local: %{http_code}\n" http://127.0.0.1:8000/v1/health || true
curl -s -o /dev/null -w "Web app local: %{http_code}\n" http://127.0.0.1:3000/ || true
sleep 10
curl -s -o /dev/null -w "Public HTTPS API: %{http_code}\n" "https://$DOMAIN/v1/health" || true
curl -s -o /dev/null -w "Public HTTPS web app: %{http_code}\n" "https://$DOMAIN/" || true
echo "Done. Open https://$DOMAIN"
