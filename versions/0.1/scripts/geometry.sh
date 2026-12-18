#!/bin/sh
# Complete geometric inspection of a built production set. Does not rebuild any shot.
set -eu
./blend --python-exit-code 1 -P scripts/check_fixtures.py
./blend --python-exit-code 1 -P scripts/check_blocking.py
./blend --python-exit-code 1 -P scripts/check_seam.py -- gate street
./blend --python-exit-code 1 -P scripts/check_seam.py -- toast cups
./scripts/exterior.sh
./audit fruit flour steam coin soup toast cups
for pair in fruit:orchard fruit:support flour:flour steam:steam coin:payment soup:support toast:toast cups:toast; do
  ./blend "${pair%:*}.blend" --python-exit-code 1 -P "scripts/inspect_${pair#*:}.py"
done
./audit ducks slowcoin
./blend --python-exit-code 1 -P scripts/inspect_slowcoin.py
./blend ducks.blend --python-exit-code 1 -P scripts/inspect_ducks.py
./blend ducks.blend --python-exit-code 1 -P scripts/inspect_river.py
./blend --python-exit-code 1 -P scripts/camera_report.py
echo "Geometry verified"
