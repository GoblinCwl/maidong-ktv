"""Live Deck smoke test. Run only with a free microphone slot. Sends silence."""
import ssl,asyncio,subprocess,pathlib,sys,http.client,json,secrets
if __name__ != "__main__":
    import unittest
    raise unittest.SkipTest("manual WebRTC integration test")
root=pathlib.Path.home()/'.config/systemd/user/maidong-deck'
sys.path.insert(0,str(root/'miclibs'))
from aiortc import RTCPeerConnection,RTCSessionDescription,RTCConfiguration, AudioStreamTrack
from urllib.parse import urlsplit
r=http.client.HTTPConnection('192.168.240.1',18764,timeout=6)
port=int(sys.argv[1]) if len(sys.argv)>1 else 8765
assert 8765<=port<=8775
r.request('GET','/'+str(port))
url=urlsplit(r.getresponse().read().decode())
assert url.hostname
ctx=ssl.create_default_context(cafile=str(root/'private/root.pem'))
def send(path,body=None,origin=None):
 c=http.client.HTTPSConnection(url.hostname,18766,context=ctx,timeout=10)
 headers={'Cookie':'deck='+url.query[4:]}
 if body:
  headers.update({'Content-Type':'application/json','Origin':origin or 'https://'+url.hostname+':18766'})
 c.request('POST' if body else 'GET',path,json.dumps(body) if body else None,headers)
 res=c.getresponse()
 return res.status,res.read()
for path in ['/mobile','/mic.js','/deck.crt','/ready.svg','/api/v1/state']:
 code,b=send(path)
 print(path,code,len(b))
 assert code==200
 if path=='/mobile':assert b'/mic.js' in b
try: assert send('/mic',{'id':'invalid'},'https://example.org')[0]==403
except ConnectionResetError: print('foreign origin rejected')
async def run():
    peers={}
    async def connect():
        pc=RTCPeerConnection(RTCConfiguration(iceServers=[]))
        pc.addTransceiver(AudioStreamTrack(),direction='sendonly')
        await pc.setLocalDescription(await pc.createOffer())
        key=secrets.token_hex(16)
        data=dict(id=key,sdp=pc.localDescription.sdp)
        code,b=await asyncio.to_thread(send,'/mic',data)
        if code==409:
            await pc.close()
            return None
        assert code==200
        answer=json.loads(b)
        slot=answer.pop('slot')
        assert slot not in peers
        peers[slot]=(key,pc)
        await pc.setRemoteDescription(RTCSessionDescription(**answer))
        return slot
    async def disconnect(slot):
        key,pc=peers.pop(slot)
        await asyncio.to_thread(send,'/mic',dict(id=key,stop=True))
        await pc.close()
    async def verify():
        await asyncio.sleep(1.6)
        nodes=subprocess.check_output(['pw-dump'])
        active={i for i in range(1,5) if f'Maidong Phone Mic {i}'.encode() in nodes}
        print('PipeWire slots',sorted(active))
        assert active==set(peers)
        assert all(pc.connectionState=='connected' for key,pc in peers.values())
    try:
        await asyncio.gather(*(connect() for _ in range(4)))
        assert len(peers)==4
        await verify()
        assert await connect() is None
        await disconnect(2)
        await verify()
        assert await connect()==2
        await verify()
    finally:
        for slot in list(peers): await disconnect(slot)
    await verify()
asyncio.run(run())
