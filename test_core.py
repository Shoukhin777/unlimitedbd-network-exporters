# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_metrics(self):
        from core import metrics;self.assertIn("unlimitedbd_network_rx_bytes_total 10000",metrics(E))
    def test_source_down(self):
        from core import metrics,FIELDS;d=dict(supported=False,interfaces=0,**{k:0 for k in FIELDS});self.assertEqual(metrics(d).count("_total"),0)
    def test_bad(self):
        self.assertRaises(ValueError,run,dict(E,rx_bytes=-1))
    def test_parse(self):
        from core import parse_proc;r=parse_proc("Inter-| Receive | Transmit\n face | bytes packets errs drop fifo frame compressed multicast | bytes packets errs drop fifo colls carrier compressed\n demo: 1 2 3 4 0 0 0 0 5 6 7 8 0 0 0 0\n");self.assertEqual((r["rx_bytes"],r["tx_bytes"],r["tx_dropped"]),(1,5,8))
    def test_bad_header(self):
        from core import parse_proc;self.assertRaises(ValueError,parse_proc,"not data")
    def test_actual_collection(self):
        from core import collect;self.assertIs(type(collect()["supported"]),bool)
    def test_http(self):
        import threading,http.client
        from core import create_server
        srv=create_server(source=lambda:E);t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
        try:
            c=http.client.HTTPConnection("127.0.0.1",srv.server_port,timeout=3);c.request("GET","/metrics");r=c.getresponse();self.assertEqual(r.status,200);self.assertIn(b"unlimitedbd_network_source_up 1",r.read());c.close()
        finally:srv.shutdown();srv.server_close();t.join(5)
    def test_unknown_path(self):
        import threading,http.client
        from core import create_server
        srv=create_server(source=lambda:E);t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
        try:
            c=http.client.HTTPConnection("127.0.0.1",srv.server_port,timeout=3);c.request("GET","/other");r=c.getresponse();self.assertEqual(r.status,404);r.read();c.close()
        finally:srv.shutdown();srv.server_close();t.join(5)
