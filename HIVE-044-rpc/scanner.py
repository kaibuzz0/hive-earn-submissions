"""Read-only JSON-RPC log scanner with bounded retries."""
import json, random, time, urllib.request, urllib.error
class RPCError(Exception): pass
class Limit(RPCError): pass
class Rate(RPCError): pass
class Scanner:
    def __init__(self, urls, cursor=0, chunk=100, maximum=2000, sleep=time.sleep, clock=time.monotonic):
        if not urls or cursor<0 or not 1<=chunk<=maximum: raise ValueError('invalid configuration')
        self.urls=list(urls); self.cursor=cursor; self.chunk=chunk; self.maximum=maximum; self.sleep=sleep; self.clock=clock
    def call(self,url,method,params):
        req=urllib.request.Request(url,json.dumps(dict(jsonrpc='2.0',id=1,method=method,params=params)).encode(),{'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(req,timeout=10) as r: data=json.load(r)
        except urllib.error.HTTPError as e:
            if e.code==429: raise Rate('rate limited') from e
            raise RPCError(str(e)) from e
        except (OSError,ValueError) as e: raise RPCError(str(e)) from e
        if not isinstance(data,dict) or data.get('id')!=1: raise RPCError('invalid response')
        if 'error' in data:
            e=data['error']; msg=str(e).lower()
            if 'rate limit' in msg or 'too many requests' in msg: raise Rate(msg)
            if 'range' in msg or 'too many results' in msg or 'response size' in msg: raise Limit(msg)
            raise RPCError(msg)
        if 'result' not in data: raise RPCError('missing result')
        return data['result']
    def health(self):
        result={}
        for u in self.urls:
            try: result[u]=int(self.call(u,'eth_blockNumber',[]),16)
            except (RPCError,ValueError,TypeError): result[u]=None
        return result
    def scan(self,end,consume, budget=10000, filters=None):
        if budget<1: raise ValueError('budget must be positive')
        start=self.cursor; t=self.clock(); stop=min(end+1,start+budget)
        while self.cursor<stop:
            last=min(stop-1,self.cursor+self.chunk-1); limited=False; success=False
            for u in self.urls:
                for attempt in range(3):
                    try:
                        query=dict(filters or {},fromBlock=hex(self.cursor),toBlock=hex(last))
                        logs=self.call(u,'eth_getLogs',[query])
                        if not isinstance(logs,list): raise RPCError('invalid logs')
                        consume(logs,self.cursor,last) # commit data before cursor
                        self.cursor=last+1; self.chunk=min(self.maximum,self.chunk+max(1,self.chunk//4)); success=True; break
                    except Rate:
                        self.sleep(2**attempt+random.random())
                    except Limit: limited=True; break
                    except RPCError: break
                if success: break
            if not success:
                if limited and self.chunk>1: self.chunk=max(1,self.chunk//2); continue
                raise RPCError(f'incomplete scan at {self.cursor}')
        rate=(self.cursor-start)/max(self.clock()-t,1e-9)
        return dict(cursor=self.cursor,blocks_per_second=rate,eta_seconds=max(0,end+1-self.cursor)/rate if rate else None)
