#!/bin/bash
# Scarica una volta per macchina tutto ciò che serve (circa 1 minuto). Si può rilanciare: salta ciò che c'è già.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p geo
NV=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
g(){ [ -s "geo/$1" ] || { curl -fsSL --retry 4 --retry-all-errors -o "geo/$1.tmp" "$2"; mv "geo/$1.tmp" "geo/$1"; }; }
( [ -s geo/NE2_HR_LC_SR_W_DR.tif ] || { g ne.zip https://naturalearth.s3.amazonaws.com/10m_raster/NE2_HR_LC_SR_W_DR.zip; unzip -qo geo/ne.zip -d geo; rm geo/ne.zip; } ) & A=$!
( g ita.geojson $NV/ne_10m_admin_0_countries_ita.geojson; g luoghi.geojson $NV/ne_10m_populated_places_simple.geojson
  [ -s geo/OB_LR.tif ] || { g ob.zip https://naturalearth.s3.amazonaws.com/10m_raster/OB_LR.zip; unzip -qo geo/ob.zip -d geo; rm geo/ob.zip; } ) & B=$!
( [ -d node_modules/@tabler/icons ] || npm install --no-audit --no-fund --silent ) & C=$!
( python3 -c "import edge_tts,cairosvg,PIL,numpy" 2>/dev/null || pip install --break-system-packages -q edge-tts cairosvg pillow numpy ) & D=$!
for p in $A $B $C $D; do wait $p; done
[ -s geo/mondo.jpg ] || python3 mappe.py --mondo
echo PRONTO
