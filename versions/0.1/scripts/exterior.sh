#!/bin/sh
# Evaluate absolute poses, stall clearance, hems, soles and the river contacts.
set -eu
if [ "$#" = 0 ]; then set -- creek city market shop gate street return; fi
for shot do
  ./audit "$shot"
  for test in people set feet space; do
    ./blend "$shot.blend" --python-exit-code 1 -P "scripts/inspect_$test.py"
  done
  case "$shot" in
    creek|city|market|return) ./blend "$shot.blend" --python-exit-code 1 -P scripts/inspect_river.py ;;
  esac
  if [ "$shot" = market ]; then
    ./blend market.blend --python-exit-code 1 -P scripts/inspect_feet.py -- 8
  fi
done
