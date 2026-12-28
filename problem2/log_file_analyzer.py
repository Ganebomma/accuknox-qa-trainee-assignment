#!/usr/bin/env python3
"""Log File Analyzer: counts ERROR/WARNING/INFO, top messages, error rate. Stdlib only."""
import argparse, json, re, sys
from collections import Counter

LEVELS=["ERROR","WARNING","WARN","INFO","DEBUG","CRITICAL"]
PAT=re.compile(r'\b(ERROR|WARNING|WARN|INFO|DEBUG|CRITICAL)\b[:\s-]*(.*)',re.I)

def analyze(path):
    counts=Counter(); messages=Counter(); total=0; unmatched=0
    with open(path,errors='ignore') as f:
        for line in f:
            total+=1
            m=PAT.search(line)
            if not m: unmatched+=1; continue
            level=m.group(1).upper()
            if level=="WARN": level="WARNING"
            counts[level]+=1
            msg=re.sub(r'\d+','#',m.group(2).strip())[:120]
            if level in ("ERROR","CRITICAL") and msg: messages[msg]+=1
    errors=counts["ERROR"]+counts["CRITICAL"]
    return {"file":path,"total_lines":total,"unmatched_lines":unmatched,
            "counts":dict(counts),"error_rate_percent":round(100*errors/total,2) if total else 0,
            "top_error_messages":[{"message":m,"count":c} for m,c in messages.most_common(5)]}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description="Log file analyzer")
    ap.add_argument('logfile'); ap.add_argument('--json',action='store_true')
    a=ap.parse_args()
    try: r=analyze(a.logfile)
    except FileNotFoundError:
        print(f"Error: file not found: {a.logfile}",file=sys.stderr); sys.exit(2)
    if a.json: print(json.dumps(r,indent=2))
    else:
        print(f"File: {r['file']}\nTotal lines: {r['total_lines']}  Unmatched: {r['unmatched_lines']}")
        for lvl in ["CRITICAL","ERROR","WARNING","INFO","DEBUG"]:
            print(f"{lvl}: {r['counts'].get(lvl,0)}")
        print(f"Error rate: {r['error_rate_percent']}%")
        print("Top error messages:")
        for t in r['top_error_messages']: print(f"  {t['count']}x  {t['message']}")
