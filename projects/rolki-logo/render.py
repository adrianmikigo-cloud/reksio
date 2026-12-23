#!/usr/bin/env python3
"""Render REKSIO logo reels and posters from the existing club artwork."""
from pathlib import Path
import math
import random
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'site' / 'assets'
LOGO = ROOT / 'media/grafika/logo/eksporty/wektor/png/reksio_logo_primary_ciemne-tlo_3000px.png'
MARK = ROOT / 'media/grafika/logo/eksporty/wektor/png/reksio_logo_znak_ciemne-tlo_2000px.png'
FONT = ROOT / 'site/assets/fonts/Oswald-Bold.ttf'
BODY = ROOT / 'site/assets/fonts/Oswald-SemiBold.ttf'
W, H = 720, 1280
RED = (239, 43, 58)
WHITE = (245, 245, 243)
STYLES = ('neon', 'arena', 'glitch')


def font(size, bold=True):
    return ImageFont.truetype(str(FONT if bold else BODY), int(size))


def text(draw, xy, value, size, fill, anchor='lt', tracking=0, bold=True):
    f = font(size, bold)
    if not tracking:
        draw.text(xy, value, font=f, fill=fill, anchor=anchor, stroke_width=0)
        return
    widths = [draw.textlength(c, font=f) for c in value]
    total = sum(widths) + tracking * (len(value) - 1)
    x, y = xy
    if 'm' in anchor:
        x -= total / 2
    elif 'r' in anchor:
        x -= total
    for c, width in zip(value, widths):
        draw.text((x, y), c, font=f, fill=fill, anchor='lt')
        x += width + tracking


def line(draw, points, color, width=1):
    draw.line(points, fill=color, width=width)


def radial(style):
    y, x = np.mgrid[0:H, 0:W]
    xx = (x - W * .50) / (W * .66)
    yy = (y - H * .47) / (H * .48)
    r = np.sqrt(xx * xx + yy * yy)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:] = (7, 8, 11)
    if style == 'neon':
        glow = np.exp(-r * r * 3.0) * .78
        bottom = np.exp(-((x - W * .52) / (W * .60)) ** 2 - ((y - H * .92) / (H * .20)) ** 2) * .38
        base[:, :, 0] += (glow * 103 + bottom * 94)
        base[:, :, 1] += glow * 8 + bottom * 8
        base[:, :, 2] += glow * 15 + bottom * 14
        for i in range(0, W, 72):
            base[:, i:i+1] += (11, 10, 13)
        for j in range(0, H, 72):
            base[j:j+1, :] += (11, 10, 13)
    elif style == 'arena':
        top = np.exp(-((x - W * .50) / (W * .32)) ** 2 - ((y - H * .09) / (H * .30)) ** 2)
        glow = np.exp(-((x - W * .52) / (W * .42)) ** 2 - ((y - H * .63) / (H * .39)) ** 2)
        base[:, :, 0] += top * 123 + glow * 78
        base[:, :, 1] += top * 13 + glow * 9
        base[:, :, 2] += top * 18 + glow * 13
        for center in (.21, .79):
            beam = np.abs(x - (W * center + (y - H * .08) * (.32 if center == .21 else -.32)))
            strength = np.exp(-(beam / (18 + y * .11)) ** 2) * np.exp(-y / (H * .82)) * .30
            base[:, :, 0] += strength * 176
            base[:, :, 1] += strength * 75
            base[:, :, 2] += strength * 82
    else:
        glow = np.exp(-((x - W * .52) / (W * .62)) ** 2 - ((y - H * .55) / (H * .58)) ** 2)
        base[:, :, 0] += glow * 29
        base[:, :, 1] += glow * 5
        base[:, :, 2] += glow * 8
        for j in range(0, H, 4):
            base[j:j+1] *= .80
    rng = np.random.default_rng(56)
    noise = rng.normal(0, 2.1, (H, W, 1))
    base += noise
    vignette = np.clip(1 - ((x-W/2)/(W*.75))**2 - ((y-H/2)/(H*.80))**2, .32, 1)
    base *= vignette[:, :, None]
    return Image.fromarray(np.uint8(np.clip(base, 0, 255)), 'RGB').convert('RGBA')


def logo_image(width):
    img = Image.open(LOGO).convert('RGBA')
    img = img.crop(img.getchannel('A').getbbox())
    return img.resize((width, round(width * img.height / img.width)), Image.Resampling.LANCZOS)


def make_background(style):
    im = radial(style)
    layer = Image.new('RGBA', (W,H))
    d = ImageDraw.Draw(layer)
    if style == 'neon':
        for radius, color, width in [(262,(157,29,43,105),2),(283,(103,22,33,110),1),(306,(115,25,38,75),1)]:
            d.ellipse((360-radius,580-radius,360+radius,580+radius),outline=color,width=width)
        d.arc((360-283,580-283,360+283,580+283),198,278,fill=(245,58,72,220),width=3)
        d.arc((360-283,580-283,360+283,580+283),18,82,fill=(245,58,72,170),width=3)
        for a in range(0,360,15):
            rad=math.radians(a); r1=314; r2=320 if a%45==0 else 317
            line(d,[(360+math.cos(rad)*r1,580+math.sin(rad)*r1),(360+math.cos(rad)*r2,580+math.sin(rad)*r2)],(165,36,49,130),1)
        for x,y in [(54,54),(666,54),(54,1218),(666,1218)]:
            sx=1 if x<360 else -1; sy=1 if y<640 else -1
            line(d,[(x,y+sy*24),(x,y),(x+sx*24,y)],(211,48,62,205),2)
    elif style == 'arena':
        for i in range(9):
            y=845+i*i*8
            if y<H:
                line(d,[(0,y),(W,y)],(139,34,47,75 if i<6 else 115),1)
        for i in range(-5,6):
            line(d,[(360+i*15,818),(360+i*175,H)],(126,28,40,105),1)
        for y in (114,192,278):
            d.arc((-120,y-150,W+120,y+135),0,180,fill=(185,42,55,100),width=3)
        for x,y in [(52,54),(668,54),(52,1218),(668,1218)]:
            sx=1 if x<360 else -1; sy=1 if y<640 else -1
            line(d,[(x,y+sy*24),(x,y),(x+sx*24,y)],(211,48,62,205),2)
    else:
        for points in [[(0,112),(720,0),(720,73),(0,184)],[(0,1158),(720,1018),(720,1083),(0,1223)]]:
            d.polygon(points,fill=(179,28,44,150))
        for i in range(15):
            x=34+i*48
            line(d,[(x,0),(x-230,H)],(153,34,47,25),1)
        rng=random.Random(32)
        for _ in range(37):
            x=rng.randrange(30,690); y=rng.randrange(220,1050); length=rng.randrange(13,95)
            color=(224,48,63,rng.randrange(65,190)) if rng.random()>.43 else (205,205,207,rng.randrange(35,125))
            line(d,[(x,y),(min(x+length,710),y)],color,rng.choice([1,2,3]))
        for x,y in [(53,54),(667,54),(53,1218),(667,1218)]:
            sx=1 if x<360 else -1; sy=1 if y<640 else -1
            line(d,[(x,y+sy*24),(x,y),(x+sx*24,y)],(224,57,69,220),2)
    im.alpha_composite(layer)
    d=ImageDraw.Draw(im)
    text(d,(62,62),'R / '+str(STYLES.index(style)+1).zfill(2),22,(224,224,224,255),tracking=2)
    text(d,(658,66),'LOGO IN MOTION',15,(180,175,177,255),anchor='rt',tracking=2,bold=False)
    text(d,(62,1180),'REKSIO FIGHT TEAM',18,(190,184,186,255),tracking=2,bold=False)
    text(d,(658,1180),'9:16  /  1080P',18,(190,184,186,255),anchor='rt',tracking=1,bold=False)
    if style=='neon':
        text(d,(360,989),'TO JEST',29,(233,231,232,255),anchor='mt',tracking=6,bold=False)
        text(d,(360,1023),'REKSIO.',75,WHITE,anchor='mt',tracking=3)
    elif style=='arena':
        text(d,(360,983),'WEJŚCIE',29,(233,231,232,255),anchor='mt',tracking=6,bold=False)
        text(d,(360,1018),'NA RING.',75,WHITE,anchor='mt',tracking=2)
    else:
        text(d,(360,982),'NIE',29,(233,231,232,255),anchor='mt',tracking=6,bold=False)
        text(d,(360,1018),'PODDAJEMY SIĘ.',62,WHITE,anchor='mt',tracking=1)
    return im


def tint_mask(logo, color):
    out=Image.new('RGBA',logo.size,color)
    out.putalpha(logo.getchannel('A'))
    return out


def render_frame(background, style, t, logo_cache, glow_cache):
    im=background.copy()
    if style=='neon':
        scale=1+.022*math.sin(t*math.pi/3)
        alpha=1
        if t<.75: scale=.82+.18*(1-(1-t/.75)**3); alpha=min(1,t/.45)
        if t>10.8: alpha=max(.15,1-(t-10.8)/1.2)
    elif style=='arena':
        scale=.96+.045*math.sin(t*math.pi/4)
        alpha=1
        if t<.95: scale=.76+.24*(1-(1-t/.95)**3); alpha=min(1,t/.6)
        if t>10.9: alpha=max(.15,1-(t-10.9)/1.1)
    else:
        scale=1+.018*math.sin(t*math.pi/2)
        alpha=1
        if t<.55: scale=.78+.22*(1-(1-t/.55)**3); alpha=min(1,t/.30)
        if t>10.85: alpha=max(.15,1-(t-10.85)/1.15)
    key=round(scale*100)
    if key not in logo_cache:
        width=round(520*scale)
        logo=logo_image(width)
        logo_cache[key]=logo
        mask=tint_mask(logo,(240,35,52,255)).filter(ImageFilter.GaussianBlur(23))
        mask.putalpha(mask.getchannel('A').point(lambda v:int(v*.60)))
        glow_cache[key]=mask
    logo=logo_cache[key]
    x=round((W-logo.width)/2); y=round(595-logo.height/2)
    if style=='glitch' and 2.15<t<2.38:
        x+=round(math.sin(t*105)*13)
    if style=='arena':
        y+=round(math.sin(t*math.pi/3)*4)
    if alpha<1:
        logo=logo.copy(); logo.putalpha(logo.getchannel('A').point(lambda v:round(v*alpha)))
    glow=glow_cache[key]
    if alpha<1:
        glow=glow.copy(); glow.putalpha(glow.getchannel('A').point(lambda v:round(v*alpha)))
    im.alpha_composite(glow,(x,y))
    if style=='glitch' and (2.17<t<2.35 or 6.4<t<6.55):
        offset=12 if int(t*25)%2 else -12
        tint=tint_mask(logo,(242,42,58,255)); tint.putalpha(tint.getchannel('A').point(lambda v:round(v*.46)))
        im.alpha_composite(tint,(x+offset,y+3))
    im.alpha_composite(logo,(x,y))
    fx=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(fx)
    if style=='neon':
        a=t*39
        for shift in (0,180):
            d.arc((62,282,658,878),a+shift,a+shift+28,fill=(248,64,76,180),width=3)
        for i in range(12):
            a0=(i*67+t*7)%360; rad=math.radians(a0); radius=290+(i%4)*11
            px=360+math.cos(rad)*radius; py=580+math.sin(rad)*radius
            d.ellipse((px-1,py-1,px+1,py+1),fill=(255,105,111,170),outline=None)
    elif style=='arena':
        for i in range(13):
            px=(i*113+int(t*13))%W; py=(i*211+int(t*21))%H
            d.ellipse((px,py,px+2,py+2),fill=(239,81,90,100 if i%3 else 190))
    else:
        if 2.1<t<2.42 or 6.35<t<6.60:
            for i in range(8):
                yline=350+i*52+int(math.sin(t*27+i)*13); length=75+(i*37)%180
                xline=35 if i%2 else W-length-35
                d.rectangle((xline,yline,xline+length,yline+2),fill=(239,49,66,175 if i%2 else 105))
    im.alpha_composite(fx)
    return im.convert('RGB')


def save_poster(style, frame):
    frame.resize((1080,1920),Image.Resampling.LANCZOS).save(OUT/'images'/f'{style}.jpg',quality=91,optimize=True)


def render_video(style):
    background=make_background(style)
    logo_cache={}; glow_cache={}
    save_poster(style,render_frame(background,style,3.25,logo_cache,glow_cache))
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','pipe:0','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(OUT/'video'/f'{style}.mp4')]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for frame in range(300):
        p.stdin.write(render_frame(background,style,frame/25,logo_cache,glow_cache).tobytes())
    p.stdin.close()
    if p.wait()!=0:
        raise RuntimeError(f'ffmpeg failed for {style}')
    print(style,'done',flush=True)


def copy_logo():
    logo=Image.open(LOGO).convert('RGBA'); logo=logo.crop(logo.getchannel('A').getbbox()); logo.thumbnail((1000,1000),Image.Resampling.LANCZOS); logo.save(OUT/'images'/'logo.png',optimize=True)
    mark=Image.open(MARK).convert('RGBA'); mark=mark.crop(mark.getchannel('A').getbbox()); mark.thumbnail((220,240),Image.Resampling.LANCZOS); mark.save(OUT/'images'/'logo-mark.png',optimize=True)
    svg=ROOT/'media/grafika/logo/eksporty/wektor/svg/reksio_logo_primary_ciemne-tlo.svg'
    (OUT/'images'/'logo.svg').write_bytes(svg.read_bytes())


if __name__=='__main__':
    (OUT/'images').mkdir(parents=True,exist_ok=True)
    (OUT/'video').mkdir(parents=True,exist_ok=True)
    copy_logo()
    styles=sys.argv[1:] or STYLES
    for style in styles:
        if style not in STYLES:
            raise SystemExit('Unknown style: '+style)
        render_video(style)
