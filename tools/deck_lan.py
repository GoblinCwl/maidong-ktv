#!/usr/bin/env python3
"""One-session Waydroid karaoke bridge. No root or persistent rules."""
import http.client as http
import ipaddress as ip
import socket, sys, json, os, re, secrets, subprocess, threading, time
from http.server import HTTPServer, BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit

secure=None

def stop_mic():
    global secure
    if secure:
        secure.shutdown()
        secure.server_close()
        secure=None

def addresses():
    for interface in json.loads(subprocess.check_output(['ip','-j','-4','addr','show','up'])):
        if not re.fullmatch(r'(wl|en|eth)[\w.-]+',interface['ifname']):
            continue
        for a in interface['addr_info']:
            v = ip.ip_interface(f"{a['local']}/{a['prefixlen']}")
            if any(v.ip in ip.ip_network(n) and v.network.subnet_of(ip.ip_network(n))
                   for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']):
                yield v

def android():
    for env in [dict(os.environ,XDG_DATA_HOME='/run/media/deck/SDCard/WaydroidPhoneData'),os.environ]:
        out = subprocess.run(['waydroid','status'],timeout=3,capture_output=True,text=True,env=env).stdout
        match = re.search(r'IP address:\s*(192\.168\.240\.\d+)\b',out)
        if match:
            return str(ip.ip_address(match[1]))
    raise SystemExit('请先启动 Waydroid')

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def setup(self):
        super().setup()
        self.connection.settimeout(8)
    def reply(self,code,data=b'',mime='text/plain',headers=()):
        self.send_response(code)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Frame-Options','DENY')
        for k,v in headers: self.send_header(k,v)
        self.end_headers()
        self.wfile.write(data)

class Registration(Handler):
    def do_GET(self):
        global active, guest, lan, mobile, host, token, secure
        try:
            guest=android()
            network=next(addresses(),None)
        except (SystemExit, OSError, subprocess.SubprocessError):
            return self.reply(503)
        if not network: return self.reply(503)
        if self.client_address[0] not in (guest,'192.168.240.1') or self.headers.get('Host')!='192.168.240.1:18764' or not re.fullmatch('/87(?:6[5-9]|7[0-5])',self.path):
            return self.reply(403)
        port=int(self.path[1:])
        c=http.HTTPConnection(guest,port,timeout=1)
        try:
            c.request('GET','/deck-bridge')
            if c.getresponse().read(64)!=b'deck-v1': return self.reply(403)
        except (OSError,http.HTTPException): return self.reply(503)
        finally: c.close()
        if network != lan:
            if mobile:
                stop_mic()
                mobile.shutdown()
                mobile.server_close()
                mobile=lan=None
            try:
                mobile=ThreadingHTTPServer((str(network.ip),18765),Mobile)
            except OSError: return self.reply(503)
            lan=network
            host=f'{lan.ip}:18765'
            token=secrets.token_urlsafe(18)
            threading.Thread(target=mobile.serve_forever,daemon=True).start()
            if not lan.ip.is_loopback:
                try:
                    import deck_mic
                    secure=deck_mic.start(lan,Mobile)
                except Exception as e:
                    print("HTTPS unavailable:",type(e).__name__,flush=True)
        active=(port,time.monotonic())
        self.reply(200,f'http://{host}/mobile?key={token}'.encode())

handoffs = {}
handoff_lock = threading.Lock()

def browser_link(client):
    now=time.monotonic()
    with handoff_lock:
        for path, (_, _, expiry) in list(handoffs.items()):
            if expiry<=now: del handoffs[path]
        if len(handoffs)>=128: del handoffs[next(iter(handoffs))]
        path='/join/'+secrets.token_urlsafe(18)
        handoffs[path]=(client,token,now+300)
        return path

def redeem(path,client):
    with handoff_lock:
        entry=handoffs.get(path)
        if not entry or entry[:2]!=(client,token) or entry[2]<=time.monotonic(): return False
        del handoffs[path]
        return True

class Mobile(Handler):
    def login(self,path):
        return self.reply(303,headers=[('Set-Cookie','deck='+token+'; Path=/; HttpOnly; SameSite=Lax'),('Location',path)])

    def do_GET(self):
        port,seen=active
        tls=hasattr(self.server,'receiver')
        authority=f'{lan.ip}:18766' if tls else host
        origin=('https://' if tls else 'http://')+authority
        if ip.ip_address(self.client_address[0]) not in lan.network or self.headers.get('Host')!=authority or self.headers.get('Origin',origin)!=origin:
            return self.reply(403)
        if not port or time.monotonic()-seen>45: return self.reply(503)
        u=urlsplit(self.path)
        if u.netloc or u.scheme or not self.path.startswith('/') or self.path.startswith('//'): return self.reply(400)
        client=self.client_address[0]
        wechat='micromessenger' in self.headers.get('User-Agent','').lower()
        if self.command=='GET' and self.path=='/mobile?key='+token:
            return self.login(browser_link(client) if wechat else '/mobile')
        if self.command=='GET' and self.path.startswith('/join/') and not wechat:
            if redeem(self.path,client): return self.login('/mobile#voice')
            return self.reply(410,'链接已使用或过期。请回微信点「刷新链接」，或用手机相机重新扫码。'.encode(),'text/plain; charset=utf-8')
        if tls and self.command=='GET' and self.path=='/ready.svg':
            return self.reply(200,b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>','image/svg+xml')
        cookie=SimpleCookie(self.headers.get('Cookie',''))
        if 'deck' not in cookie or cookie['deck'].value!=token: return self.reply(403)
        if self.command=='GET' and wechat:
            if self.path.startswith('/join/'):
                self.path='/mobile'
                u=urlsplit(self.path)
            if self.path=='/browser-link': return self.reply(200,browser_link(client).encode())
        if self.command=='GET' and secure and self.path=='/mic.js':
            from pathlib import Path
            return self.reply(200,Path(__file__).with_name('mic.js').read_bytes(),'application/javascript; charset=utf-8')
        if self.command=='GET' and secure and self.path=='/deck.crt':
            return self.reply(200,secure.der,'application/x-x509-ca-cert',[('Content-Disposition','attachment; filename="MaidongDeck.crt"')])
        if self.command=='GET' and secure and self.path=='/fingerprint':
            return self.reply(200,secure.fingerprint.encode())
        if tls and self.command=='POST' and self.path=='/mic':
            length=self.headers.get('Content-Length','')
            if self.headers.get('Origin')!=origin or self.headers.get('Content-Type')!='application/json':
                return self.reply(403)
            if not re.fullmatch('[0-9]{1,5}',length) or int(length)>32768 or 'Transfer-Encoding' in self.headers:
                return self.reply(400)
            try:
                code,data=self.server.receiver.request(self.rfile.read(int(length)),self.client_address[0])
                return self.reply(code,json.dumps(data).encode(),'application/json')
            except Exception as e:
                print('Microphone request:',type(e).__name__,flush=True)
                return self.reply(400)
        if not re.fullmatch(r'/mobile(?:/app\.js|/(?:logo|app)\.css)?|/res/drawable-nodpi/ktv_logo\.png|/api/v1/(?:state|hot|songs|player/(?:actions|audio|equalizer)|queue(?:/[\w%.-]+)?)',u.path):
            return self.reply(404)
        length=self.headers.get('Content-Length','0')
        if not re.fullmatch('[0-9]{1,5}',length) or int(length)>65536 or 'Transfer-Encoding' in self.headers: return self.reply(400)
        c=http.HTTPConnection(guest,port,timeout=12)
        try:
            c.request(self.command,self.path,self.rfile.read(int(length)),{'Content-Type':'application/json'})
            r=c.getresponse()
            body=r.read()
            if self.path=='/mobile' and secure:
                body=body.replace(b'</body>',b'<script src="/mic.js"></script></body>')
            self.reply(r.status,body,r.getheader('Content-Type','application/json'))
        except (OSError,http.HTTPException): self.reply(502)
        finally: c.close()
    do_DELETE=do_PATCH=do_POST=do_GET

if __name__=='__main__':
    activated='--activated' in sys.argv
    active=(0,time.monotonic())
    lan=mobile=None
    with HTTPServer(('192.168.240.1',18764),Registration,bind_and_activate=not activated) as reg:
        if activated:
            if os.getenv('LISTEN_PID')!=str(os.getpid()) or os.getenv('LISTEN_FDS')!='1':
                raise SystemExit('Missing systemd socket')
            reg.socket.close()
            reg.socket=socket.socket(fileno=3)
        reg.timeout=2
        try:
            while not activated or time.monotonic()-active[1]<45:
                reg.handle_request()
        except KeyboardInterrupt: pass
        finally:
            if mobile:
                stop_mic()
                mobile.shutdown()
                mobile.server_close()
