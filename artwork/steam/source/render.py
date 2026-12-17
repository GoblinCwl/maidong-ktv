import base64,subprocess,os
from pathlib import Path
os.chdir(Path(__file__).parent)
out=Path('..')
ink = '#09151e'

def scene(w,h,body,name):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}">
    <defs><linearGradient id="tide" x1="0%" y1="100%" x2="90%" y2="0%">
    <stop stop-color="#125574"/><stop offset=".56" stop-color="#2de5ba"/><stop offset="1" stop-color="#c4ffe4"/>
    </linearGradient><linearGradient id="fade"><stop stop-color="white" stop-opacity="0"/><stop offset=".28" stop-color="white"/></linearGradient><mask id="soft"><rect x="-160" y="-300" width="1250" height="1300" fill="url(#fade)"/></mask></defs>{body}</svg>"""
    subprocess.run(['rsvg-convert','-o',str(out/(name+'.png'))],input=svg.encode(),check=True)

def wave(x,y,scale):
    lines = []
    for i in range(48):
        t = i/47
        d = (f'M-160 {295+300*t} C140 {620-200*t} 205 {-240+850*t} 470 {158+200*t} '
             f'S770 {470-350*t} 1060 {60+270*t}')
        lines.append(f'<path d="{d}"/>')
    return (f'<g transform="translate({x} {y}) scale({scale})">'
            '<circle cx="488" cy="80" r="54" fill="#ff976f"/>'
            '<g mask="url(#soft)" fill="none" stroke="url(#tide)" stroke-width="2.3">'+''.join(lines)+'</g></g>')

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

scene(512,512,rect(512,512,ink)+mark(88,69,374),'icon')
scene(1250,300,mark(22,26,248)+word(300,37,1.79),'logo')
scene(600,900,rect(600,900,ink)+mark(55,68,84)+word(48,185,.99)+wave(-202,396,1.16),'portrait')
scene(920,430,rect(920,430,ink)+wave(418,82,.73)+mark(47,121,72)+word(42,209,.73),'landscape')
scene(3840,1240,rect(3840,1240,ink)+wave(1250,46,3.14),'hero')

def img(n,x,y,w,h):
 data=base64.b64encode((out/(n+'.png')).read_bytes()).decode()
 return f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{data}"/>'
scene(1080,846,rect(1080,846,'#122129')+img('portrait',20,20,310,465)+img('landscape',350,20,710,332)+img('icon',350,369,116,116)+img('logo',505,368,520,120)+img('hero',20,505,1040,336),'preview')
