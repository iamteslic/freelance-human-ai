#!/usr/bin/env bash
# Пилот: ежедневный бэкап сайта и базы.
set -euo pipefail

SITE_DIR="/var/www/site"
DB_NAME="site_db"
BACKUP_DIR="/var/backups/site"
KEEP_DAYS=7
STAMP="$(date +%Y-%m-%d_%H-%M)"

mkdir -p "$BACKUP_DIR"

tar -czf "$BACKUP_DIR/files_$STAMP.tar.gz" -C "$(dirname "$SITE_DIR")" "$(basename "$SITE_DIR")"
mysqldump --single-transaction "$DB_NAME" | gzip > "$BACKUP_DIR/db_$STAMP.sql.gz"

find "$BACKUP_DIR" -type f -mtime +"$KEEP_DAYS" -delete
echo "Бэкап готов: $BACKUP_DIR"
