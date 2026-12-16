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
 pc=RTCPeerConnection(RTCConfiguration(iceServers=[]))
 pc.addTransceiver(AudioStreamTrack(),direction='sendonly')
 await pc.setLocalDescription(await pc.createOffer())
 id=secrets.token_hex(16)
 try:
  data=dict(id=id,sdp=pc.localDescription.sdp)
  code,b=await asyncio.to_thread(send,'/mic',data)
  print('answer',code)
  assert code==200
  await pc.setRemoteDescription(RTCSessionDescription(**json.loads(b)))
  await asyncio.sleep(2)
  print('connection',pc.connectionState)
  assert pc.connectionState=='connected'
  assert (await asyncio.to_thread(send,'/mic',data))[0]==409
  nodes=subprocess.check_output(['pw-dump'])
  print('PipeWire node',b'Maidong Phone Mic' in nodes)
  assert b'Maidong Phone Mic' in nodes
 finally:
  await asyncio.to_thread(send,'/mic',dict(id=id,stop=True))
  await pc.close()
asyncio.run(run())
