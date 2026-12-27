for f in build china_add germany central gpfit ranges totals atlas grid; do python3 -W ignore $f.py > log_$f.txt 2>&1 || { echo FAILED $f; tail -5 log_$f.txt; exit 1; }; done
grep -E "not found|merged" log_build.txt; grep -E "rule chosen|^HYDE" log_gpfit.txt; grep -E "hold|widen|own" log_ranges.txt; sed -n '/^year  /,/regions/p' log_atlas.txt
