#!/usr/bin/env bash
# One-time setup on Ubuntu/Debian (Oracle Always Free VM etc.). Run:  bash deploy/setup.sh
set -e
cd "$(dirname "$0")/.."
sudo apt-get update -y
sudo apt-get install -y python3-venv python3-pip git graphviz fonts-dejavu fonts-noto-core libpango-1.0-0 libpangoft2-1.0-0 libjpeg-dev zlib1g-dev wget
[ -f /swapfile ] || { sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile && echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab; }
python3 -m venv ~/axvenv
~/axvenv/bin/pip install -q -U pip
~/axvenv/bin/pip install -q fastapi uvicorn requests ipython groq cohere google-genai python-docx ddgs fpdf2 pypdf phonenumbers reportlab pillow matplotlib jinja2 weasyprint pdfplumber plotly pandas openpyxl beautifulsoup4 lxml
[ -f ~/.axinus.env ] || cp deploy/axinus.env.example ~/.axinus.env
sudo tee /etc/systemd/system/axinus.service >/dev/null <<EOF
[Unit]
Description=AXINUS server
After=network-online.target
[Service]
User=$USER
WorkingDirectory=$PWD
Environment=PATH=$HOME/axvenv/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=$HOME/axvenv/bin/python $PWD/deploy/run.py
Restart=always
RestartSec=10
[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload && sudo systemctl enable axinus
echo "DONE. Now: nano ~/.axinus.env (add your keys) then: sudo systemctl restart axinus ; journalctl -u axinus -f"
