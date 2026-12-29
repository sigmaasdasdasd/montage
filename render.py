import math, subprocess
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT=Path(__file__).resolve().parent
A=ROOT/"assets"; F=ROOT/"frames"; O=ROOT/"output"
F.mkdir(exist_ok=True); O.mkdir(exist_ok=True)
W,H,FPS=1280,720,30
DUR=12.486531; N=math.ceil(DUR*FPS)
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
def ft(n): return ImageFont.truetype(FONT,n)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def grid(path):
 im=Image.open(path).convert("RGB"); pw,ph=im.width/2,im.height/3; out=[]
 for r in range(3):
  for c in range(2): out.append(im.crop((int(c*pw+2),int(r*ph+2),int((c+1)*pw-2),int((r+1)*ph-2))))
 return out
def cover(im):
 s=max(W/im.width,H/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.Resampling.LANCZOS)
 x=(im.width-W)//2; y=(im.height-H)//2
 return im.crop((x,y,x+W,y+H))
def rgba(path):
 rgb=np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
 alpha=np.clip((rgb.max(2)-5)*18,0,255)
 im=Image.fromarray(np.dstack((rgb,alpha)).astype("uint8"),"RGBA")
 return im.crop(im.getbbox())
def rw(im,w): return im.resize((w,max(1,int(im.height*w/im.width))),Image.Resampling.LANCZOS)
def put(bg,im,x,y): bg.alpha_composite(im,(int(x-im.width/2),int(y-im.height/2)))
def label(text):
 f=ft(74); d0=ImageDraw.Draw(Image.new("RGBA",(1,1))); b=d0.textbbox((0,0),text,font=f)
 w,h=b[2]-b[0]+54,b[3]-b[1]+30; im=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(im)
 d.polygon([(0,14),(12,1),(w-4,4),(w,18),(w-5,h-3),(9,h),(0,h-8)],fill=(242,239,231,248))
 d.text((25,8),text,font=f,fill=(9,9,12,255)); d.line((20,h-4,w-20,h-10),fill=(230,24,48,255),width=5)
 return im
scenes=[
(0,1.93,"Случайно наступил на шприц (fuck)",[(.02,"СЛУЧАЙНО"),(.35,"НАСТУПИЛ"),(.82,"НА ШПРИЦ"),(1.46,"(FUCK)")]),
(1.93,4.02,"Это было недолго (это не долго)",[(1.97,"ЭТО БЫЛО"),(2.55,"НЕДОЛГО"),(3.15,"(ЭТО НЕ"),(3.52,"ДОЛГО)")]),
(4.02,6.05,"И мой звучок ебашит по колонкам",[(4.05,"И МОЙ"),(4.55,"ЗВУЧОК"),(5.03,"ЕБАШИТ"),(5.53,"ПО КОЛОНКАМ")]),
(6.05,8.42,"Скажи, насколько сильно ты меня любишь (насколько)",[(6.08,"СКАЖИ"),(6.48,"НАСКОЛЬКО"),(6.98,"СИЛЬНО"),(7.43,"ТЫ МЕНЯ"),(7.83,"ЛЮБИШЬ"),(8.15,"(НАСКОЛЬКО)")]),
(8.42,10.36,"Настолько, что хочешь ребёнка (ребёнка)",[(8.45,"НАСТОЛЬКО"),(8.98,"ЧТО ХОЧЕШЬ"),(9.58,"РЕБЁНКА"),(10.03,"(РЕБЁНКА)")]),
(10.36,DUR,"Блять, да я сам ещё ребёнок (а)",[(10.39,"БЛЯТЬ"),(10.83,"ДА Я САМ"),(11.25,"ЕЩЁ"),(11.55,"РЕБЁНОК"),(12.13,"(А)")])]
def main():
 boards=grid(A/"scene_board.png"); bgs=[cover(x) for x in boards]; baby=rw(grid(A/"baby_board.png")[4],320).convert("RGBA")
 sy=rw(rgba(A/"syringe.png").rotate(24,expand=True),620)
 shoe=rw(rgba(A/"sneaker.png").rotate(-8,expand=True),810)
 sw,sh=sy.size; shards=[rw(sy.crop((int(sw*a),0,int(sw*b),sh)),w) for a,b,w in [(0,.48,298),(.44,.76,198),(.72,1,190)]]
 floor=boards[0].filter(ImageFilter.GaussianBlur(25)).resize((W,H)); floor=ImageEnhance.Brightness(floor).enhance(.5)
 pcm=ROOT/"audio.pcm"
 subprocess.run(["ffmpeg","-y","-v","error","-i",str(A/"track.mp3"),"-f","s16le","-ac","1","-ar","22050",str(pcm)],check=True)
 samples=np.fromfile(pcm,dtype=np.int16).astype(np.float32)/32768; hop=22050//FPS
 env=np.array([np.sqrt(np.mean(samples[i:i+hop]**2)) for i in range(0,len(samples)-hop,hop)])
 lo,hi=np.percentile(env,[10,95]); env=np.clip((env-lo)/(hi-lo+1e-6),0,1)
 labels={w:label(w) for _,_,_,words in scenes for _,w in words}
 for frame in range(N):
  t=frame/FPS; level=float(env[min(frame,len(env)-1)])
  si=next((i for i,s in enumerate(scenes) if s[0]<=t<s[1]),5); start,end,line,hits=scenes[si]; p=(t-start)/(end-start)
  if si==0:
   a=np.asarray(floor); m=cv2.getRotationMatrix2D((W/2,H/2),math.sin(t*3)*.5,1+.03*p+.02*level); m[0,2]+=8*math.sin(t*5)
   a=cv2.warpAffine(a,m,(W,H),borderMode=cv2.BORDER_REFLECT); bg=Image.fromarray(a).convert("RGBA")
   bg=Image.alpha_composite(bg,Image.new("RGBA",(W,H),(0,0,0,65)))
  else:
   a=np.asarray(bgs[si]); z=1.04+.14*p+.02*math.sin(t*7)+.03*level; m=cv2.getRotationMatrix2D((W/2,H/2),math.sin(t*3),z); m[0,2]+=12*math.sin(t*5)
   a=cv2.warpAffine(a,m,(W,H),borderMode=cv2.BORDER_REFLECT); bg=Image.fromarray(np.clip(a*.82,0,255).astype("uint8")).convert("RGBA")
  d=ImageDraw.Draw(bg,"RGBA")
  if si==0:
   y=492+7*math.sin(t*11)
   if t<1.05: put(bg,sy,570,y)
   else:
    q=ease((t-1.05)/.55)
    for im,x,yy in [(shards[0],430-80*q,y+65*q),(shards[1],650+40*q,y+26*q),(shards[2],835+130*q,y-20*q)]: put(bg,im,x,yy)
    for k in range(9):
     a=2*math.pi*k/9; dist=100*q; x=650+math.cos(a)*dist; yy=470+math.sin(a)*dist
     d.polygon([(x,yy),(x+12,yy+5),(x+20,yy-7)],fill=(245,245,245,200))
   if t<1.33:
    q=max(0,min(1,(t-.43)/.66)); put(bg,shoe,830-65*q,-255+650*q)
   if 1<t<1.34:
    flash=int(110*(1-abs(t-1.08)/.26)); bg=Image.alpha_composite(bg,Image.new("RGBA",(W,H),(255,255,255,max(0,flash))))
    d=ImageDraw.Draw(bg,"RGBA")
    for k in range(12):
     a=2*math.pi*k/12; r=160*ease((t-1)/.2); d.line((625+math.cos(a)*35,485+math.sin(a)*35,625+math.cos(a)*r,485+math.sin(a)*r),fill=(238,20,45,230),width=8)
   d=ImageDraw.Draw(bg,"RGBA"); d.ellipse((500,425,680,525),outline=(235,25,48,220),width=5)
  elif si==1:
   r=150*(1+.04*math.sin(t*7)+.08*level); d.ellipse((930-r,330-r,930+r,330+r),outline=(239,30,50,245),width=8)
   for k in range(12):
    a=k*math.pi/6; d.line((930+math.cos(a)*(r-20),330+math.sin(a)*(r-20),930+math.cos(a)*(r-35),330+math.sin(a)*(r-35)),fill="white",width=3)
   a=t*3; d.line((930,330,930+math.cos(a)*90,330+math.sin(a)*90),fill="red",width=7)
   d.text((930,330),"00:00",font=ft(50),fill="white",anchor="mm")
  elif si==2:
   for k in range(5):
    r=int((80+k*65)*(1+level*.25+.05*math.sin(t*20))); d.ellipse((370-r,350-r,370+r,350+r),outline=(236,25,50,190-k*25),width=6)
   for k in range(18):
    x=620+k*31; h=25+int(140*abs(math.sin(t*11+k))*(.4+level)); d.rectangle((x,550-h,x+12,550),fill=(245,240,235,230))
  elif si==3:
   r=115*(1+.12*math.sin(t*15)+.08*level); drawheart=[(940,255+r*.38),(940-r*.54,255-r*.08),(940-r*.54,255-r*.3),(940-r*.39,255-r*.48),(940,255-r*.25),(940+r*.39,255-r*.48),(940+r*.54,255-r*.08),(940,255+r*.38)]
   d.line(drawheart,fill=(241,30,52,255),width=10,joint="curve")
   by=500+18*math.sin(t*10); d.rounded_rectangle((118,by,608,by+92),radius=22,fill=(242,239,231,235)); d.text((146,by+42),"ты меня любишь?",font=ft(32),fill=(10,10,12),anchor="lm")
  elif si==4:
   y=int(t*430%H); d.rectangle((70,y,1210,y+6),fill=(238,28,53,190)); put(bg,baby,1020+18*math.sin(t*7),535+12*math.cos(t*8))
   d.ellipse((905,165,1025,285),outline=(240,30,50,245),width=7)
  else:
   put(bg,rw(grid(A/"baby_board.png")[4],350).convert("RGBA"),1025,465+9*math.sin(t*12))
   cx,cy=1050,130+int(12*math.sin(t*15)); d.line([(cx-72,cy+30),(cx-56,cy-35),(cx-18,cy-2),(cx,cy-63),(cx+23,cy-2),(cx+60,cy-38),(cx+72,cy+30)],fill=(240,30,50,255),width=8)
  tags=["01 / ACCIDENT","02 / NOT LONG","03 / BASS","04 / LOVE?","05 / BABY?","06 / PLOT TWIST"]
  d=ImageDraw.Draw(bg,"RGBA"); d.text((32,28),tags[si],font=ft(18),fill=(248,246,236,215)); d.text((W-32,28),f"{t:05.2f}s",font=ft(18),fill="white",anchor="ra")
  wave=[(x,int(H-62+math.sin(x*.03+t*12)*(12+30*level))) for x in range(32,W-32,8)]; d.line(wave,fill=(240,30,50,230),width=3)
  d.rounded_rectangle((50,H-126,W-50,H-82),radius=4,fill=(6,6,9,210),outline=(255,255,255,55),width=1)
  size=24
  while d.textbbox((0,0),line,font=ft(size))[2]>W-130 and size>16: size-=1
  d.text((W/2,H-103),line,font=ft(size),fill=(247,243,235,245),anchor="mm")
  for hit,word in hits:
   dt=t-hit
   if -.015<=dt<=.55:
    pop=ease(dt/.12); fade=max(.08,min(1,(.55-dt)/.12)) if dt>.38 else 1; scale=(.68+.46*pop) if dt<.12 else 1+.02*math.sin(dt*24)
    lab=labels[word]; lab=lab.resize((max(1,int(lab.width*scale*fade)),max(1,int(lab.height*scale*fade))))
    lab=lab.rotate(math.sin(t*13)*2.5,expand=True); put(bg,lab,W/2+35*math.sin(t*9),300+12*math.sin(t*17))
  draw=ImageDraw.Draw(bg,"RGBA"); draw.rectangle((11,11,W-12,H-12),outline=(240,238,232,80),width=2)
  bg.convert("RGB").save(F/f"{frame:05d}.jpg",quality=88)
 out=O/"motion_clip_syringe_lyrics.mp4"
 subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i",str(F/"%05d.jpg"),"-i",str(AUDIO),"-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","ultrafast","-crf","21","-pix_fmt","yuv420p","-r",str(FPS),"-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",str(out)],check=True)
 print(out)
if __name__=="__main__": main()
