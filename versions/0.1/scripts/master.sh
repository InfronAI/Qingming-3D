#!/bin/sh
# Resume the approved edit. Verification commands do not render changed scenes.
set -eu
py=.tools/venv/bin/python
"$py" scripts/pin.py
./film final city --assemble
./film final coin --assemble
./film final ducks --assemble
./film final slowcoin --assemble
./film final --assemble
./film final --check
./film final ducks slowcoin --check
"$py" scripts/studies.py coin
./blend --python-exit-code 1 -P scripts/edit.py -- final
./blend Edit-final.blend --python-exit-code 1 -P scripts/check_edit.py
"$py" scripts/edit_pixels.py final
"$py" scripts/proxies.py
./blend --python-exit-code 1 -P scripts/edit.py -- proxy
./blend Edit-proxy.blend --python-exit-code 1 -P scripts/check_edit.py
"$py" scripts/edit_pixels.py proxy
./blend Edit-proxy.blend --python-exit-code 1 -P scripts/check_conform.py
"$py" scripts/check_export.py
"$py" scripts/review.py final creek city market fruit flour steam coin soup shop gate street toast cups return ducks slowcoin
"$py" scripts/printcheck.py final
"$py" scripts/mezzanine.py
"$py" scripts/compare.py
"$py" scripts/compare_check.py
"$py" scripts/verify_media.py
"$py" scripts/soundcheck.py output/Bian-River.mp4 output/Bian-River-comparison.mp4 output/city.mp4 output/coin.mp4 output/ducks.mp4
"$py" scripts/stills.py
"$py" scripts/boards.py
if [ -e renders/environment/frame_0240.png ] && [ -e renders/gray/frame_0240.png ]; then
    "$py" scripts/boards.py layers
fi
"$py" scripts/bridge_guide.py
"$py" scripts/album.py
"$py" scripts/check_album.py
"$py" scripts/motion_report.py
"$py" scripts/pin.py
echo "Master and screening room verified"
