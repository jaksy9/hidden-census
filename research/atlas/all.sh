#!/bin/bash
# Works out the whole map again: bash research/atlas/all.sh [full|open]
# First: pip install -r research/atlas/requirements.txt && python research/atlas/get_private_files.py NAME
set -e
export HIDDEN_CENSUS_MAP=${1:-full}
case $HIDDEN_CENSUS_MAP in full|open) ;; *) echo "FAILED: there is no map '$1', only full and open"; exit 1;; esac
here=$(cd "$(dirname "$0")" && pwd); export PYTHONPATH=$here
made=$here; steps="build china_add germany central gpfit ranges totals atlas grid tests compare"
if [ "$HIDDEN_CENSUS_MAP" = open ]; then made=$here/../../open_map/how_it_was_made; steps="$steps export_open"; fi
out=$(python3 -c 'import where; print(where.B)'); rm -rf "$out"; mkdir -p "$out"   # nothing of an older run is left
for f in $steps; do
  p=$here/$f.py; [ -f "$made/$f.py" ] && p=$made/$f.py
  python3 -W ignore "$p" > "$out/log_$f.txt" 2>&1 || { echo "FAILED $f"; tail -5 "$out/log_$f.txt"; exit 1; }
done
# a few lines of the logs to look at; that one of them is missing is no error
grep -E "not found|merged" "$out/log_build.txt" || true; grep -E "rule chosen|^HYDE" "$out/log_gpfit.txt" || true; grep -E "hold|widen|own" "$out/log_ranges.txt" || true
sed -n '/^year  /,/regions/p' "$out/log_atlas.txt"
echo "code: $(git -C "$here" describe --always --dirty --abbrev=40 --exclude="*")"
echo "private data set: $(cat "$(python3 -c 'import where; print(where.WORK)')commit.txt")"
python3 "$here/same_as_before.py"
