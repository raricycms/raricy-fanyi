#!/usr/bin/env bash
set -euo pipefail

# CentOS/RHEL setup script for Raricy Fanyi
# - Creates Python venv
# - Installs dependencies
# - Downloads English-related Argos models (zh/en/ja/ru)
# - Prints how to start the server on port 9198

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

# Ensure Python3 and pip available
if ! command -v python3 >/dev/null 2>&1; then
	echo "python3 is required. On CentOS, try: sudo yum install -y python3 python3-pip" >&2
	exit 1
fi

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

# Some environments may need build tools for sentencepiece if wheel unavailable
# Uncomment if needed:
# sudo yum groupinstall -y "Development Tools"
# sudo yum install -y cmake

pip install -r requirements.txt || {
	echo "Standard install failed; trying dependency-by-dependency workaround..." >&2
	pip install sentencepiece==0.1.99 ctranslate2==3.20.0 || true
	pip install argostranslate==1.9.1 --no-deps
	pip install flask==3.0.3 waitress==3.0.0
}

# Download English-related models for zh/en/ja/ru
python download_quartet_models.py || true

cat <<'EOT'

Setup complete.

To start the server on port 9198:

  source .venv/bin/activate
  python app.py

Then open: http://127.0.0.1:9198/

If accessing remotely, ensure firewall allows TCP/9198.
On CentOS you may need:

  sudo firewall-cmd --add-port=9198/tcp --permanent
  sudo firewall-cmd --reload

EOT
