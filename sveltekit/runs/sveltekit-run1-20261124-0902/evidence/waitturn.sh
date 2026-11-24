#!/bin/bash
# waitturn.sh SESS N : waits (foreground) up to 540 s for turn.sh to finish; prints status.
EV=${SCRATCH:-SCRATCH}/runs/sveltekit-run1-20261124-0902/ev
for i in $(seq 1 27); do [ -f $EV/done-$1$2 ] && { echo DONE; tail -3 $EV/times.txt; tail -2 $EV/spend.txt; exit 0; }; sleep 20; done
echo "STILL RUNNING $(stat -f %z $EV/turn$1$2.jsonl) bytes"
