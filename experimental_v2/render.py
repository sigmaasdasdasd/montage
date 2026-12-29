#!/usr/bin/env python3
"""Procedural kinetic-collage video renderer. See TIMING.md for the supplied track map."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, math, os, random, subprocess, argparse, soundfile as sf

W,H,FPS,DURATION=1280,720,30,12.486531
FRAMES=round(DURATION*FPS)
ROOT=os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR=os.path.join(ROOT,"frames")
FONT="/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBlack.ttf"
FONT2="/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf"
BLUE=(18,48,245); RED=(242,25,48); PAPER=(244,241,226); BLACK=(8,9,14); WHITE=(250,249,245)
def ft(n,regular=False): return ImageFont.truetype(FONT2 if regular else FONT,n)
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def textfit(txt,maxw,size):
    f=ft(size)
    while ImageDraw.Draw(Image.new("RGB",(2,2))).textbbox((0,0),txt,font=f)[2]>maxw and size>18:
        size-=2; f=ft(size)
    return f
def title(layer,txt,xy,size,color=BLACK,angle=0,stroke=0,edge=WHITE):
    f=textfit(txt,W-40,size); box=ImageDraw.Draw(Image.new("RGBA",(2,2))).textbbox((0,0),txt,font=f,stroke_width=stroke)
    tmp=Image.new("RGBA",(box[2]-box[0]+28,box[3]-box[1]+24),(0,0,0,0)); d=ImageDraw.Draw(tmp)
    d.text((19,16),txt,font=f,fill=(0,0,0,180),stroke_width=stroke+3,stroke_fill=(0,0,0,110))
    d.text((14,10),txt,font=f,fill=color,stroke_width=stroke,stroke_fill=edge)
    if angle: tmp=tmp.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    layer.alpha_composite(tmp,(int(xy[0]-tmp.width/2),int(xy[1]-tmp.height/2)))
def arrow(d,pts,color=RED,width=9):
    d.line(pts,fill=color,width=width,joint="curve"); x1,y1=pts[-2]; x2,y2=pts[-1]; a=math.atan2(y2-y1,x2-x1)
    for da in (-.55,.55): d.line((x2,y2,x2-28*math.cos(a+da),y2-28*math.sin(a+da)),fill=color,width=width)
def ring(d,box,color=RED,width=8): d.arc(box,8,350,fill=color,width=width)
def background(scene,t):
    base=Image.new("RGBA",(W,H),BLACK if scene in (0,2,5) else BLUE if scene in (1,4) else PAPER)
    d=ImageDraw.Draw(base)
    if scene in (0,2,5):
        d.polygon([(760,0),(1280,0),(1280,720),(920,720),(720,380)],fill=BLUE)
        d.polygon([(0,520),(1280,470),(1280,720),(0,720)],fill=(14,15,28))
    elif scene in (1,4):
        d.polygon([(0,0),(870,0),(700,720),(0,720)],fill=PAPER)
        d.polygon([(900,0),(1280,0),(1280,720),(810,720)],fill=BLUE)
    else:
        d.polygon([(0,0),(430,0),(590,720),(0,720)],fill=BLUE)
        d.polygon([(730,0),(1280,0),(1280,720),(910,720)],fill=(230,226,210))
    for y in range(18,720,18):
        for x in range(18+(y//18%2)*9,1280,18):
            if ((x+y)//18)%4: d.ellipse((x-2,y-2,x+2,y+2),fill=(0,0,0,75))
    d.rectangle((22,20,280,54),fill=BLACK); d.text((34,26),"MADK1D / ВРЕДНО",font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",18),fill=WHITE)
    d.text((1030,24),"ЗАПИСЬ № 0006",font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",16),fill=WHITE if scene!=1 else BLACK)
    return base
def syringe(d,t):
    progress=ease((t-1.03)/.42); cx,cy=598,483; ang=math.radians(-13+3*progress)
    def tr(x,y): return (cx+x*math.cos(ang)-y*math.sin(ang),cy+x*math.sin(ang)+y*math.cos(ang))
    def p(points,fill,outline=BLACK,width=5): d.polygon(points,fill=fill); d.line(points+[points[0]],fill=outline,width=width)
    if progress<.38: p([tr(-260,-34),tr(105,-34),tr(118,-22),tr(118,22),tr(105,34),tr(-260,34)],(238,244,246))
    else:
        gap=42*progress
        p([tr(-260,-34),tr(-10-gap,-34),tr(-2-gap,-8),tr(-12-gap,0),tr(-2-gap,34),tr(-260,34)],(238,244,246))
        p([tr(16+gap,-34),tr(105,-34),tr(118,-22),tr(118,22),tr(105,34),tr(15+gap,34),tr(6+gap,4)],(238,244,246))
        for q in range(5):
            xx=-7+q*7; yy=(-1)**q*(8+q*5); d.line([tr(xx,-4),tr(xx+10,yy),tr(xx+18,yy+(-1)**q*9)],fill=RED,width=3)
    d.line([tr(-260,0),tr(-315,0)],fill=(210,216,220),width=10); d.line([tr(-315,-43),tr(-315,43)],fill=WHITE,width=12)
    for i in range(11): d.line([tr(-210+i*27,-25),tr(-210+i*27,-5 if i%2==0 else -10)],fill=BLACK,width=3)
    d.line([tr(118,0),tr(148,0)],fill=(190,200,210),width=9); d.line([tr(148,0),tr(286,-3)],fill=(222,231,236),width=4)
    foot=ease((t-.52)/.79)
    if foot>0:
        sx=790-82*foot; sy=65+360*foot
        d.polygon([(sx+105,sy-190),(sx+185,sy-185),(sx+165,sy+16),(sx+102,sy+27)],fill=(34,37,48),outline=BLACK)
        shoe=[(sx-10,sy+40),(sx+15,sy-10),(sx+55,sy-30),(sx+150,sy-15),(sx+205,sy+20),(sx+218,sy+62),(sx+180,sy+78),(sx+48,sy+82),(sx-14,sy+66)]
        d.polygon(shoe,fill=(24,27,34),outline=WHITE); d.line([(sx+20,sy+62),(sx+188,sy+54)],fill=RED,width=8)
        for k in range(4): d.line((sx+67+k*20,sy+8+k*3,sx+93+k*19,sy+28+k*2),fill=WHITE,width=5)
        d.line((sx+10,sy+81,sx+185,sy+83),fill=WHITE,width=9)
    if t>1.3:
        for i in range(8):
            phase=t-1.3; vx=math.cos(i*math.pi/4)*75; vy=math.sin(i*math.pi/4)*60
            x=600+vx*phase*2; y=484+vy*phase*2+35*phase*phase; r=5+i%3*3
            d.polygon([(x,y),(x+r,y-2*r),(x+2*r,y+r)],fill=(225,232,238),outline=RED if i%3==0 else BLACK)
    d.line((0,560,1280,560),fill=(125,127,137),width=5)
def clock(d,t):
    cx,cy,r=920,360,232
    for i in range(4):
        x=110+i*65; y=140+int(14*math.sin(t*4+i)); d.rectangle((x,y,x+105,y+130),fill=PAPER,outline=BLACK,width=4); d.text((x+15,y+8),str(12+i),font=ft(46),fill=RED)
    d.ellipse((cx-r-18,cy-r-18,cx+r+18,cy+r+18),fill=RED,outline=WHITE,width=8); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(241,239,222),outline=BLACK,width=8)
    for i in range(60):
        a=math.radians(i*6-90); d.line((cx+math.cos(a)*(r-13),cy+math.sin(a)*(r-13),cx+math.cos(a)*(r-(34 if i%5==0 else 23)),cy+math.sin(a)*(r-(34 if i%5==0 else 23))),fill=BLACK,width=4 if i%5==0 else 2)
    a=t*7.7; b=t*11.4; d.line((cx,cy,cx+140*math.cos(a),cy+140*math.sin(a)),fill=RED,width=12); d.line((cx,cy,cx+185*math.cos(b),cy+185*math.sin(b)),fill=BLACK,width=7)
    if t>3.1:
        for i in range(9):
            aa=i*math.pi/4.5; d.line((cx+math.cos(aa)*230,cy+math.sin(aa)*230,cx+math.cos(aa)*270,cy+math.sin(aa)*260),fill=WHITE,width=10)
def speakers(d,t):
    amp=.5+.5*math.sin(t*29)
    for cx in (430,850):
        sh=int(6*math.sin(t*26)); x=cx-175+sh; y=168
        d.rounded_rectangle((x,y,x+350,y+422),radius=18,fill=(18,20,29),outline=WHITE,width=8)
        for rr,yy in ((145,370),(66,255)):
            pulse=amp*13; cy=yy
            d.ellipse((cx-rr-pulse,cy-rr-pulse,cx+rr+pulse,cy+rr+pulse),fill=(12,13,19),outline=(175,181,190),width=10)
            d.ellipse((cx-rr*.72,cy-rr*.72,cx+rr*.72,cy+rr*.72),fill=(45,49,60),outline=WHITE,width=5)
            d.ellipse((cx-rr*.35,cy-rr*.35,cx+rr*.35,cy+rr*.35),fill=BLUE,outline=RED,width=9)
    for i in range(5):
        rr=270+i*33+12*math.sin(t*18+i); d.arc((640-rr,370-rr,640+rr,370+rr),200,340,fill=RED if i%2==0 else BLUE,width=7)
def heart(d,t):
    cx,cy=640,350; scale=1+.1*math.sin(t*8); pts=[]
    for i in range(100):
        a=2*math.pi*i/100; x=16*math.sin(a)**3; y=13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a); pts.append((cx+x*13*scale,cy-y*13*scale))
    d.polygon(pts,fill=RED,outline=WHITE); d.line(pts+[pts[0]],fill=BLACK,width=7)
    d.line((630,245,592,170,554,143),fill=WHITE,width=22); d.line((671,245,708,158,755,144),fill=WHITE,width=20)
    d.rounded_rectangle((95,530,1185,620),radius=10,fill=BLACK,outline=WHITE,width=5); d.rectangle((120,550,1160,600),fill=(50,50,59))
    pct=ease((t-.38)/.8); d.rectangle((120,550,120+int(1040*pct),600),fill=RED)
    for i in range(11): d.line((120+i*104,542,120+i*104,610),fill=WHITE,width=3)
    for i in range(9): d.text((80+i*140,95+24*math.sin(t*3+i)),"♥",font=ft(44),fill=RED)
    arrow(d,[(970,130),(880,180),(790,234)])
def baby(d,t):
    d.rectangle((55,105,635,640),fill=PAPER,outline=BLACK,width=6); d.rectangle((55,105,635,177),fill=BLACK); d.text((82,123),"ФОРМА № 001 / ЗАЯВКА",font=ft(30),fill=WHITE)
    d.text((88,205),"ПЛАНИРОВАНИЕ",font=ft(36),fill=BLACK); d.line((88,252,595,252),fill=BLACK,width=4)
    for i,txt in enumerate(("□  КОГДА-НИБУДЬ","□  СРОЧНО","□  Я НЕ УВЕРЕН")): d.text((90,280+i*62),txt,font=ft(27),fill=BLACK)
    d.rectangle((85,490,580,600),outline=RED,width=8); d.text((105,508),"СТАТУС: СЕРЬЁЗНО?",font=ft(30),fill=RED)
    cx,cy=880,270; d.rounded_rectangle((cx-42,cy+50,cx+42,cy+275),radius=38,fill=(238,236,222),outline=BLACK,width=8)
    d.ellipse((cx-115,cy-100,cx+115,cy+135),fill=RED,outline=WHITE,width=8); d.ellipse((cx-80,cy-65,cx+80,cy+100),fill=(244,241,226),outline=BLACK,width=7)
    d.ellipse((cx-25,cy-12,cx+25,cy+38),fill=BLUE,outline=BLACK,width=5)
    d.line((760,540,830,500,870,560,940,510,1000,565,1090,520),fill=RED,width=8)
    d.ellipse((780,575,855,650),outline=BLACK,width=9); d.ellipse((1030,575,1105,650),outline=BLACK,width=9); d.arc((790,430,1090,615),180,350,fill=WHITE,width=22)
    arrow(d,[(1110,150),(1040,195),(990,235)])
def kid(d,t):
    d.rectangle((68,140,600,290),fill=WHITE,outline=BLACK,width=5); d.text((100,168),"ВЗРОСЛЫЙ",font=ft(74),fill=BLACK)
    d.line((70,210,600,305),fill=RED,width=18); d.line((80,294,595,165),fill=RED,width=12)
    d.rectangle((140,440,355,610),fill=(245,208,75),outline=BLACK,width=7); d.line((165,472,325,472),fill=RED,width=7); d.line((165,500,325,500),fill=BLUE,width=7)
    d.polygon([(390,615),(470,402),(510,415),(430,630)],fill=(238,238,235),outline=BLACK); d.polygon([(470,402),(510,415),(520,390)],fill=(237,185,54),outline=BLACK)
    cx,cy=865,360; d.ellipse((cx-86,cy-235,cx+86,cy-63),fill=(246,205,170),outline=BLACK,width=8)
    d.ellipse((cx-25,cy-165,cx-7,cy-147),fill=BLACK); d.ellipse((cx+18,cy-165,cx+36,cy-147),fill=BLACK); d.arc((cx-35,cy-130,cx+40,cy-82),10,170,fill=RED,width=7)
    d.polygon([(cx-118,cy-60),(cx+112,cy-60),(cx+180,cy+185),(cx-170,cy+185)],fill=BLUE,outline=WHITE)
    for i in range(7): d.text((700+i*90,90+int(18*math.sin(t*7+i))),"✦",font=ft(40),fill=RED if i%2==0 else WHITE)
def compose(t,amp):
    edges=[0,2.18,4.05,5.75,8.18,10.12,DURATION]; scene=min(5,max(0,next((i for i in range(6) if edges[i]<=t<edges[i+1]),5))); local=t-edges[scene]
    im=background(scene,t); art=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(art)
    if scene==0:
        syringe(d,local); title(art,"СЛУЧАЙНО" if local<.7 else "НАСТУПИЛ" if local<1.17 else "ШПРИЦ" if local<1.72 else "FUCK",(640,120),150 if local>=1.72 else 85,RED if local>=1.72 else WHITE,angle=-4,stroke=3,edge=BLACK if local<1.72 else WHITE)
        if local>1.62: ring(d,(375,330,875,620),RED,10); arrow(d,[(1015,165),(920,240),(800,400)],RED,12)
    elif scene==1:
        clock(d,local); title(art,"НЕДОЛГО",(645,565),116,WHITE,-4,3,BLACK)
        if local>.95:
            for i in range(4): title(art,"ЭТО НЕ ДОЛГО",(640+(i-1.5)*26,565+(i-1.5)*10),38,RED if i%2 else BLACK,-3,1,WHITE)
    elif scene==2:
        speakers(d,local); title(art,"ЕБАШИТ",(640,90+int(15*math.sin(local*18))),117,WHITE,-4,4,RED); title(art,"ПО КОЛОНКАМ",(640,650),48,WHITE,2,2,BLACK)
    elif scene==3:
        heart(d,local); title(art,"НАСКОЛЬКО?",(640,365),105,WHITE,-3,4,BLACK)
        title(art,"СКАЖИ" if local<.45 else "СИЛЬНО" if local<1.15 else "ТЫ МЕНЯ ЛЮБИШЬ",(640,105 if local<1.15 else 648),62 if local<1.15 else 43,RED if local<.45 else BLACK if local<1.15 else RED,stroke=2,edge=WHITE)
        if local>1.65: title(art,"НАСКОЛЬКО",(640,575),62,RED,4,3,WHITE)
    elif scene==4:
        baby(d,local); title(art,"РЕБЁНКА",(850,80),105,RED,-4,4,WHITE)
        if local<.55: title(art,"НАСТОЛЬКО",(640,685),46,BLACK,-2,1,WHITE)
        elif local<1.0: title(art,"ХОЧЕШЬ",(850,650),57,WHITE,2,2,BLACK)
        else:
            for i in range(3): title(art,"РЕБЁНКА",(850+(i-1)*16,78+(i-1)*10),60,RED if i==1 else BLACK,-4,2,WHITE)
    else:
        kid(d,local); title(art,"РЕБЁНОК",(875,640),103,WHITE,-3,4,RED)
        title(art,"БЛЯТЬ" if local<.38 else "ДА Я САМ ЕЩЁ" if local<1.65 else "А",(640 if local<1.65 else 1135,90),88 if local<.38 else 60 if local<1.65 else 130,RED if local<.38 or local>=1.65 else BLACK,4 if local<.38 else -2 if local<1.65 else 9,3,WHITE)
        if local>2.1: ring(d,(670,85,1105,655),RED,11)
    im.alpha_composite(art); impact=sum(math.exp(-((t-b)/.07)**2) for b in [0.02,1.42,2.18,3.98,4.05,5.75,8.18,10.12,12.25])
    if impact>.45: im.alpha_composite(Image.new("RGBA",(W,H),(255,255,255,int(min(90,impact*55)))))
    if scene in (2,5) or impact>.5:
        q=ImageDraw.Draw(im)
        for i in range(7):
            yy=int(t*260+i*91)%H; q.rectangle((0,yy,W,yy+2),fill=(255,255,255,55))
    return im.convert("RGB")
def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--audio",required=True); a=parser.parse_args()
    sig,sr=sf.read(a.audio); sig=sig.mean(axis=1) if sig.ndim>1 else sig; win=max(1,int(sr/FPS))
    rms=np.array([np.sqrt(np.mean(sig[i:i+win]**2)) for i in range(0,len(sig),win)])
    amp=np.interp(np.linspace(0,len(rms)-1,FRAMES),np.arange(len(rms)),rms); amp=np.clip((amp-np.percentile(amp,15))/(np.percentile(amp,95)-np.percentile(amp,15)+1e-8),0,1)
    os.makedirs(FRAMES_DIR,exist_ok=True); held=None
    for i in range(FRAMES):
        frame=compose(i/FPS,float(amp[i]))
        if i>=FRAMES-4 and held is not None: frame=held.copy()
        if i==FRAMES-5: held=frame.copy()
        frame.save(os.path.join(FRAMES_DIR,f"{i:05d}.jpg"),quality=92,optimize=True)
        if i%60==0: print(f"rendered {i}/{FRAMES}",flush=True)
    parts=[]
    for ix,start in enumerate(range(0,FRAMES,125)):
        n=min(125,FRAMES-start); out=os.path.join(ROOT,f"_segment_{ix}.mp4")
        subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-framerate",str(FPS),"-start_number",str(start),"-i",os.path.join(FRAMES_DIR,"%05d.jpg"),"-frames:v",str(n),"-vf","scale=1920:1080:flags=bicubic,format=yuv420p","-c:v","libx264","-preset","ultrafast","-crf","22","-threads","4","-g","30","-keyint_min","30","-sc_threshold","0","-an",out],check=True); parts.append(out)
    listing=os.path.join(ROOT,"_segments.txt")
    with open(listing,"w") as f:
        for p in parts: f.write("file '"+os.path.basename(p)+"'\n")
    silent=os.path.join(ROOT,"_silent.mp4")
    subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i",listing,"-c","copy",silent],check=True)
    final=os.path.join(ROOT,"kinetic_collage_final.mp4")
    subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",silent,"-i",a.audio,"-map","0:v:0","-map","1:a:0","-t",str(DURATION),"-c:v","copy","-c:a","aac","-b:a","256k","-movflags","+faststart",final],check=True)
    print(final)
if __name__=="__main__": main()
