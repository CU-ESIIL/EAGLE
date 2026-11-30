#!/bin/bash
# Stream SatBird USA_summer.tar.gz from Google Drive into tar, keeping only non-image members.
set -o pipefail
O=/work/hdd/bjud/sammlapp/datasets_raw/satbird
U="https://drive.usercontent.google.com/download?id=1TwVpSdX97k3Y0ckeKl2u-B6W4llj9h11&export=download&confirm=t"
date -u +%FT%TZ > $O/started_utc.txt
curl -sSL --fail "$U" -w "curl: %{size_download} bytes at %{speed_download} B/s\n" \
 | tee >(sha256sum > $O/USA_summer.tar.gz.sha256) \
 | tar -xz -C $O/USA_summer --exclude='./images/*' --exclude='./images_visual/*' --exclude='./environmental/*' -v \
 > $O/members.txt
echo "exit ${PIPESTATUS[*]}" ; date -u +%FT%TZ
