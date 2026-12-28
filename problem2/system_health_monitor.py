#!/usr/bin/env python3
"""System Health Monitoring: CPU, memory, disk, top processes. Stdlib only (psutil optional)."""
import argparse, json, os, shutil, subprocess, sys, time

def cpu_percent(interval=0.5):
    try:
        import psutil; return psutil.cpu_percent(interval=interval)
    except ImportError:
        pass
    def read():
        with open('/proc/stat') as f: p=list(map(int,f.readline().split()[1:]))
        return p[3]+p[4], sum(p)
    i1,t1=read(); time.sleep(interval); i2,t2=read()
    return round(100*(1-(i2-i1)/max(t2-t1,1)),2)

def memory():
    try:
        import psutil; m=psutil.virtual_memory()
        return {"total_gb":round(m.total/1e9,2),"used_gb":round(m.used/1e9,2),"percent":m.percent}
    except ImportError:
        info={}
        with open('/proc/meminfo') as f:
            for line in f:
                k,v=line.split(':'); info[k]=int(v.split()[0])*1024
        total,avail=info['MemTotal'],info['MemAvailable']
        return {"total_gb":round(total/1e9,2),"used_gb":round((total-avail)/1e9,2),
                "percent":round(100*(total-avail)/total,2)}

def disk(path='/'):
    u=shutil.disk_usage(path)
    return {"path":path,"total_gb":round(u.total/1e9,2),"used_gb":round(u.used/1e9,2),
            "free_gb":round(u.free/1e9,2),"percent":round(100*u.used/u.total,2)}

def top_processes(n=5):
    try:
        import psutil
        procs=sorted(psutil.process_iter(['pid','name','cpu_percent','memory_percent']),
                     key=lambda p:p.info['cpu_percent'] or 0, reverse=True)[:n]
        return [p.info for p in procs]
    except ImportError:
        out=subprocess.run(['ps','-eo','pid,comm,%cpu,%mem','--sort=-%cpu'],
                           capture_output=True,text=True).stdout.splitlines()[1:n+1]
        return [{"pid":int(l.split()[0]),"name":l.split()[1],
                 "cpu_percent":float(l.split()[2]),"memory_percent":float(l.split()[3])} for l in out]

def check(thresholds):
    report={"cpu_percent":cpu_percent(),"memory":memory(),"disk":disk(),
            "top_processes":top_processes(),"alerts":[]}
    if report["cpu_percent"]>thresholds["cpu"]: report["alerts"].append(f"CPU {report['cpu_percent']}% > {thresholds['cpu']}%")
    if report["memory"]["percent"]>thresholds["memory"]: report["alerts"].append(f"Memory {report['memory']['percent']}% > {thresholds['memory']}%")
    if report["disk"]["percent"]>thresholds["disk"]: report["alerts"].append(f"Disk {report['disk']['percent']}% > {thresholds['disk']}%")
    report["status"]="ALERT" if report["alerts"] else "OK"
    return report

if __name__=="__main__":
    ap=argparse.ArgumentParser(description="System health monitor")
    ap.add_argument('--cpu-threshold',type=float,default=80)
    ap.add_argument('--memory-threshold',type=float,default=80)
    ap.add_argument('--disk-threshold',type=float,default=90)
    ap.add_argument('--json',action='store_true')
    a=ap.parse_args()
    r=check({"cpu":a.cpu_threshold,"memory":a.memory_threshold,"disk":a.disk_threshold})
    if a.json: print(json.dumps(r,indent=2))
    else:
        print(f"Status: {r['status']}")
        print(f"CPU usage: {r['cpu_percent']}%")
        print(f"Memory: {r['memory']['used_gb']}/{r['memory']['total_gb']} GB ({r['memory']['percent']}%)")
        print(f"Disk: {r['disk']['used_gb']}/{r['disk']['total_gb']} GB ({r['disk']['percent']}%)")
        print("Top processes:")
        for p in r['top_processes']: print(f"  PID {p['pid']:<7} {p['name']:<20} CPU {p['cpu_percent']}%  MEM {p['memory_percent']}%")
        for alert in r['alerts']: print("ALERT:",alert)
    sys.exit(1 if r['alerts'] else 0)
