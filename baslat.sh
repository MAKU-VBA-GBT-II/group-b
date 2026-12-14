#!/bin/sh
# LIN başlatıcı (Linux/macOS: ./baslat.sh [argümanlar])
cd "$(dirname "$0")" || exit 1
for p in python3 python; do
  if "$p" -c "import sys; sys.exit(sys.version_info < (3, 10))" >/dev/null 2>&1; then exec "$p" baslat.py "$@"; fi
done
echo "Python 3.10+ bulunamadı: https://www.python.org/downloads/" >&2
exit 1
