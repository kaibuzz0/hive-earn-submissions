import argparse,json,re
from datetime import datetime,timedelta
from pathlib import Path

def stamp(s):
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('timezone required')
    return d

def analyze(messages,now,hours=3,start=8,end=18,members=()):
    status={m:{'last':None,'subject':'','status':''} for m in members}; decisions={}; gates={}; warnings=0; valid=[]; seen=set()
    for m in messages:
        try:
            n=m['seq']; t=stamp(m['timestamp']); a=m['author']; s=m['text']; subject=m.get('subject','general')
            if type(n) is not int or n in seen or not all(isinstance(x,str) and x.strip() for x in (a,s,subject)) or t>now: raise ValueError()
            seen.add(n); valid.append((n,t,a,s,subject))
        except (ValueError,TypeError,KeyError,AttributeError): warnings+=1
    for n,t,a,s,subject in sorted(valid):
        row=status.setdefault(a,{'last':None,'subject':'','status':''}); row['last']=max(t,row['last'] or t)
        kind,_,body=s.partition(':'); kind=kind.strip().upper(); body=body.strip()
        if kind in ('STATUS','DONE','BLOCKED'): row.update(subject=subject,status=f'{kind}: {body}')
        if kind in ('APPROVED','PARKED','REJECTED','RESUMED'): decisions.setdefault(subject,[]).append((n,t,kind,body))
        if kind=='AUDIT' and body: gates[(subject,body)]={'submitted':t,'seq':n,'verdict':'waiting'}
        if kind in ('PASS','PASS WITH NOTES','FAIL'):
            item,_,notes=body.partition('|'); key=(subject,item.strip())
            if key in gates: gates[key].update(verdict=kind,verdict_seq=n,notes=notes.strip())
            else: warnings+=1
    active=start<=now.hour<end if start<end else now.hour>=start or now.hour<end
    silent=[a for a,r in status.items() if active and (r['last'] is None or now-r['last']>timedelta(hours=hours))]
    return status,decisions,gates,silent,warnings

def digest(result,now):
    status,decisions,gates,silent,warnings=result
    out=['# Daily operations digest',f'As of {now.isoformat()}',f'Warnings: {warnings}','## Status board']
    for a,r in sorted(status.items()): out.append(f"- {a}: {r['subject']} | {r['status']} | last: {r['last']}")
    out+=['## Decision archive']
    for subject,rows in sorted(decisions.items()):
        out.append(f'### {subject}')
        for i,(n,t,k,b) in enumerate(rows): out.append(f'- #{n} {t.isoformat()} {k}: {b}'+(' **IN FORCE**' if i==len(rows)-1 else ''))
    out+=['## Decisions changed today']
    for subject,rows in sorted(decisions.items()):
        for n,t,k,b in rows:
            if t.astimezone(now.tzinfo).date()==now.date(): out.append(f'- {subject}: #{n} {k}: {b}')
    out+=['## Audit gates']
    for (subject,item),g in sorted(gates.items()):
        detail=f"waiting {(now-g['submitted']).total_seconds()/3600:.2f} hours" if g['verdict']=='waiting' else f"{g['verdict']} (#{g['verdict_seq']}) {g['notes']}"
        out.append(f"- {subject}/{item}: #{g['seq']} {detail}")
    out+=['## Silent members',*(f'- {a}' for a in sorted(silent))]; return '\n'.join(out)+'\n'

def main():
    p=argparse.ArgumentParser(); p.add_argument('log'); p.add_argument('--now',required=True); p.add_argument('--hours',type=float,default=3); p.add_argument('--start',type=int,default=8); p.add_argument('--end',type=int,default=18); p.add_argument('--output'); a=p.parse_args()
    try:
        data=json.loads(Path(a.log).read_text()); now=stamp(a.now)
        if not isinstance(data,dict) or not isinstance(data.get('messages'),list): raise ValueError('messages must be a list')
        if not 0<=a.start<24 or not 0<=a.end<24 or a.hours<=0: raise ValueError('invalid window or threshold')
        members=data.get('members',[])
        if not isinstance(members,list) or not all(isinstance(m,str) for m in members): raise ValueError('members must be strings')
        output=digest(analyze(data['messages'],now,a.hours,a.start,a.end,members),now)
        if a.output: Path(a.output).write_text(output)
        else: print(output,end='')
    except (ValueError,OSError) as e: p.error(str(e))
if __name__=='__main__': main()
