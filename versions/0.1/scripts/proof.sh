#!/bin/sh
# Build the two continuous proofs, the alternate takes and the construction reels.
set -eu
py=.tools/venv/bin/python
"$py" scripts/studies.py gray environment
./film keys
./film keys ducks slowcoin
./film keys --check
./film keys ducks slowcoin --check
"$py" scripts/contact.py keys --width 480 --out review/story.jpg
"$py" scripts/compare.py --samples
./film preview city --assemble
./film preview city --check
"$py" scripts/review.py preview city
"$py" scripts/boards.py city layers --profile preview
"$py" scripts/bridge_guide.py --preview
"$py" scripts/soundcheck.py output/city-preview.mp4
./film draft --assemble
./film draft slowcoin --assemble
./film draft ducks --assemble
./film draft --check
./film draft ducks slowcoin --check
./blend --python-exit-code 1 -P scripts/edit.py -- draft
./blend Edit-draft.blend --python-exit-code 1 -P scripts/check_edit.py
"$py" scripts/edit_pixels.py draft
"$py" scripts/review.py draft creek city market fruit flour steam coin soup shop gate street toast cups return ducks slowcoin
"$py" scripts/boards.py --profile draft passage toast meal coin slowcoin ducks
"$py" scripts/soundcheck.py output/Bian-River-draft.mp4 output/ducks-draft.mp4
"$py" scripts/printcheck.py proof
echo "Previews verified"
