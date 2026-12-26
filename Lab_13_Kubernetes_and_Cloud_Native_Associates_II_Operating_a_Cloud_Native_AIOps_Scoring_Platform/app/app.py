#!/usr/bin/env python3
import json, os, signal, socket, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from prometheus_client import Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST
import redis

VERSION=os.getenv("APP_VERSION","dev")
MODEL=os.getenv("MODEL_NAME","zscore")
THRESHOLD=float(os.getenv("ANOMALY_THRESHOLD","3.0"))
STARTUP_DELAY=float(os.getenv("STARTUP_DELAY","0"))
API_TOKEN=os.getenv("API_TOKEN","")
REDIS_HOST=os.getenv("REDIS_HOST","")
PORT=int(os.getenv("PORT","8080"))
POD=socket.gethostname()
NODE=os.getenv("NODE_NAME","unknown")
STARTED=time.time()
REQUESTS=Counter("scorer_requests_total","HTTP requests handled",["path","code"])
LATENCY=Histogram("scorer_request_duration_seconds","Request latency",["path"])
ANOMALIES=Counter("scorer_anomalies_total","Anomalies detected")
REDIS_UP=Gauge("scorer_redis_up","Redis availability")
BUILD=Gauge("scorer_build_info","Build information",["version","model"])
BUILD.labels(VERSION,MODEL).set(1)
STORE=redis.Redis(host=REDIS_HOST,port=6379,socket_timeout=1,socket_connect_timeout=1) if REDIS_HOST else None

def log(**fields):
    fields.update(ts=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),pod=POD)
    print(json.dumps(fields),flush=True)

def count_scored():
    if STORE is None: return None
    try:
        total=STORE.incr("scored_total"); REDIS_UP.set(1); return int(total)
    except redis.RedisError as exc:
        REDIS_UP.set(0); log(level="error",msg="redis unavailable",error=str(exc)); return None

class Handler(BaseHTTPRequestHandler):
    server_version="anomaly-scorer/"+VERSION
    def reply(self,code,body,ctype="application/json"):
        data=body if isinstance(body,bytes) else (json.dumps(body)+"\n").encode()
        self.send_response(code); self.send_header("Content-Type",ctype)
        self.send_header("Content-Length",str(len(data))); self.end_headers()
        self.wfile.write(data); return code
    def do_GET(self):
        started=time.time(); url=urlparse(self.path); q=parse_qs(url.query); path=url.path
        if path=="/": code=self.reply(200,{"service":"anomaly-scorer","version":VERSION,"model":MODEL,"pod":POD,"node":NODE,"redis_configured":bool(REDIS_HOST),"uptime_s":round(time.time()-STARTED,1)})
        elif path=="/healthz": code=self.reply(200,{"status":"ok"})
        elif path=="/ready": code=self.reply(200,{"ready":True}) if time.time()-STARTED>=STARTUP_DELAY else self.reply(503,{"ready":False,"reason":"warming up"})
        elif path=="/score": code=self.score(q)
        elif path=="/burn": code=self.burn(q)
        elif path=="/metrics": code=self.reply(200,generate_latest(),CONTENT_TYPE_LATEST)
        else: code=self.reply(404,{"error":"not found","path":path})
        label=path if path in {"/","/healthz","/ready","/score","/burn","/metrics"} else "other"
        REQUESTS.labels(label,str(code)).inc(); LATENCY.labels(label).observe(time.time()-started)
    def score(self,q):
        if API_TOKEN and self.headers.get("X-API-Token")!=API_TOKEN: return self.reply(401,{"error":"missing or invalid X-API-Token"})
        try: value=float(q.get("value",["0"])[0])
        except ValueError: return self.reply(400,{"error":"value must be a number"})
        anomaly=abs(value)>=THRESHOLD
        if anomaly: ANOMALIES.inc()
        return self.reply(200,{"value":value,"threshold":THRESHOLD,"anomaly":anomaly,"model":MODEL,"pod":POD,"scored_total":count_scored()})
    def burn(self,q):
        try: ms=max(1,min(int(q.get("ms",["100"])[0]),2000))
        except ValueError: return self.reply(400,{"error":"ms must be an integer"})
        deadline=time.time()+ms/1000; spins=0
        while time.time()<deadline: spins+=1
        return self.reply(200,{"burned_ms":ms,"spins":spins,"pod":POD})
    def log_message(self,fmt,*args):
        if urlparse(getattr(self,"path","")).path not in {"/healthz","/ready","/metrics"}: log(level="info",client=self.client_address[0],msg=fmt%args)

def main():
    signal.signal(signal.SIGTERM,lambda *_:sys.exit(0))
    log(level="info",msg="starting",version=VERSION,model=MODEL,port=PORT,redis=REDIS_HOST or None)
    ThreadingHTTPServer(("0.0.0.0",PORT),Handler).serve_forever()
if __name__=="__main__": main()
