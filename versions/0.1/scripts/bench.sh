#!/bin/sh
set -eu
for shot do
  ./build "$shot" > "review/$shot-build.log" 2>&1
  ./blend "$shot.blend" --python-exit-code 1 -P scripts/check.py >> "review/$shot-build.log" 2>&1
done
