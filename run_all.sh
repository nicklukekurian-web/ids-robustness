#!/usr/bin/env bash
# Rebuild every result from the downloaded dataset. Needs uv (https://docs.astral.sh/uv/);
# on macOS also `brew install libomp`. See data/README.md for the download.
set -euo pipefail
cd "$(dirname "$0")"

zip=data/CICIDS2017_improved.zip
sha=97fdb91d339e2d8cf5627f981b831e5e7e400b981c58181c451a38fd03c48883
if [ ! -f data/monday.csv ]; then
  [ -f "$zip" ] || { echo "Missing $zip. See data/README.md."; exit 1; }
  echo "$sha  $zip" | shasum -a 256 -c -
  unzip -o "$zip" -d data
fi

[ -d .venv ] || uv venv --python 3.12
uv pip install -r requirements.txt

py=.venv/bin/python
export PYTHONWARNINGS=ignore::FutureWarning

$py src/data.py                       # row counts
$py src/models.py                     # self-check
$py src/controls.py --check           # self-check
$py src/attacks.py                    # self-check and mutability table
$py tests/test_attacks.py
.venv/bin/jupyter nbconvert --to notebook --execute notebooks/01_audit.ipynb --stdout > /dev/null
$py src/baselines.py
$py src/controls.py                   # intervals, shuffled labels, README results table
$py src/evasion.py
$py src/evasion.py --ablation
$py src/defense.py
$py src/stronger.py                   # slowest step

# Second dataset, only if its zip has been downloaded (see data/README.md).
if [ -f data/cicids2018/CSECICIDS2018_improved.zip ]; then
    echo "7f7b6f8065a88527bcb6e1579f088e1d0480a49903c5fd7e4e907ab238344f6e  data/cicids2018/CSECICIDS2018_improved.zip" | shasum -a 256 -c
    $py src/sample2018.py
    for step in data attacks baselines controls evasion "evasion --ablation" defense stronger; do
        set -- $step
        IDS_DATASET=2018 $py src/$1.py ${2:-}
    done
fi
