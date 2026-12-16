#!/usr/bin/env bash
# Back up the local QuantLab database and runtime artifacts.
# Usage: bash scripts/backup.sh   (or `make backup`)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP_ROOT="${ROOT}/local_data/backups"
STAMP="$(date +%Y%m%d-%H%M%S)"
DEST="${BACKUP_ROOT}/${STAMP}"

mkdir -p "${DEST}"

copied=0

if [ -f "${ROOT}/db.sqlite3" ]; then
  cp "${ROOT}/db.sqlite3" "${DEST}/db.sqlite3"
  copied=$((copied + 1))
fi

for sub in datasets experiments models reports; do
  if [ -d "${ROOT}/local_data/${sub}" ] && [ -n "$(ls -A "${ROOT}/local_data/${sub}" 2>/dev/null || true)" ]; then
    mkdir -p "${DEST}/${sub}"
    cp -a "${ROOT}/local_data/${sub}/." "${DEST}/${sub}/"
    copied=$((copied + 1))
  fi
done

if [ "${copied}" -eq 0 ]; then
  rmdir "${DEST}" 2>/dev/null || true
  echo "Nothing to back up yet (no database or artifacts)."
  exit 0
fi

echo "Backup written to ${DEST}"
