"""Deck local HTTPS and four-singer WebRTC receiver."""
import asyncio, hashlib, json, os, re, ssl, subprocess, sys, threading
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE/'miclibs'))

def certificate(ip):
    store = BASE/'private'
    store.mkdir(mode=0o700, exist_ok=True)
    def openssl(*args, data=None):
        return subprocess.run(['openssl',*args],cwd=store,input=data,check=True,
                              stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
    if not (store/'root.pem').exists():
        openssl('req','-new','-x509','-newkey','rsa:3072','-nodes','-sha256',
                '-keyout','root.key','-out','root.tmp','-days','1825',
                '-subj','/CN=Maidong Deck Local Microphone',
                '-addext','basicConstraints=critical,CA:TRUE,pathlen:0',
                '-addext','keyUsage=critical,keyCertSign,cRLSign',
                '-addext','nameConstraints=critical,excluded;DNS:.,permitted;IP:192.168.0.0/255.255.0.0,permitted;IP:10.0.0.0/255.0.0.0,permitted;IP:172.16.0.0/255.240.0.0')
        (store/'root.tmp').replace(store/'root.pem')
    der = openssl('x509','-in','root.pem','-outform','DER')
    csr = openssl('req','-new','-newkey','rsa:2048','-nodes','-keyout','server.key',
                  '-subj','/CN=Maidong Deck')
    (store/'extensions').write_text(f"""basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth
subjectAltName=IP:{ip}
""")
    openssl('x509','-req','-CA','root.pem','-CAkey','root.key','-days','90',
            '-sha256','-extfile','extensions','-out','server.pem',data=csr)
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version=ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(store/'server.pem',store/'server.key')
    return ctx,der

class Receiver:
    def __init__(self, address):
        self.address=address
        self.loop=asyncio.new_event_loop()
        self.peers={}
        threading.Thread(target=self.loop.run_forever,daemon=True).start()

    async def drop(self, peer):
        if self.peers.pop(peer,None) is not None:
            await peer.close()

    async def play(self, peer, track):
        import av
        proc=None
        try:
            resample=av.AudioResampler(format='s16',layout='mono',rate=48000)
            while peer in self.peers:
                frame=await asyncio.wait_for(track.recv(),12)
                if proc is None:
                    proc=await asyncio.create_subprocess_exec('pw-cat','--playback','--raw',
                        '--rate','48000','--channels','1','--format','s16','--latency','15ms',
                        '-P',f'media.name="Maidong Phone Mic {self.peers[peer][1]}"','-',stdin=asyncio.subprocess.PIPE)
                    proc.stdin.transport.set_write_buffer_limits(high=3840)
                for pcm in resample.resample(frame):
                    proc.stdin.write(bytes(pcm.planes[0])[:pcm.samples*2])
                await asyncio.wait_for(proc.stdin.drain(),1)
        except Exception as e:
            print('Microphone stream ended:',type(e).__name__,flush=True)
        finally:
            if proc and proc.returncode is None:
                proc.terminate()
                await proc.wait()
            await self.drop(peer)

    async def handle(self, data, addr):
        from aiortc import RTCPeerConnection, RTCConfiguration, RTCSessionDescription
        owner=(addr,data['id'])
        if not re.fullmatch('[0-9a-f]{32}',owner[1]): return 400,{}
        if data.get('stop'):
            for peer, (key, _) in list(self.peers.items()):
                if key==owner: await self.drop(peer)
            return 200,{}
        if len(self.peers)>=4 or any(key==owner for key,_ in self.peers.values()):
            return 409,{}
        used={slot for _,slot in self.peers.values()}
        slot=next(n for n in range(1,5) if n not in used)
        # Only accept a single audio sender. ICE checks stay on the requesting device.
        lines=data['sdp'].splitlines()
        if len([x for x in lines if x.startswith('m=')])!=1 or 'a=sendonly' not in lines:
            return 400,{}
        filtered=[]
        for line in lines:
            if line.startswith('m=') and not line.startswith('m=audio '): return 400,{}
            if line.startswith('a=candidate:'):
                parts=line.split()
                if len(parts)<8 or parts[2].lower()!='udp' or parts[7]!='host': continue
                if not 1024<=int(parts[5])<=65535: continue
                parts[4]=addr
                line=' '.join(parts[:8])
            filtered.append(line)
        peer=RTCPeerConnection(RTCConfiguration(iceServers=[]))
        self.peers[peer]=(owner,slot)
        @peer.on('track')
        def track_received(track):
            asyncio.create_task(self.play(peer,track))
        @peer.on('connectionstatechange')
        async def changed():
            if peer.connectionState in ('failed','closed','disconnected'): await self.drop(peer)
        try:
            await peer.setRemoteDescription(RTCSessionDescription('\r\n'.join(filtered)+'\r\n','offer'))
            await peer.setLocalDescription(await peer.createAnswer())
            answer=peer.localDescription.sdp
            answer='\r\n'.join(x for x in answer.splitlines() if not x.startswith('a=candidate:') or x.split()[4]==self.address)+'\r\n'
            return 200,{'sdp':answer,'type':'answer','slot':slot}
        except BaseException:
            await self.drop(peer)
            raise

    def request(self,body,addr):
        future=asyncio.run_coroutine_threadsafe(self.handle(json.loads(body),addr),self.loop)
        try: return future.result(timeout=7)
        except Exception:
            future.cancel()
            raise

    async def drop_all(self):
        await asyncio.gather(*(self.drop(peer) for peer in list(self.peers)))

    def close(self):
        try: asyncio.run_coroutine_threadsafe(self.drop_all(),self.loop).result(2)
        finally: self.loop.call_soon_threadsafe(self.loop.stop)

def start(network,handler):
    from http.server import ThreadingHTTPServer
    address=str(network.ip)
    context,der=certificate(address)
    class Secure(ThreadingHTTPServer):
        def finish_request(self,request,client_address):
            request.settimeout(5)
            try:
                with context.wrap_socket(request,server_side=True) as tls:
                    self.RequestHandlerClass(tls,client_address,self)
            except (OSError,ssl.SSLError): pass
        def server_close(self):
            super().server_close()
            if hasattr(self,'receiver'): self.receiver.close()
    server=Secure((address,18766),handler)
    server.receiver=Receiver(address)
    server.der=der
    server.fingerprint=hashlib.sha256(der).hexdigest().upper()
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server
