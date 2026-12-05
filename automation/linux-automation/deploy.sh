#!/usr/bin/env bash
# Пилот: простой деплой статики/приложения.
set -euo pipefail

APP_DIR="/var/www/site"
REPO_DIR="/opt/site-src"
SERVICE="site.service"

cd "$REPO_DIR"
git pull --ff-only

rsync -a --delete "$REPO_DIR/public/" "$APP_DIR/"

if systemctl list-unit-files | grep -q "^$SERVICE"; then
  systemctl restart "$SERVICE"
fi

echo "Деплой завершён: $(date '+%Y-%m-%d %H:%M:%S')"
