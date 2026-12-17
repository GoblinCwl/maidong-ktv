#!/usr/bin/python3
"""Forward gamepad actions only to the focused Maidong Cage window."""
import os,sys,struct,fcntl,glob,time,subprocess,select,re,pathlib
from pathlib import Path
app='2840525477'
os.environ.pop('LD_PRELOAD',None)
os.environ.pop('LD_LIBRARY_PATH',None)
buttons={304:'Return',305:'e',307:'F3',308:'F4',310:'Prior',311:'Next',314:'F2',315:'Escape',544:'Up',545:'Down',546:'Left',547:'Right'}
arrows={0:('Left','Right'),1:('Up','Down'),16:('Left','Right'),17:('Up','Down')}
def output(*cmd):
 return subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=1).stdout
def focus():
 active=output('xprop','-root','_NET_ACTIVE_WINDOW').strip().split()[-1]
 if not re.fullmatch('0x[1-9a-f][0-9a-f]*',active):return
 if '"麦动 Deck"' not in output('xprop','-id',active,'_NET_WM_NAME'):return
 if Path('/tmp/.X11-unix/X0').exists():
  game=output('xprop','-display',':0','-root','GAMESCOPE_FOCUSED_APP','GAMESCOPE_FOCUSED_WINDOW')
  if 'GAMESCOPE_FOCUSED_APP(CARDINAL)' in game and ('= '+app not in game or '= '+str(int(active,16)) not in game):return
 return active
def send(key):
 try:
  w=focus()
  if w:subprocess.run(['xdotool','key','--window',w,'--delay','45',key],timeout=1,stderr=subprocess.DEVNULL)
 except (IndexError,OSError,subprocess.TimeoutExpired):pass
def main():
 owner=int(sys.argv[1]) if len(sys.argv)>1 else None
 devices={}; held={}; last={}; scan=0
 while owner is None or Path(f"/proc/{owner}").exists():
  now=time.monotonic()
  if now>=scan:
   scan=now+1
   for p in glob.glob('/dev/input/js*'):
    if any(v[0]==p for v in devices.values()):continue
    f=None
    try:
     f=os.open(p,os.O_RDONLY|os.O_NONBLOCK)
     axes=fcntl.ioctl(f,0x80406a32,bytes(64))
     codes=struct.unpack('512H',fcntl.ioctl(f,0x84006a34,bytes(1024)))
     if 304 not in codes:os.close(f);continue
     devices[f]=(p,axes,codes)
     print("connected",p,flush=True)
    except OSError:
     if f is not None:os.close(f)
  for f in select.select(list(devices),[],[],.04)[0]:
   try:
    raw=os.read(f,4096)
    if not raw:raise OSError
   except OSError:
    os.close(f);devices.pop(f);held={k:v for k,v in held.items() if k[0]!=f};continue
   p,axes,codes=devices[f]
   for _,v,k,n in struct.iter_unpack('IhBB',raw):
    if k&128:continue
    ident=(f,k,n);key=None
    if k==1 and v:key=buttons.get(codes[n])
    if k==2 and axes[n] in arrows and abs(v)>17500:key=arrows[axes[n]][int(v>0)]
    if not key:held.pop(ident,None);continue
    if held.get(ident,[None])[0]==key:continue
    now=time.monotonic()
    held[ident]=[key,now+.43]
    if now-last.get(key,(-1,0))[1]>.105 or last[key][0]==f:
     send(key);last[key]=(f,now)
  now=time.monotonic()
  for ident,(key,deadline) in held.items():
   if key in ('Up','Down','Left','Right') and now>deadline:
    held[ident][1]=now+.155
    if now-last.get(key,(0,0))[1]>.11:
     send(key);last[key]=(ident[0],now)
if __name__=='__main__':main()
