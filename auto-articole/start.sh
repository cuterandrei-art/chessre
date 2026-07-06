#!/usr/bin/env bash
# Porneste panoul de aprobare. Ruleaza:  bash start.sh
set -e
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "Nu am gasit .venv. Ruleaza intai:  bash setup.sh"
  exit 1
fi

exec ./.venv/bin/autoart-web
