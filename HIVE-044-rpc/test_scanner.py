import unittest, threading,json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from scanner import Scanner,RPCError
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_POST(self):
        q=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if self.path=='/rate': self.send_response(429); self.end_headers(); return
        if self.path=='/fail': self.send_response(503); self.end_headers(); return
        d={'jsonrpc':'2.0','id':1,'result':'0x64'}
        if q['method']=='eth_getLogs':
            p=q['params'][0]; a,b=int(p['fromBlock'],16),int(p['toBlock'],16)
            if b-a+1>4: d.pop('result'); d['error']={'code':-32000,'message':'range too large'}
            else: d['result']=[{'blockNumber':hex(i)} for i in range(a,b+1)]
        self.send_response(200); self.end_headers(); self.wfile.write(json.dumps(d).encode())
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.server=ThreadingHTTPServer(('127.0.0.1',0),Handler); threading.Thread(target=c.server.serve_forever,daemon=True).start(); c.url='http://127.0.0.1:'+str(c.server.server_port)
    @classmethod
    def tearDownClass(c): c.server.shutdown(); c.server.server_close()
    def test_adaptive(self):
        s=Scanner([self.url],chunk=8); seen=[]; s.scan(15,lambda logs,a,b:seen.extend(logs)); self.assertEqual(len(seen),16); self.assertEqual(s.cursor,16); self.assertGreater(s.chunk,2)
    def test_rate(self):
        delays=[]; s=Scanner([self.url+'/rate',self.url],chunk=2,sleep=delays.append); s.scan(1,lambda *a:None); self.assertEqual(len(delays),3); self.assertTrue(all(2**i<=d<2**i+1 for i,d in enumerate(delays)))
    def test_hold(self):
        s=Scanner([self.url+'/fail']); self.assertRaises(RPCError,s.scan,9,lambda *a:None); self.assertEqual(s.cursor,0)
    def test_failover(self):
        s=Scanner([self.url+'/fail',self.url],chunk=2); s.scan(1,lambda *a:None); self.assertEqual(s.cursor,2)
    def test_budget_eta(self):
        times=iter([0,2]); s=Scanner([self.url],chunk=2,clock=lambda:next(times)); r=s.scan(9,lambda *a:None,budget=4); self.assertEqual(r,dict(cursor=4,blocks_per_second=2,eta_seconds=3))
    def test_health(self): self.assertEqual(Scanner([self.url]).health()[self.url],100)
    def test_consumer_failure(self):
        s=Scanner([self.url],chunk=2)
        def fail(*a): raise ValueError('disk failure')
        self.assertRaises(ValueError,s.scan,1,fail); self.assertEqual(s.cursor,0)
if __name__=='__main__': unittest.main()
