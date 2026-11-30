#!/bin/bash
# Stage 0a (done once for USA_summer, 2026-11-29 18:08-19:44 UTC on Delta): stream SatBird's original Google Drive
# archive and extract only its non-image members (images/, images_visual/, environmental/ skipped; ~100 GB streamed,
# nothing large stored). Writes started_utc.txt, the sha256 of the streamed archive and the member list next to the
# extract. tar ends with "trailing garbage ignored" / exit 2 after the last member; the extract is complete
# (122,593 hotspots = target files = split CSV rows). Next: 00_build_hf_season.py (repackage + upload to HF).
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
