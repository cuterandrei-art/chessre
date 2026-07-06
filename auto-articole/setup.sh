#!/usr/bin/env bash
# Instalare intr-un singur pas. Ruleaza:  bash setup.sh
set -e

cd "$(dirname "$0")"
echo "=== auto-articole: instalare ==="

# 1. Python
if ! command -v python3 >/dev/null 2>&1; then
  echo "EROARE: nu am gasit python3. Instaleaza Python 3.10+ si reia."
  exit 1
fi

# 2. Mediu virtual + dependinte
if [ ! -d .venv ]; then
  echo "-> Creez mediul virtual (.venv)..."
  python3 -m venv .venv
fi
echo "-> Instalez dependintele..."
./.venv/bin/pip install --quiet --upgrade pip
./.venv/bin/pip install --quiet -e ".[web]"

# 3. Fisiere de configurare
[ -f config.yaml ] || cp config.example.yaml config.yaml
[ -f .env ] || cp .env.example .env

# 4. Cheia Anthropic (obligatorie pentru generare)
if [ -t 0 ]; then
  CURRENT=$(grep '^ANTHROPIC_API_KEY=' .env | cut -d= -f2-)
  if [ -z "$CURRENT" ]; then
    echo ""
    echo "Ai nevoie de o cheie ANTHROPIC_API_KEY (de la https://console.anthropic.com/)."
    read -r -p "Lipeste cheia aici (sau Enter ca sa o pui mai tarziu): " KEY
    if [ -n "$KEY" ]; then
      ./.venv/bin/python - "$KEY" <<'PY'
import sys, pathlib, re
key = sys.argv[1]
p = pathlib.Path(".env")
text = p.read_text(encoding="utf-8")
text = re.sub(r'^ANTHROPIC_API_KEY=.*$', f'ANTHROPIC_API_KEY={key}', text, flags=re.M)
p.write_text(text, encoding="utf-8")
print("-> Cheia a fost salvata in .env")
PY
    fi
  fi
fi

echo ""
echo "=== Gata! ==="
echo "Porneste panoul cu:   bash start.sh"
echo "Apoi deschide:        http://localhost:8000"
