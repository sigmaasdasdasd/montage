import os, math, random, subprocess, json
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT=Path(__file__).resolve().parent; FRAMES=ROOT/'frames'; FRAMES.mkdir(parents=True,exist_ok=True); ASSET=ROOT/'assets'; OUTDIR=ROOT/'output'; OUTDIR.mkdir(exist_ok=True)
W,H,FPS=1280,720,30; DURATION=12.486531; TOTAL=math.ceil(DURATION*FPS)
AUDIO=str(ASSET/'track.mp3')
BOARD=str(ASSET/'scene_board.png')
BABY=str(ASSET/'baby_board.png')
SYRINGE=str(ASSET/'syringe.png')
SHOE=str(ASSET/'sneaker.png')
FONT_BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
FONT_ITALIC='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-BoldOblique.ttf'

def font(sz,italic=False): return ImageFont.truetype(FONT_ITALIC if italic else FONT_BOLD,int(sz))
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def smooth(x): x=max(0,min(1,x)); return x*x*(3-2*x)

def panel_grid(path,cols=2,rows=3):
    im=Image.open(path).convert('RGB'); pw=im.width/cols; ph=im.height/rows; out=[]
    for r in range(rows):
        for c in range(cols):
            x0=int(c*pw+2); x1=int((c+1)*pw-2); y0=int(r*ph+2); y1=int((r+1)*ph-2)
            out.append(im.crop((x0,y0,x1,y1)))
    return out

def cover(im):
    sc=max(W/im.width,H/im.height); sz=(int(im.width*sc),int(im.height*sc))
    im=im.resize(sz,Image.Resampling.LANCZOS); x=(sz[0]-W)//2; y=(sz[1]-H)//2
    return im.crop((x,y,x+W,y+H))

def black_alpha(path, shoe=False):
    im=Image.open(path).convert('RGB'); a=np.asarray(im).astype(np.float32); lum=a.max(2)
    if shoe: alpha=np.clip((lum-5)*17,0,255)
    else: alpha=np.clip((lum-4)*17,0,255)
    rgba=np.dstack((a,alpha)).astype(np.uint8); out=Image.fromarray(rgba,'RGBA'); box=out.getbbox()
    return out.crop(box) if box else out

def resize_w(im,w): return im.resize((w,max(1,int(im.height*w/im.width))),Image.Resampling.LANCZOS)

def add(canvas,im,cx,cy): canvas.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))

def make_label(word,sz=76,white=True):
    f=font(sz); d0=ImageDraw.Draw(Image.new('RGBA',(4,4)))
    bb=d0.textbbox((0,0),word,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]
    px=int(sz*.24); py=int(sz*.12); out=Image.new('RGBA',(tw+2*px+12,th+2*py+12),(0,0,0,0)); d=ImageDraw.Draw(out)
    pts=[(0,py),(px*.25,1),(out.width-px*.2,4),(out.width,py*.5),(out.width-4,out.height-3),(px*.25,out.height),(0,out.height-py*.2)]
    d.polygon(pts,fill=(244,241,232,248) if white else (12,12,16,245))
    d.text((px+3,py-2),word,font=f,fill=(8,8,10,255) if white else (248,245,236,255))
    d.line((px,out.height-3,out.width-px*.45,out.height-8),fill=(228,25,48,255),width=max(4,sz//18))
    return out

def add_label(canvas,base,cx,cy,scale=1,angle=0):
    if scale<.05:return
    im=base.resize((max(1,int(base.width*scale)),max(1,int(base.height*scale))),Image.Resampling.LANCZOS)
    if angle: im=im.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    add(canvas,im,cx,cy)

def heart(d,cx,cy,size,t):
    s=size; pts=[(cx,cy+s*.38),(cx-s*.54,cy-s*.08),(cx-s*.54,cy-s*.30),(cx-s*.39,cy-s*.48),(cx-s*.18,cy-s*.48),(cx,cy-s*.25),(cx+s*.18,cy-s*.48),(cx+s*.39,cy-s*.48),(cx+s*.54,cy-s*.30),(cx+s*.54,cy-s*.08),(cx,cy+s*.38)]
    d.polygon(pts,fill=(225,24,46,54)); d.line(pts,fill=(239,28,50,245),width=max(4,int(size*.07)),joint='curve')

def clock(d,cx,cy,rad,t,aud):
    r=int(rad*(1+.04*math.sin(t*7)+aud*.08)); d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(238,28,49,245),width=8)
    d.ellipse((cx-r+13,cy-r+13,cx+r-13,cy+r-13),outline=(240,238,230,150),width=3)
    for k in range(12):
        a=k*math.pi/6; d.line((cx+math.cos(a)*(r-17),cy+math.sin(a)*(r-17),cx+math.cos(a)*(r-31),cy+math.sin(a)*(r-31)),fill=(240,238,232,200),width=3)
    a=t*3.4; d.line((cx,cy,cx+math.cos(a)*r*.58,cy+math.sin(a)*r*.58),fill=(250,248,241,255),width=6); d.line((cx,cy,cx+math.cos(-a*3)*r*.76,cy+math.sin(-a*3)*r*.76),fill=(235,25,49,255),width=3)

def pacifier(d,cx,cy,t,scale=1):
    r=40*scale; y=cy+8*math.sin(t*8); d.rounded_rectangle((cx-r*.25,y-r*1.35,cx+r*.25,y-r*.25),radius=15,fill=(242,239,230,235),outline=(230,26,48,255),width=5)
    d.ellipse((cx-r*.58,y-r*.45,cx+r*.58,y+r*.48),fill=(242,239,232,245),outline=(232,26,48,255),width=6)
    d.ellipse((cx-r*.13,y-r*.13,cx+r*.13,y+r*.13),fill=(20,20,24,255))

def impact_burst(d,cx,cy,rad,t,alpha):
    for k in range(12):
        a=2*math.pi*k/12+t*.9; r1=rad*.42; r2=rad*(1+.08*math.sin(t*18+k))
        p1=(cx+math.cos(a)*r1,cy+math.sin(a)*r1); p2=(cx+math.cos(a+.13)*r2,cy+math.sin(a+.13)*r2); p3=(cx+math.cos(a-.13)*r2,cy+math.sin(a-.13)*r2)
        d.polygon([p1,p2,p3],fill=(232,18,42,alpha))

def draw_global(d,t,aud,scene):
    tags=['01 / ACCIDENT','02 / NOT LONG','03 / BASS','04 / LOVE?','05 / BABY?','06 / PLOT TWIST']
    d.text((32,28),tags[scene],font=font(18),fill=(248,246,236,210),stroke_width=1,stroke_fill=(0,0,0,210))
    d.text((W-32,28),f'{t:05.2f}s',font=font(18),fill=(248,246,236,180),anchor='ra')
    # Audio-derived waveform and progress ticks.
    y0=H-62; pts=[]
    for x in range(32,W-32,8):
        v=.5*math.sin(x*.021+t*12)+.25*math.sin(x*.043-t*8)+.25*math.sin(x*.009+t*3)
        pts.append((x,int(y0+v*(12+30*aud))))
    d.line(pts,fill=(240,30,50,225),width=3); d.line((30,H-35,W-30,H-35),fill=(255,255,255,85),width=2)

# Assets and cover plates prepared once.
panels=panel_grid(BOARD)
panel_covers=[cover(p) for p in panels]
baby_panel=panel_grid(BABY)[4]
baby_small=resize_w(baby_panel,315).convert('RGBA'); baby_large=resize_w(baby_panel,350).convert('RGBA')
syringe=black_alpha(SYRINGE).rotate(24,resample=Image.Resampling.BICUBIC,expand=True)
syringe_main=resize_w(syringe,620)
shoe=black_alpha(SHOE,shoe=True)
shoe_main=resize_w(shoe,810).rotate(-8,resample=Image.Resampling.BICUBIC,expand=True)
sw,sh=syringe_main.size
pieces=[]
for x0,x1,w in [(0,.48,298),(.44,.76,198),(.72,1,190)]:
    piece=syringe_main.crop((int(sw*x0),0,int(sw*x1),sh))
    pieces.append(resize_w(piece,w))
# Backdrop for opener blurred from wet asphalt photographic panel.
base_floor=panels[0].filter(ImageFilter.GaussianBlur(25)).resize((W,H),Image.Resampling.LANCZOS)
base_floor=ImageEnhance.Brightness(base_floor).enhance(.50); base_floor=ImageEnhance.Contrast(base_floor).enhance(1.25)
# Static fine grain texture, with animated scan line drift.
rng=np.random.default_rng(2026)
noise=np.clip(rng.normal(125,27,(H,W)),0,255).astype(np.uint8)
noise_rgb=np.dstack([noise,noise,noise]); grain_overlay=Image.fromarray(noise_rgb,'RGB').convert('RGBA'); grain_overlay.putalpha(14)
# Cache all kinetic word labels.
SCENES=[
 dict(start=0,end=1.93,line='Случайно наступил на шприц (fuck)',words=[(.02,'СЛУЧАЙНО'),(.35,'НАСТУПИЛ'),(.82,'НА ШПРИЦ'),(1.46,'(FUCK)')]),
 dict(start=1.93,end=4.02,line='Это было недолго (это не долго)',words=[(1.97,'ЭТО БЫЛО'),(2.55,'НЕДОЛГО'),(3.15,'(ЭТО НЕ'),(3.52,'ДОЛГО)')]),
 dict(start=4.02,end=6.05,line='И мой звучок ебашит по колонкам',words=[(4.05,'И МОЙ'),(4.55,'ЗВУЧОК'),(5.03,'ЕБАШИТ'),(5.53,'ПО КОЛОНКАМ')]),
 dict(start=6.05,end=8.42,line='Скажи, насколько сильно ты меня любишь (насколько)',words=[(6.08,'СКАЖИ'),(6.48,'НАСКОЛЬКО'),(6.98,'СИЛЬНО'),(7.43,'ТЫ МЕНЯ'),(7.83,'ЛЮБИШЬ'),(8.15,'(НАСКОЛЬКО)')]),
 dict(start=8.42,end=10.36,line='Настолько, что хочешь ребёнка (ребёнка)',words=[(8.45,'НАСТОЛЬКО'),(8.98,'ЧТО ХОЧЕШЬ'),(9.58,'РЕБЁНКА'),(10.03,'(РЕБЁНКА)')]),
 dict(start=10.36,end=DURATION,line='Блять, да я сам ещё ребёнок (а)',words=[(10.39,'БЛЯТЬ'),(10.83,'ДА Я САМ'),(11.25,'ЕЩЁ'),(11.55,'РЕБЁНОК'),(12.13,'(А)')]),
]
labels={word:make_label(word,76,white=(i%2==0)) for s in SCENES for i,(_,word) in enumerate(s['words'])}

# Audio envelope sampled to frame rate; beat response moves the visual system.
subprocess.run(['ffmpeg','-y','-v','error','-i',AUDIO,'-f','s16le','-ac','1','-ar','22050',str(ROOT/'audio_fast.pcm')],check=True)
y=np.fromfile(ROOT/'audio_fast.pcm',dtype=np.int16).astype(np.float32)/32768
hop=int(22050/FPS); env=np.array([np.sqrt(np.mean(y[i:i+hop]**2)) for i in range(0,len(y)-hop,hop)])
if len(env)<TOTAL: env=np.pad(env,(0,TOTAL-len(env)))
lo,hi=np.percentile(env,[10,95]); env=np.clip((env-lo)/(hi-lo+1e-6),0,1); env=np.convolve(env,np.ones(3)/3,mode='same')[:TOTAL]

def get_bg(scene,t,p,aud,fi):
    shake=0
    if scene==0 and 1.02<t<1.38: shake=17*math.sin((t-1.02)*88)
    elif aud>.72: shake=3.5*math.sin(t*59)
    if scene==0:
        arr=np.asarray(base_floor)
        M=cv2.getRotationMatrix2D((W/2,H/2),.55*math.sin(t*3),1+.035*p+.018*aud)
        M[0,2]+=9*math.sin(t*5)+shake; M[1,2]+=3*math.sin(t*7)
        arr=cv2.warpAffine(arr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        out=Image.fromarray(arr,'RGB').convert('RGBA')
        out=Image.alpha_composite(out,Image.new('RGBA',(W,H),(0,0,0,62)))
    else:
        bg=np.asarray(panel_covers[scene])
        zoom=1.04+.14*smooth(p)+.02*math.sin(t*7.7)+.035*aud
        angle=1.4*math.sin(t*2.9)+(aud-.5)*.8
        M=cv2.getRotationMatrix2D((W/2,H/2),angle,zoom); M[0,2]+=16*math.sin(t*5.1)+shake; M[1,2]+=10*math.cos(t*4.2)-shake*.35
        arr=cv2.warpAffine(bg,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        arr=arr.astype(np.float32); arr[:,:,0]*=1.05; arr[:,:,1]*=.98; arr[:,:,2]*=.94; arr*=.82
        out=Image.fromarray(np.clip(arr,0,255).astype(np.uint8),'RGB').convert('RGBA')
        out=Image.alpha_composite(out,Image.new('RGBA',(W,H),(0,0,0,48)))
    return out

# Main frame loop.
for fi in range(TOTAL):
    t=fi/FPS; aud=float(env[min(fi,len(env)-1)])
    si=next((i for i,s in enumerate(SCENES) if s['start']<=t<s['end']),5); s=SCENESsi]
    p=(t-s['start'])/(s['end']-s['start'])
    canvas=get_bg(si,t,p,aud,fi)
    d=ImageDraw.Draw(canvas,'RGBA')
    # Fast torn transition wipe at scene entrances.
    if p<.12:
        a=int((1-p/.12)*120); x=int((1-p/.12)*W*.16)
        d.polygon([(0,0),(x,0),(x-25,H),(0,H)],fill=(220,23,45,a))
        d.line((x,0,x-25,H),fill=(246,242,235,a),width=8)
    if si==0:
        sy_y=492+7*math.sin(t*11)
        if t<1.05:
            add(canvas_syringe_main,570,sy_y)
        else:
            q=ease((t-1.05)/.55)
            add(canvas,pieces[0],430-80*q,sy_y+65*q)
            add(canvas,pieces[1],650+40*q,sy_y+26*q)
            add(canvas,pieces[2],835+130*q,sy_y-20*q)
            for k in range(11):
                ang=2*mith.pi*k/11+.22; travel=q*(58+(k%4)*19)
                x=650+math.cos(ang)*travel; yy=470+math.sin(ang)*travel
                d.polygon([(x,yy),(x+9*math.cos(ang+1),yy+9*math.sin(ang+1)),(x+22*math.cos(ang),yy+22*mmath.sin(ang)],fill=(236,240,242,190))
        if t<1.33:
            f=smooth((t-.43)/.66); sy=-255+650*f; sx=830-65*f
            if t>1.08: sy-=22*ease((t-1.08)/.22)
            add(canvas,shoe_main,sx,sy)
        # Impact moment: white flash and red shards / broken burst.
        if 1.00<t<1.34:
            flash=int(130*(1-abs(t-1.08)/.26)); canvas=Image.alpha_composite(canvas,Image.new('RGBA',(W,H),(255,255,255,max(0,flash))))
            d=ImageDraw.Draw(canvas,'RGBA'); impact_burst(d,625,485,170*ease((t-1)/.2),t,max(0,235-int((t-1)*350)))
        d=ImageDraw.Draw(canvas,'RGBA'); r=92+8*math.sin(t*13)
        d.ellipse((590-r,475-r*.52,590+r,475+r*.52),outline=(231,25,48,210),width=5)
        d.line((1010,260,890,340,780,385),fill=(231,25,48,245),width=8); d.polygon([(780,385),(805,373),(797,402)],fill=(231,25,48,245))
        if t>1.09: d.text((W-70,90),'CRACK!',font=font(38,True),fill=(236,28,48,255),anchor='ra',stroke_width=2,stroke_fill=(0,0,0,220))
    elif si==1:
        d=ImageDraw.Draw(canvas,'RGBA'); clock(d,930,330,150,t,aud)
        for k in range(3):
            r=205+k*27+int(7*math.sin(t*10+k)); d.arc((930-r,330-r,930+r,330+r),205+t*150+k*24,305+t*150+k*24,fill=(230,27,46,180-k*40),width=5)
        for k in range(8):
            x=(t*270+k*173)%W; yy=(k*83+80+35*math.sin(t*7+k))%H
            d.polygon([(x,yy),(x+18,yy-12),(x+32,yy+4),(x+7,yy+16)],fill=(232,235,239,75))
        d.text((930,330),'00:00',font=font(54),fill=(255,255,255,235),anchor='mm',stroke_width=3,stroke_fill=(0,0,0,210))
        d.line((100,585,1160,585),fill=(235,35,52,220),width=3)
        for x in range(100,1160,45): d.line((x,575,x,594),fill=(240,240,235,140),width=2)
    elif si==2:
        d=ImageDraw.Draw(canvas,'RGBA'); cx,cy=370,350; pulse=1+aud*.22+.04*math.sin(t*22)
        for k in range(5):
            r=int((82+k*65)*pulse); d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(235,28,49,max(40,190-k*29)),width=max(2,7-k))
        for k in range(19):
            x=620+k*30; h=18+int((.35+.65*abs(math.sin(t*11+k*.61)))*(55+110*aud))
            d.rounded_rectangle((x,H-164-h,x+11,H-164+h*.15),radius=4,fill=(241,239,233,200 if k%3 else 255))
    elif si==3:
        d=ImageDraw.Draw(canvas,'RGBA'); pulse=1+.1*math.sin(t*16)+.07*aud
        heart(d,940,255,115*pulse,t)
        for k in range(3):
            r=155+k*30; d.arc((940-r,255-r,940+r,255+r),t*150+k*95,t*150+120+k*95,fill=(245,36,57,195-k*40),width=5)
        bx=118; by=500+18*math.sin(t*10)
        d.rounded_rectangle((bx,by,bx+490,by+92),radius=22,fill=(241,239,230,232),outline=(12,13,16,255),width=4)
        d.text((bx+28,by+42),'ты меня любишь?',font=font(33),fill=(10,10,12,255),anchor='lm')
        d.ellipse((bx+440,by+29,bx+457,by+46),fill=(228,30,50,255))
    elif si==4:
        d=ImageDraw.Draw(canvas,'RGBA'); scan_y=int((t*430)%H)
        d.rectangle((70,scan_y,1210,scan_y+5),fill=(238,29,53,170)); d.rectangle((70,scan_y+5,1210,scan_y+18),fill=(238,29,53,35))
        for x in range(145,1140,70): d.line((x,150,x,172),fill=(245,243,236,100),width=2)
        heart(d,965,225,50+9*math.sin(t*14),t)
        add(canvas,baby_small,1020+18*math.sin(t*7),535+12*math.cos(t*8))
        pacifier(d,220,500,t,.9)
    elif si==5:
        bp=baby_large; add(canvas,bp,1025,465+9*math.sin(t*12))
        d=ImageDraw.Draw(canvas,'RGBA'); cx,cy=1050,130+int(12*math.sin(t*15))
        crown=[(cx-72,cy+30),(cx-56,cy-35),(cx-18,cy-2),(cx,cy-63),(cx+23,cy-2),(cx+60,cy-38),(cx+72,cy+30),(cx-72,cy+30)]
        d.line(crown,fill=(241,32,51,255),width=8,joint='curve'); d.line((cx-60,cy+43,cx+62,cy+43),fill=(241,32,51,255),width=8)
        for k in range(7):
            x=(k*191+int(t*260))%W; yy=110+(k*53)%450
            d.line((x-8,yy-8,x+8,yy+8),fill=(241,32,51,180),width=5); d.line((x-8,yy+8,x+8,yy-8),fill=(241,32,51,180),width=5)
    # Header, waveform, kinetic word labels and lyric footer.
    d=ImageDraw.Draw(canvas,'RGBA'); draw_global(d,t,aud,si)
    # Bottom exact lyric text as a moving strip
    box=(50,H-126,W-50,H-82); d.rounded_rectangle(box,radius=4,fill=(6,6,9,205),outline=(255,255,255,55),width=1)
    # Shrink long line to a readable width while keeping the original lyric wording.
    line=s['line']; fs=24
    while d.textbbox((0,0),line,font=font(fs))[2]>W-130 and fs>16: fs-=1
    d.text((W/2,H-103),line,font=font(fs),fill=(247,243,235,242),anchor='mm')
    for st,word in s['words']:
        dt=t-st
        if -.015<=dt<=.55:
            pop=ease(dt/.12) if dt<.12 else 1
            fade=max(.08,min(1.(.55-dt)/.12)) if dt>.38 else 1
            scale=(.68+.46*pop) if dt<.12 else 1+.018*math.sin(dt*24)
            base=labels[word]; x=W/2+int(35*math.sin(t*9+len(word)*.7)); yy=300+12*math.sin(t*17+alen(word))
            add_label(canvas,base,x,yy,scale*fade,math.sin(t*13)*2.5)
    # Thin frame; entry uses blue chromatic top wipe.
    d=ImageDraw.Draw(canvas,'RGBA'); d.rectangle((11,11,W-12,H-12),outline=(240,238,232,80),width=2)
    if p<.08:
        tear=int((1-p/.08)*45); d.polygon([(0,0),(W,0),(W,tear),(0,tear+int(8*math.sin(t*130))],fill=(15,100,170,70))
    canvas=Image.alpha_composite(canvas,grain_overlay)
    d=ImageDraw.Draw(canvas,'RGBA')
    # restrained paper grain, no heavy scanline overlay
    canvas.convert('RGB').save(FRAMES/f'{fi:05d}.jpg',quality=88,optimize=False)
    if fi%75==0: print('rendered',fi,'/',TOTAL,flush=True)

out=str(OUTDIR/'motion_clip_syringe_lyrics.mp4')
cmd=['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',str(FRAMES/'%05d.jpg'),'-i',AUDIO,'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','ultrafast','-crf','21','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-b:a','192k','-af','aresample=async=1:first_pts=0','-shortest','-movflags','+faststart',out]
subprocess.run(cmd,check=True)
print('OUTPUT',out,'size',os.path.getsize(out),'frames',TOTAL,'duration',DURATION)
