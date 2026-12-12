"""Summarize the upstream event logs without changing the recorded outcomes."""
import json, sys, statistics, hashlib
from pathlib import Path
from collections import Counter

def summarize(folder):
    results=[]
    for mode in ('plain','hint'):
        run=folder/mode
        manifest=json.loads((run/'manifest.json').read_text(encoding='utf8'))
        for v in 'ABC':
            files=sorted((run/v).glob('*.jsonl'))
            events=[[json.loads(line) for line in p.read_text(encoding='utf8').splitlines()] for p in files]
            assert len(events)==20 and all(e[-1]['event']=='session_end' for e in events)
            assert all(e[0]['pageUrl'].startswith('http://127.0.0.1:') for e in events)
            outcomes=Counter(e[-1]['meta']['outcome'] for e in events)
            assert outcomes==manifest['summary']['variants'][v]['outcomes']
            clicks=[[t['target']['text'] for t in e if t['event']=='click'] for e in events]
            last='수신 중단' if v=='A' else '주간 이메일 끄기'
            results.append(dict(mode=mode,variant=v,n=len(events),success=outcomes['success'],
                first=sum(bool(c) and c[0]==('환경 설정' if v=='A' else last) for c in clicks),
                clicks=statistics.median(map(len,clicks)),median_ms=statistics.median(e[-1]['tMs'] for e in events),
                unconfirmed=sum(bool(c) and c[-1]==last and e[-1]['meta']['outcome']!='success' for e,c in zip(events,clicks)),
                errors=sum(t['event']=='error' for e in events for t in e),
                sha256=hashlib.sha256(b''.join(p.read_bytes() for p in files)).hexdigest()))
    return results

if __name__=='__main__':
    out=Path(sys.argv[1])
    rows=summarize(out)
    for r in rows: print({k:v for k,v in r.items() if k!='sha256'})
    (out/'summary.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
