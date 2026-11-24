import json,sys
# Lists each tool call (Bash command or tool + path) in a turn's stream-json, with errors.
res={}
calls=[]
for l in open(sys.argv[1]):
    try: e=json.loads(l)
    except: continue
    if e.get('type')=='assistant':
        for c in e['message'].get('content',[]):
            if c.get('type')=='tool_use':
                i=c['input']; d=i.get('command') or i.get('file_path') or i.get('skill') or i.get('pattern') or json.dumps(i)[:150]
                calls.append((c['id'],c['name'],d))
    if e.get('type')=='user':
        c=e['message'].get('content')
        if isinstance(c,list):
            for x in c:
                if x.get('type')=='tool_result' and x.get('is_error'):
                    t=x.get('content'); t=t if isinstance(t,str) else json.dumps(t)
                    res[x['tool_use_id']]=t[:250]
    if e.get('type')=='result': print('RESULT turns',e.get('num_turns'),'cost',e.get('total_cost_usd'),'ms',e.get('duration_ms'),'denials',len(e.get('permission_denials',[])))
for i,n,d in calls:
    print('-',n,':',d.replace('\n',' ')[:260]); 
    if i in res: print('   ERR:',res[i].replace('\n',' '))
