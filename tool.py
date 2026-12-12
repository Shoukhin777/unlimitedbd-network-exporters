# Created and owned by Shoukhin.
import argparse,json
from pathlib import Path
from core import run,metrics,create_server
def main():
    p=argparse.ArgumentParser();p.add_argument("input",nargs="?");p.add_argument("--serve",type=int);a=p.parse_args()
    if (a.input is None)==(a.serve is None):p.error("select one fixture or loopback server")
    if a.serve is not None:
        srv=create_server(a.serve)
        try:srv.serve_forever()
        except KeyboardInterrupt:pass
        finally:srv.server_close()
        return
    try:
        with Path(a.input).open("rb") as f:b=f.read(2097153)
        if len(b)>2097152:raise ValueError("input limit")
        d=json.loads(b.decode());print(json.dumps({"normalized":run(d),"metrics":metrics(d)}))
    except (ValueError,TypeError,KeyError,OSError):p.error("invalid input")
if __name__=="__main__":main()
