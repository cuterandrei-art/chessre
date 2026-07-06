#!/usr/bin/env bash
# ===== PORNESTE auto-articole (Mac) =====
# Dublu-click pe acest fisier (in Finder). La prima pornire instaleaza singur,
# apoi doar porneste. Cheia o adaugi in browser, la pagina ⚙ Setari.
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Nu am gasit Python 3. Descarca-l de la https://www.python.org/downloads/"
  echo "apoi ruleaza din nou acest fisier."
  read -n 1 -s -r -p "Apasa o tasta ca sa inchizi..."
  exit 1
fi

if [ ! -d .venv ]; then
  echo "Prima pornire: instalez tot ce trebuie... (1-2 minute, o singura data)"
  python3 -m venv .venv
  ./.venv/bin/pip install --quiet --upgrade pip
  ./.venv/bin/pip install --quiet -e ".[web]"
fi

[ -f config.yaml ] || cp config.example.yaml config.yaml
[ -f .env ] || cp .env.example .env

echo ""
echo "Pornesc panoul. Se deschide singur in browser: http://localhost:8000"
echo "(Prima data: apasa 'Setari' si lipeste cheia Anthropic.)"
echo "Opreste cu Ctrl+C."
echo ""
exec ./.venv/bin/autoart-web
