# Created and owned by Shoukhin.
import json,re
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit:raise ValueError("invalid text")
    return x
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
FIELDS=("rx_bytes","tx_bytes","rx_packets","tx_packets","rx_errors","tx_errors","rx_dropped","tx_dropped")
def run(d):
    if type(d["supported"]) is not bool:raise ValueError("invalid availability")
    n=num(d["interfaces"],0,4096);out={"supported":d["supported"],"interfaces":n}
    for k in FIELDS:out[k]=num(d[k],0,2**80-1)
    if not out["supported"] and any(out[k] for k in ("interfaces",*FIELDS)):raise ValueError("unavailable metrics must be empty")
    return out
def parse_proc(s):
    if not isinstance(s,str) or len(s)>1048576:raise ValueError("input limit")
    lines=s.splitlines()
    if len(lines)<2 or "Receive" not in lines[0] or "Transmit" not in lines[0]:raise ValueError("bad header")
    result={k:0 for k in FIELDS};seen=set()
    for line in lines[2:]:
        if not line.strip():continue
        name,sep,body=line.rpartition(":");parts=body.split();name=name.strip()
        if not sep or not name or name in seen or len(parts)!=16 or any(not v.isascii() or not v.isdecimal() or len(v)>20 for v in parts):raise ValueError("bad interface row")
        seen.add(name)
        if len(seen)>4096:raise ValueError("interface limit")
        a=[num(int(x),0,2**64-1) for x in parts]
        for k,v in zip(FIELDS,[a[0],a[8],a[1],a[9],a[2],a[10],a[3],a[11]]):result[k]+=v
    return run(dict(result,supported=True,interfaces=len(seen)))
def collect():
    try:
        with Path("/proc/net/dev").open("rb") as f:b=f.read(1048577)
        return parse_proc(b.decode("utf-8"))
    except (OSError,ValueError,UnicodeError):return dict(supported=False,interfaces=0,**{k:0 for k in FIELDS})
def metrics(d):
    r=run(d);lines=["# TYPE unlimitedbd_network_source_up gauge","unlimitedbd_network_source_up "+str(int(r["supported"]))]
    if r["supported"]:
        lines+=["# TYPE unlimitedbd_network_interfaces gauge","unlimitedbd_network_interfaces "+str(r["interfaces"])]
        for k in FIELDS:
            name="unlimitedbd_network_"+k+"_total";lines.extend(["# TYPE "+name+" counter",name+" "+str(r[k])])
    return "\n".join(lines)+"\n"
def create_server(port=0,source=collect):
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(3);super().setup()
        def log_message(self,*args):pass
        def do_GET(self):
            if self.path!="/metrics" or self.headers.get("Host") not in ("127.0.0.1:"+str(self.server.server_port),"localhost:"+str(self.server.server_port)):
                self.send_error(404);return
            try:b=metrics(source()).encode("ascii")
            except Exception:self.send_error(503);return
            self.send_response(200);self.send_header("Content-Type","text/plain; version=0.0.4; charset=utf-8");self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(b)
    return HTTPServer(("127.0.0.1",num(port,0,65535)),Handler)
