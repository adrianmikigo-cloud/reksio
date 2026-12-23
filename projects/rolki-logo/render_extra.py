#!/usr/bin/env python3
"""Generate 17 additional REKSIO logo reels; the original three are preserved."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import argparse
import math
import random
import subprocess

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from render import OUT, LOGO, W, H, WHITE, font, text, line, tint_mask

# id, title, family, first line, second line, accent hue
STYLES = [
    ('red-orbit', 'Red Orbit', 'neon', 'WŁASNA', 'ORBITA.', (247, 49, 66)),
    ('laser-scan', 'Laser Scan', 'neon', 'ŚWIATŁO', 'PRZECINA.', (255, 66, 78)),
    ('electric-shock', 'Electric Shock', 'glitch', 'CZYSTA', 'ENERGIA.', (255, 62, 73)),
    ('pixel-storm', 'Pixel Storm', 'glitch', 'PIXEL', 'PO PIXELU.', (240, 44, 65)),
    ('matrix-red', 'Matrix Red', 'glitch', 'KOD', 'CHARAKTERU.', (237, 44, 64)),
    ('smoke-signal', 'Smoke Signal', 'arena', 'Z DYMÓW', 'NA RING.', (236, 48, 62)),
    ('spotlight', 'Spotlight', 'arena', 'W', 'ŚWIETLE.', (255, 68, 79)),
    ('ring-lights', 'Ring Lights', 'arena', 'TO NASZ', 'RING.', (245, 54, 69)),
    ('crimson-wave', 'Crimson Wave', 'neon', 'FALA', 'ENERGII.', (247, 46, 63)),
    ('minimal-reveal', 'Minimal Reveal', 'minimal', 'MNIEJ', 'ZNACZY WIĘCEJ.', (240, 51, 66)),
    ('outline-draw', 'Outline Draw', 'minimal', 'LINIA', 'PO LINII.', (255, 70, 80)),
    ('bounce-in', 'Bounce In', 'minimal', 'WCHODZIMY', 'Z IMPETEM.', (247, 53, 69)),
    ('split-screen', 'Split Screen', 'glitch', 'JEDNO', 'LOGO.', (247, 53, 69)),
    ('red-shift', 'Red Shift', 'glitch', 'ZMIEŃ', 'PERSPEKTYWĘ.', (255, 58, 73)),
    ('orbit-3d', 'Orbit 3D', 'arena', 'NOWY', 'WYMIAR.', (241, 49, 66)),
    ('starfield', 'Starfield', 'arena', 'POZA', 'GRANICAMI.', (255, 67, 82)),
    ('impact-flash', 'Impact Flash', 'arena', 'MOCNY', 'POCZĄTEK.', (255, 58, 72)),
]
CONFIG = {row[0]: row for row in STYLES}
BASE_LOGO = Image.open(LOGO).convert('RGBA')
BASE_LOGO = BASE_LOGO.crop(BASE_LOGO.getchannel('A').getbbox())


@lru_cache(maxsize=80)
def logo_at(width):
    return BASE_LOGO.resize((width, round(width * BASE_LOGO.height / BASE_LOGO.width)), Image.Resampling.LANCZOS)


@lru_cache(maxsize=20)
def glow_at(width):
    logo = logo_at(width)
    glow = tint_mask(logo, (245, 35, 55, 255)).filter(ImageFilter.GaussianBlur(22))
    glow.putalpha(glow.getchannel('A').point(lambda value: int(value * .51)))
    return glow


def background(style):
    _, _, family, _, _, accent = CONFIG[style]
    y, x = np.mgrid[0:H, 0:W]
    xx = (x - W * .5) / (W * .64)
    yy = (y - H * .48) / (H * .50)
    radius = np.sqrt(xx * xx + yy * yy)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:] = (7, 8, 11)
    if family == 'minimal':
        glow = np.exp(-radius * radius * 5.5) * .38
        base[:, :, 0] += glow * 65
        base[:, :, 1] += glow * 8
        base[:, :, 2] += glow * 13
    elif family == 'arena':
        glow = np.exp(-radius * radius * 2.8) * .74
        top = np.exp(-((x-W*.50)/(W*.39))**2 - ((y-H*.05)/(H*.25))**2) * .6
        base[:, :, 0] += glow * 95 + top * 120
        base[:, :, 1] += glow * 9 + top * 13
        base[:, :, 2] += glow * 15 + top * 20
    elif family == 'glitch':
        glow = np.exp(-radius * radius * 3.3) * .62
        base[:, :, 0] += glow * 75
        base[:, :, 1] += glow * 6
        base[:, :, 2] += glow * 12
        for j in range(0, H, 5): base[j:j+1] *= .77
    else:
        glow = np.exp(-radius * radius * 2.8) * .80
        base[:, :, 0] += glow * 108
        base[:, :, 1] += glow * 8
        base[:, :, 2] += glow * 16
        for i in range(0, W, 72): base[:, i:i+1] += (10, 8, 11)
        for j in range(0, H, 72): base[j:j+1] += (10, 8, 11)
    rng = np.random.default_rng(130 + list(CONFIG).index(style))
    base += rng.normal(0, 1.6, (H, W, 1))
    vignette = np.clip(1 - ((x-W/2)/(W*.78))**2 - ((y-H/2)/(H*.82))**2, .30, 1)
    base *= vignette[:, :, None]
    im = Image.fromarray(np.uint8(np.clip(base, 0, 255)), 'RGB').convert('RGBA')
    layer = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(layer)
    if style == 'smoke-signal':
        for i in range(13):
            x0 = 70 + (i * 83) % 580; y0 = 280 + (i * 137) % 650
            d.ellipse((x0-110,y0-65,x0+110,y0+65), fill=(accent[0],accent[1],accent[2],18 + i % 4 * 4))
        layer = layer.filter(ImageFilter.GaussianBlur(38)); d = ImageDraw.Draw(layer)
    if style in ('ring-lights', 'spotlight', 'impact-flash'):
        for y0 in (120, 205, 290): d.arc((-140,y0-140,W+140,y0+125),0,180,fill=(accent[0],accent[1],accent[2],95),width=3)
        for i in range(-4,5): line(d,[(360+i*18,820),(360+i*170,H)],(128,28,42,95),1)
        for i in range(7):
            yy=850+i*i*8
            if yy<H: line(d,[(0,yy),(W,yy)],(145,33,47,95),1)
    if style == 'pixel-storm':
        r=random.Random(24)
        for _ in range(85):
            px=r.randrange(25,695); py=r.randrange(155,1110); size=r.choice([7,10,14,20])
            d.rectangle((px,py,px+size,py+size),fill=(accent[0],accent[1],accent[2],r.randrange(35,145)))
    if style == 'matrix-red':
        r=random.Random(33)
        for i in range(26):
            px=22+i*27
            for j in range(13):
                py=(i*61+j*87)%1130
                if 300<py<850 and 125<px<595: continue
                d.rectangle((px,py,px+3,py+9),fill=(accent[0],accent[1],accent[2],r.randrange(35,150)))
    if style == 'split-screen':
        d.rectangle((0,0,360,1280),fill=(75,10,19,45)); d.rectangle((360,0,720,1280),fill=(22,9,15,45))
        line(d,[(360,95),(360,1160)],(255,62,77,135),2)
    if style == 'red-shift':
        for i in range(12):
            yy=170+i*79; xx=40 if i%2 else 430
            d.rectangle((xx,yy,xx+210,yy+3),fill=(accent[0],accent[1],accent[2],75 if i%2 else 140))
    if style == 'starfield':
        r=random.Random(84)
        for _ in range(100):
            px=r.randrange(20,700); py=r.randrange(90,1180); size=r.choice([1,1,2,3])
            d.ellipse((px,py,px+size,py+size),fill=(245,190,195,r.randrange(60,190)))
    if style in ('minimal-reveal','outline-draw','bounce-in'):
        d.rectangle((49,157,671,1100),outline=(120,29,41,90),width=1)
        for x0,y0 in [(49,157),(671,157),(49,1100),(671,1100)]:
            sx=1 if x0<360 else -1; sy=1 if y0<640 else -1
            line(d,[(x0,y0+sy*20),(x0,y0),(x0+sx*20,y0)],(accent[0],accent[1],accent[2],190),2)
    for x0,y0 in [(54,54),(666,54),(54,1218),(666,1218)]:
        sx=1 if x0<360 else -1; sy=1 if y0<640 else -1
        line(d,[(x0,y0+sy*22),(x0,y0),(x0+sx*22,y0)],(accent[0],accent[1],accent[2],185),2)
    im.alpha_composite(layer); d=ImageDraw.Draw(im)
    number=list(CONFIG).index(style)+4
    text(d,(62,62),'R / '+str(number).zfill(2),22,(224,224,224,255),tracking=2)
    text(d,(658,66),'LOGO IN MOTION',15,(180,175,177,255),anchor='rt',tracking=2,bold=False)
    text(d,(62,1180),'REKSIO FIGHT TEAM',18,(190,184,186,255),tracking=2,bold=False)
    text(d,(658,1180),'9:16  /  1080P',18,(190,184,186,255),anchor='rt',tracking=1,bold=False)
    _, _, _, first, second, _ = CONFIG[style]
    text(d,(360,982),first,28,(233,231,232,255),anchor='mt',tracking=5,bold=False)
    size=65 if len(second)>13 else 74
    text(d,(360,1017),second,size,WHITE,anchor='mt',tracking=1 if len(second)>13 else 2)
    return im


def effect(style,t,accent):
    layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer); a=(*accent,190)
    if style=='red-orbit':
        for i in range(3):
            radius=250+i*29; start=t*(29+i*12)+i*70
            d.ellipse((360-radius,585-radius,360+radius,585+radius),outline=(accent[0],accent[1],accent[2],75+i*20),width=1)
            d.arc((360-radius,585-radius,360+radius,585+radius),start,start+65,fill=a,width=3)
            rad=math.radians(start); px=360+math.cos(rad)*radius; py=585+math.sin(rad)*radius
            d.ellipse((px-4,py-4,px+4,py+4),fill=(255,116,126,230))
    elif style=='laser-scan':
        yy=270+((t*190)%620)
        d.rectangle((36,yy-2,684,yy+2),fill=(255,101,111,210))
        d.rectangle((36,yy-13,684,yy-3),fill=(accent[0],accent[1],accent[2],35))
        for i in range(7): line(d,[(52+i*100,yy-28),(52+i*100,yy+28)],(255,87,99,85),1)
    elif style=='electric-shock':
        for side in (-1,1):
            points=[]
            for j in range(10):
                yy=240+j*68; xx=360+side*(245+math.sin(t*13+j*2.1)*23+(j%3)*12)
                points.append((xx,yy))
            d.line(points,fill=(accent[0],accent[1],accent[2],190),width=2,joint='curve')
            d.line([(px+side*5,py) for px,py in points],fill=(255,151,158,95),width=1)
    elif style=='pixel-storm':
        r=random.Random(81)
        for i in range(30):
            px=r.randrange(35,680); py=(r.randrange(130,1080)+int(t*43))%1130; size=r.choice([4,7,10])
            d.rectangle((px,py,px+size,py+size),fill=(accent[0],accent[1],accent[2],75+i%4*35))
    elif style=='matrix-red':
        for i in range(23):
            px=18+i*31
            for j in range(6):
                py=(i*67+j*151+int(t*95))%1150
                if 300<py<850 and 120<px<600: continue
                d.rectangle((px,py,px+3,py+13),fill=(accent[0],accent[1],accent[2],110+j*19))
    elif style=='smoke-signal':
        for i in range(7):
            px=80+i*93+math.sin(t*.8+i)*24; py=850+math.sin(t*.6+i)*55
            d.ellipse((px-75,py-30,px+75,py+30),fill=(accent[0],accent[1],accent[2],25))
        layer=layer.filter(ImageFilter.GaussianBlur(20))
    elif style=='spotlight':
        for i in range(2):
            xx=360+math.sin(t*.75+i*2.3)*230
            d.polygon([(350+i*20,0),(xx-95,810),(xx+95,810)],fill=(255,110,118,24 if i else 34))
        for i in range(8):
            px=(i*113+int(t*14))%W; py=(i*173+int(t*20))%H
            d.ellipse((px,py,px+2,py+2),fill=(255,150,159,130))
    elif style=='ring-lights':
        for i in range(4):
            yy=170+i*170; xx=45 if i%2 else 675
            d.ellipse((xx-6,yy-6,xx+6,yy+6),fill=(255,93,105,210))
            d.ellipse((xx-14,yy-14,xx+14,yy+14),outline=(accent[0],accent[1],accent[2],75),width=1)
        for i in range(3):
            yy=265+i*115
            d.arc((-180,yy-140,W+180,yy+130),0,180,fill=(accent[0],accent[1],accent[2],95),width=2)
    elif style=='crimson-wave':
        for j in range(5):
            pts=[]
            for xx in range(0,W+1,12):
                yy=650+j*25+math.sin(xx/95+t*1.6+j*.35)*(34+j*5)
                pts.append((xx,yy))
            d.line(pts,fill=(accent[0],accent[1],accent[2],135-j*18),width=2)
    elif style=='outline-draw':
        progress=(t*.38)%1
        for i in range(2):
            radius=280+i*18
            d.arc((360-radius,585-radius,360+radius,585+radius),-90,-90+360*progress,fill=(accent[0],accent[1],accent[2],190-i*65),width=2)
    elif style=='bounce-in':
        for i in range(3):
            yy=870+i*45; width=210-i*36
            d.ellipse((360-width,yy-10,360+width,yy+10),outline=(accent[0],accent[1],accent[2],75-i*15),width=1)
    elif style=='split-screen':
        gap=max(0,1-t/.8)*95
        d.rectangle((360-gap-2,135,360-gap+2,1110),fill=(accent[0],accent[1],accent[2],150))
        d.rectangle((360+gap-2,135,360+gap+2,1110),fill=(accent[0],accent[1],accent[2],150))
    elif style=='red-shift':
        if 2.0<t<2.25 or 6.1<t<6.35:
            for i in range(8):
                yy=340+i*57+int(math.sin(t*35+i)*8); xx=45 if i%2 else 420
                d.rectangle((xx,yy,xx+210,yy+3),fill=(accent[0],accent[1],accent[2],170))
    elif style=='orbit-3d':
        for i in range(3):
            radius=260+i*22; angle=t*35+i*45
            pts=[]
            for j in range(0,361,8):
                rad=math.radians(j+angle); xx=360+math.cos(rad)*radius; yy=585+math.sin(rad)*radius*.42+i*13
                pts.append((xx,yy))
            d.line(pts,fill=(accent[0],accent[1],accent[2],125-i*22),width=2)
    elif style=='starfield':
        for i in range(38):
            angle=i*2.399; progress=((t*.30+i*.071)%1); radius=30+progress*510
            px=360+math.cos(angle)*radius; py=585+math.sin(angle)*radius
            length=3+progress*15
            d.line([(px,py),(px+math.cos(angle)*length,py+math.sin(angle)*length)],fill=(255,150,160,int(45+progress*160)),width=2)
    elif style=='impact-flash':
        phase=(t*.75)%1
        for i in range(3):
            radius=90+((phase+i*.30)%1)*360
            d.ellipse((360-radius,585-radius,360+radius,585+radius),outline=(accent[0],accent[1],accent[2],int(180*(1-radius/450))),width=3 if i==0 else 1)
    return layer


def frame(background, style, t):
    _, _, family, _, _, accent=CONFIG[style]
    im=background.copy(); scale=1+.014*math.sin(t*math.pi/3); alpha=1; angle=0; dx=0; dy=0
    if t<.65: alpha=min(1,t/.42); scale=.83+.17*(1-(1-t/.65)**3)
    if t>10.8: alpha=max(.2,1-(t-10.8)/1.2)
    if style=='red-orbit': angle=math.sin(t*.8)*2
    if style=='electric-shock' and 2<t<2.24: dx=int(math.sin(t*72)*5); dy=int(math.cos(t*68)*3)
    if style=='smoke-signal': dy=int(math.sin(t*.65)*7); scale=.97+.025*math.sin(t*.65)
    if style=='crimson-wave': dy=int(math.sin(t*1.4)*7)
    if style=='bounce-in' and t<2.2:
        scale=1+math.sin(t*8)*.16*math.exp(-t*1.4)
    if style=='orbit-3d': angle=math.sin(t*.7)*7; scale=.98+.025*math.cos(t*.8)
    if style=='impact-flash' and t<.9: scale=1.25-.25*(1-(1-t/.9)**3)
    if style=='minimal-reveal': scale=.97+.014*math.sin(t*.8)
    width=max(320,min(620,round(520*scale/4)*4)); logo=logo_at(width)
    if angle: logo=logo.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    if style=='pixel-storm' and t<.8:
        factor=max(2,round(13*(1-t/.8)))
        small=logo.resize((max(1,logo.width//factor),max(1,logo.height//factor)),Image.Resampling.BILINEAR)
        logo=small.resize(logo.size,Image.Resampling.NEAREST)
    if style=='split-screen' and t<.85:
        split=round((1-t/.85)*160); left=logo.crop((0,0,logo.width//2,logo.height)); right=logo.crop((logo.width//2,0,logo.width,logo.height))
        x=(W-logo.width)//2; y=595-logo.height//2
        im.alpha_composite(left,(x-split,y)); im.alpha_composite(right,(x+logo.width//2+split,y))
    else:
        if style in ('laser-scan','matrix-red') and t<.7:
            reveal=int(logo.height*min(1,t/.7)); cropped=logo.crop((0,0,logo.width,reveal))
            full=Image.new('RGBA',logo.size); full.alpha_composite(cropped,(0,0)); logo=full
        if alpha<1:
            logo=logo.copy(); logo.putalpha(logo.getchannel('A').point(lambda value:round(value*alpha)))
        x=round((W-logo.width)/2)+dx; y=round(595-logo.height/2)+dy
        if family!='minimal':
            glow=glow_at(width)
            if angle: glow=glow.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
            if alpha<1: glow=glow.copy(); glow.putalpha(glow.getchannel('A').point(lambda value:round(value*alpha)))
            im.alpha_composite(glow,(round((W-glow.width)/2)+dx,round(595-glow.height/2)+dy))
        if style=='red-shift' and (2<t<2.25 or 6.1<t<6.35):
            offset=13 if int(t*25)%2 else -13
            tint=tint_mask(logo,(255,52,69,255)); tint.putalpha(tint.getchannel('A').point(lambda value:round(value*.5)))
            im.alpha_composite(tint,(x+offset,y+2))
        im.alpha_composite(logo,(x,y))
    im.alpha_composite(effect(style,t,accent))
    return im.convert('RGB')


def render(style, posters_only=False):
    bg=background(style)
    poster=frame(bg,style,3.25)
    poster.resize((1080,1920),Image.Resampling.LANCZOS).save(OUT/'images'/f'{style}.jpg',quality=88,optimize=True)
    if posters_only: print(style,'poster',flush=True); return
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','pipe:0','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(OUT/'video'/f'{style}.mp4')]
    process=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for index in range(300): process.stdin.write(frame(bg,style,index/25).tobytes())
    process.stdin.close()
    if process.wait()!=0: raise RuntimeError('ffmpeg failed: '+style)
    print(style,'done',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('styles',nargs='*'); parser.add_argument('--workers',type=int,default=2); parser.add_argument('--posters-only',action='store_true'); args=parser.parse_args()
    (OUT/'images').mkdir(parents=True,exist_ok=True); (OUT/'video').mkdir(parents=True,exist_ok=True)
    styles=args.styles or list(CONFIG)
    unknown=set(styles)-set(CONFIG)
    if unknown: parser.error('unknown styles: '+', '.join(sorted(unknown)))
    with ProcessPoolExecutor(max_workers=max(1,args.workers)) as pool:
        for result in pool.map(render,styles,[args.posters_only]*len(styles)): pass
