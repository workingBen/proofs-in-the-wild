#!/bin/bash
# turn.sh SESS N "message"   (SESS = A|B|C; rules in ev/allowed-SESS.txt)
S=$SCRATCH
PIW=~/AGENT-PROJECTS/piw-clean
RID=rails-run1-20261123-1513; R=$S/runs/$RID; EV=$R/ev
SE=$1; N=$2; MSG=$3; SF=$EV/session-$SE.txt; AF=$EV/allowed-$SE.txt
used=$(awk 'END{print ($3==""?0:$3)}' $EV/spend.txt 2>/dev/null); used=${used:-0}
left=$(python3 -c "print(round(5.00-float('$used'),2))")
python3 -c "import sys; sys.exit(0 if float('$left')>=0.25 else 1)" || { echo "BUDGET LOW $left" >> $EV/friction-notes.txt; exit 9; }
args=(-p --output-format stream-json --verbose --permission-mode acceptEdits --model claude-sonnet-5-5 --settings $R/evidence/allow-settings.json --max-budget-usd $left)
[ -f $SF ] && args+=(--resume $(cat $SF))
[ -f $EV/adddir.txt ] && args+=(--add-dir $R/repo)
if [ -s $AF ]; then
  rules=(); while IFS= read -r l; do [ -n "$l" ] && rules+=("$l"); done < $AF
  args+=(--allowedTools "${rules[@]}")
fi
echo "$(date -u +%FT%TZ) turn $SE$N start" >> $EV/times.txt
PIW_META=$EV/meta-$SE$N.json $R/evidence/clean-claude $R/repo/rails $RID "${args[@]}" -- "$MSG" < /dev/null > $EV/turn$SE$N.jsonl 2> $EV/turn$SE$N.stderr &
PID=$!
start=$(date +%s); last=$(date +%s); size=0; hung=0
while kill -0 $PID 2>/dev/null; do
  sleep 20
  ns=$(stat -f %z $EV/turn$SE$N.jsonl 2>/dev/null || echo 0); now=$(date +%s)
  [ "$ns" != "$size" ] && { size=$ns; last=$now; }
  if [ $((now-last)) -gt 600 ] || [ $((now-start)) -gt 1500 ]; then
    pkill -P $PID; pkill -f "claude.*--resume.*$(cat $SF 2>/dev/null || echo NOSESSION)" ; kill $PID 2>/dev/null; hung=1
    echo "$(date -u +%H:%MZ) T$SE$N HANG: killed claude (idle/limit)" >> $EV/friction-notes.txt; break
  fi
done
wait $PID 2>/dev/null; rc=$?
echo "$(date -u +%FT%TZ) turn $SE$N end rc=$rc hung=$hung" >> $EV/times.txt
python3 - <<PY
import json,sys
ev="$EV"; n=$N; se="$SE"
sess=None; cost=0.0; denials=[]; text=""
for l in open(f"{ev}/turn{se}{n}.jsonl"):
    try: e=json.loads(l)
    except: continue
    if e.get("type")=="system" and e.get("session_id") and not sess: sess=e["session_id"]
    if e.get("type")=="result":
        cost=e.get("total_cost_usd",0) or 0; denials=e.get("permission_denials",[]); text=e.get("result","")
import os
if sess and not os.path.exists(f"{ev}/session-{se}.txt"): open(f"{ev}/session-{se}.txt","w").write(sess)
prev=0.0
try: prev=float(open(f"{ev}/spend.txt").read().strip().splitlines()[-1].split()[2])
except: pass
open(f"{ev}/spend.txt","a").write(f"{se}{n} {cost:.4f} {prev+cost:.4f}\n")
open(f"{ev}/summary{se}{n}.txt","w").write("DENIALS:\n"+"\n".join(json.dumps(d.get("tool_input"))[:300] if isinstance(d,dict) else str(d) for d in denials)+"\n\nRESULT:\n"+text+"\n")
PY

[ -f $R/repo/meta.json ] && { mv $R/repo/meta.json $EV/meta-stray-$SE$N.json; echo "meta.json landed in repo" >> $EV/friction-notes.txt; }
echo "$(date -u +%FT%TZ) turn $SE$N summarized" >> $EV/times.txt; touch $EV/done-$SE$N
