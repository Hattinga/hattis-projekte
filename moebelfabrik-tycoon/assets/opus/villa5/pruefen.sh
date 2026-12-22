# all checks, two at a time, then check.json
cd "$(dirname "$0")"; bash run.sh check.py -- teile & bash run.sh check.py -- flackern & wait; bash run.sh check.py -- fertig
