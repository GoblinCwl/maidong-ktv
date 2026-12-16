import base64,subprocess,os
from pathlib import Path
os.chdir(Path(__file__).parent)
out=Path('..')
photo=base64.b64encode(Path('master.png').read_bytes()).decode()
def scene(w,h,body,name=None):
 svg=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
 <defs><linearGradient id="top" x2="0" y2="1"><stop stop-color="#001217"/><stop offset=".41" stop-color="#001217" stop-opacity=".98"/><stop offset="1" stop-color="#001217" stop-opacity="0"/></linearGradient>
 <linearGradient id="left"><stop stop-color="#001217"/><stop offset=".45" stop-color="#001217" stop-opacity=".92"/><stop offset="1" stop-color="#001217" stop-opacity="0"/></linearGradient></defs>{body}</svg>'''
 if name:subprocess.run(['rsvg-convert','-o',str(out/(name+'.png'))],input=svg.encode(),check=True)
def art(x,y,w):
 return f'<image x="{x}" y="{y}" width="{w}" height="{w*2/3}" xlink:href="data:image/png;base64,{photo}"/>'
def rect(w,h,color):return f'<rect width="{w}" height="{h}" fill="{color}"/>'
def mark(x,y,size):
 return f'''<g transform="translate({x} {y}) scale({size/56})" fill="none" stroke-linecap="round">
 <path stroke="#5AF5C3" stroke-width="8" d="M19 4C56 1 57 55 19 52"/>
 <path stroke="#EBFFFA" stroke-width="6" d="M6 22V34M17 17V39M28 23V33"/>
 <circle fill="#FFAB7C" cx="44" cy="5" r="4.4"/></g>'''
def text(x,y,s,t,c='#F4FFFC',space=0,face='Noto Sans CJK SC',weight=900):
 return f'<text x="{x}" y="{y}" font-family="{face}" letter-spacing="{space}" font-size="{s}" font-weight="{weight}" fill="{c}">{t}</text>'
def word(x,y,scale):
 return f'<g transform="translate({x} {y}) scale({scale})">'+text(0,102,110,'麦动',space=-4)+text(230,103,106,'Deck','#75f5cf',-5,'DejaVu Sans',700)+'</g>'
def byline(x,y,scale):
 return f'<g transform="translate({x} {y}) scale({scale})">'+mark(0,0,46)+text(65,31,20,'K A R A O K E','#dbfcf6',2,'DejaVu Sans',700)+'</g>'
scene(512,512,'<rect width="512" height="512" rx="108" fill="#0b2530"/>'+mark(91,74,362),'icon')
scene(1250,300,mark(18,20,255)+word(279,32,1.85),'logo')
scene(600,900,rect(600,900,'#001217')+art(-466,134,1215)+rect(600,376,'url(#top)')+byline(45,50,.96)+word(39,104,1.015),'portrait')
scene(920,430,rect(920,430,'#001217')+art(55,-11,865)+rect(590,430,'url(#left)')+byline(51,142,.81)+word(46,193,.746),'landscape')
scene(3840,1240,rect(3840,1240,'#001217')+art(544,-299,3296)+rect(1500,1240,'url(#left)'),'hero')
def img(n,x,y,w,h):
 data=base64.b64encode((out/(n+'.png')).read_bytes()).decode()
 return f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{data}"/>'
scene(1080,846,rect(1080,846,'#122129')+img('portrait',20,20,310,465)+img('landscape',350,20,710,332)+img('icon',350,369,116,116)+img('logo',505,368,520,120)+img('hero',20,505,1040,336),'preview')
