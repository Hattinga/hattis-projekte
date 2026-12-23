# all checks side by side, then check.json
cd "$(dirname "$0")"; for p in halle lager fahrt lkw flackern; do bash run.sh check.py -- $p & done; wait; bash run.sh check.py -- fertig
