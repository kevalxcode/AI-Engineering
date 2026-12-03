from pathlib import Path
from lxml import etree as E
import math, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
import cairosvg
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
NS='http://www.w3.org/2000/svg'
FPS=24; DURATION=6; W,H=720,1280
INK='#30272a'; SKIN='#536d69'; SHADE='#354c50'; LIGHT='#78908a'; HAIR='#29282d'; GOLD='#cfa251'; IVORY='#f2dfb2'
def el(s):return E.fromstring(s.encode())
def p(d,f,s=INK,w=1.8):return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def l(d,s,w=1.5):return p(d,'none',s,w)
def c(x,y,r,f,s='none',w=0):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{w}"/>'
def group(s,**attrs):return el('<g xmlns="'+NS+'" '+ ' '.join(f'{k}="{v}"' for k,v in attrs.items())+'>'+s+'</g>')
def make_head():
 # Authored left-facing 3/4 drawing: separate facial planes, near/far eyes, hair and perspective crown.
 a=[];A=a.append
 A(p('M-25 -77 Q-7 -100 23 -86 Q46 -76 44 -48 Q42 -20 52 0 Q38 12 22 4 L8 -8 L-20 -8 Q-35 6 -45 -2 Q-35 -22 -37 -45Z',HAIR))
 A(p('M-18 -30 Q-13 -15 -24 3 Q-2 14 24 2 L19 -28Z',SKIN));A(p('M-17 -25 L17 -28 L21 1 Q5 10 -9 5Z',SHADE,'none',0))
 # leftward nose is a subtle extension rather than a pointed caricature
 A(p('M-30 -69 Q-23 -89 -2 -90 Q22 -89 34 -70 L36 -48 Q34 -28 20 -16 Q9 -7 -6 -10 Q-19 -13 -27 -24 L-30 -33 Q-39 -36 -39 -40 L-32 -48 Q-35 -58 -30 -69Z',SKIN))
 A(p('M13 -88 Q29 -82 34 -70 L36 -48 Q34 -28 20 -16 L8 -10 L-1 -15 Q15 -24 18 -39 L13 -55Z',SHADE,'none',0))
 A(p('M-28 -66 Q-20 -74 -10 -72 L-12 -58 L-29 -54Z',LIGHT,'none',0));A(p('M-27 -47 L-17 -52 L-11 -41 L-27 -38 L-34 -40Z','#718783','none',0))
 A(p('M34 -54 Q46 -59 45 -46 Q42 -34 33 -35Z',SKIN));A(l('M38 -49 Q43 -51 40 -42',SHADE));A(c(39,-35,5,GOLD,INK,1.3));A(c(39,-35,2.4,'#4a3031'))
 # Far eye, foreshortened. Both pupils look toward Nachiketa.
 A(p('M-31 -59 Q-26 -65 -18 -61 L-16 -57 Q-24 -60 -30 -56Z',HAIR,'none',0))
 A(p('M-30 -52 Q-24 -57 -18 -52 Q-23 -47 -30 -52Z',IVORY,HAIR,1.2));A(c(-26,-52,2.5,'#ad773b',HAIR,.65));A(c(-26.6,-52,1.25,HAIR));A(c(-27,-53,.6,'#fff4cf'))
 A(p('M-12 -60 Q1 -70 15 -62 L14 -57 Q1 -62 -12 -56Z',HAIR,'none',0))
 A(p('M-12 -51 Q1 -60 14 -53 Q3 -44 -12 -51Z',IVORY,HAIR,1.5));A(c(-2,-52,4,'#ad773b',HAIR,.8));A(c(-3,-52,2,HAIR));A(c(-3.5,-53.4,1,'#fff5da'))
 A(l('M-15 -55 Q-17 -46 -24 -40 Q-22 -36 -15 -36', '#293a3e',1.6))
 # Swept moustache, following mouth curvature; restrained smile.
 A(p('M-19 -32 Q-25 -37 -34 -33 Q-29 -28 -19 -29 Q-4 -25 10 -35 Q2 -33 -5 -35 Q-12 -37 -19 -32Z',HAIR,'none',0))
 A(l('M-19 -23 Q-10 -20 0 -24',HAIR,1.5));A(l('M-13 -17 Q-6 -15 0 -19',LIGHT,1.2))
 A(p('M-34 -71 Q-29 -92 -8 -98 Q17 -99 35 -78 L39 -58 L31 -42 L27 -59 Q19 -75 -2 -78 L-30 -66Z',HAIR))
 A(l('M32 -66 Q35 -45 35 -29 Q36 -13 43 -7','#574744',1.5))
 # Horns and crown overlap in perspective; near horn on right is dominant.
 A(p('M-28 -77 Q-47 -84 -47 -108 Q-57 -87 -43 -73 L-29 -69Z','#d9c398'));A(p('M-43 -78 Q-48 -91 -47 -108 Q-55 -87 -43 -73Z','#ac936b','none',0));A(l('M-46 -86 Q-49 -95 -47 -103','#f4e2b6'))
 A(p('M20 -76 Q40 -82 43 -112 Q56 -89 41 -70 L28 -65Z','#e7d0a3'));A(p('M39 -79 Q46 -92 43 -112 Q57 -88 41 -70 L28 -65Z','#ac936b','none',0));A(l('M34 -77 Q47 -92 43 -105','#f4e2b6',1.8))
 A(p('M-35 -71 L-29 -92 L-18 -98 L-13 -116 L0 -128 L15 -113 L19 -99 L31 -91 L34 -71 Q7 -81 -35 -71Z',GOLD));A(p('M0 -128 L15 -113 L19 -99 L31 -91 L34 -71 L15 -75 L11 -99Z','#987038','none',0))
 A(l('M-30 -81 Q1 -90 30 -81 M-17 -101 Q0 -107 19 -100','#f4d58b',2.8));A(p('M-12 -106 L-2 -95 L-12 -84 L-21 -95Z','#943e3b'));A(c(-12,-95,3,'#e4b971',INK,.7));A(l('M-26 -69 L-5 -69','#f4d58b',1.6));A(p('M-17 -73 Q-22 -66 -17 -60 Q-12 -66 -17 -73Z','#c56a41','none',0))
 return group(''.join(a),id='yama-head',transform='translate(0 4)')
def prepare():
 r=E.parse(str(ROOT/'nachiketa_yama_cinematic.svg')).getroot();ids={e.get('id'):e for e in r.iter() if e.get('id')}
 old=ids['yama-head'];old.getparent().replace(old,make_head())
 # Free the gesturing arm, hang pasha at the belt. Palm is drawn in wrist coordinates.
 elbow=ids['yama-left-elbow']; oldhand=elbow[-1];elbow.remove(oldhand)
 hand=p('M-9 -5 Q-11 2 -10 9 L-11 17 Q-10 23 -6 20 L-4 10 L-4 25 Q-2 29 1 25 L3 12 L5 25 Q8 28 10 23 L11 10 Q15 16 18 13 Q20 10 15 5 L10 -2 Q5 -8 -2 -7Z',SKIN)+l('M-6 5 Q0 10 7 6 M-4 12 L-2 19 M3 12 L5 20',SHADE,1.2)
 elbow.append(group(hand,id='yama-open-hand',transform='translate(0 64) rotate(-8)'))
 y=ids['yama']; ring=group(p('M-3 1 Q-5 -9 1 -15 Q9 -16 9 -7 L6 4Z',GOLD)+f'<ellipse cx="0" cy="31" rx="20" ry="29" fill="none" stroke="#654421" stroke-width="6"/><ellipse cx="0" cy="31" rx="20" ry="29" fill="none" stroke="{GOLD}" stroke-width="3.5"/>',id='belt-pasha',transform='translate(-54 180) rotate(10)');y.insert(len(y)-1,ring)
 # Move the gesturing upper arm in front of torso (but behind head) so raised shoulder joint remains continuous.
 arm=ids['yama-left-arm'];y.remove(arm);y.insert(len(y)-1,arm)
 # Child hand: open palm, curved grouped fingers and a distinct thumb.
 ch=ids['child-right-hand'];ch.getparent().replace(ch,group(p('M-6 -4 Q-9 1 -8 8 L-8 13 Q-7 20 -4 19 Q-2 18 -2 12 L0 22 Q2 25 4 22 L5 13 L7 20 Q9 22 10 19 L10 9 Q13 14 16 11 Q18 8 13 4 L8 -1 Q6 -7 0 -6Z','#d8a16c')+l('M-5 4 Q0 8 5 5 M-2 12 L0 18 M5 13 L6 17','#9d6948',1),id='child-right-hand',transform='translate(0 40)'))
 return r
DEPTH={'distant-environment':.22,'midground-pillars':.64,'stage-floor':1,'lamps-midground':.9,'source-bound-smoke':.9,'environment-illumination':.65,'yama-halo':1,'contact-shadows':1,'characters':1,'dust-motes':1.04,'theatre-curtains':1.2,'foreground-lamps':1.3}
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def pulse(t,a,b,c,d):return smooth((t-a)/(b-a))*(1-smooth((t-c)/(d-c)))
def frame(t):
 r=prepare();ids={e.get('id'):e for e in r.iter() if e.get('id')}
 ask=pulse(t,.25,1.05,1.65,2.35);reply=pulse(t,2.05,3.2,4.55,5.8);listen=pulse(t,2.65,3.45,4.6,5.75)
 ids['child-right-arm'].set('transform',f'translate(38 30) rotate({-12-18*ask})');ids['child-right-elbow'].set('transform',f'translate(0 50) rotate({-32-59*ask})');ids['child-head'].set('transform',f'translate(0 4) rotate({-3*ask+2.2*listen})')
 ids['child-right-hand'].set('transform',f'translate(0 40) rotate({-8+10*ask})')
 ids['yama-head'].set('transform',f'translate(0 4) rotate({-1.2+2.8*ask-3.4*reply})')
 ids['yama-left-arm'].set('transform',f'translate(-74 37) rotate({3+12*reply})');ids['yama-left-elbow'].set('transform',f'translate(0 77) rotate({7+71*reply})');ids['yama-open-hand'].set('transform',f'translate(0 64) rotate({-8+13*reply})')
 ids['belt-pasha'].set('transform',f'translate(-48 180) rotate({10+1.8*math.sin(t*2)})')
 # Same camera matrix on support plane, figures and contact shadows.
 push=.05*smooth(t/6)
 for name,z in DEPTH.items():
  e=ids[name];s=1+push*z;e.set('transform',f'translate(270 560) scale({s}) translate(-270 -560) '+e.get('transform',''))
 # Animate lamp flame geometry without shifting the lamp base.
 for name in ['lamps-midground','foreground-lamps']:
  for j,g in enumerate(ids[name]):
   if len(g)<5:continue
   flicker=1+.08*math.sin(t*9+j*2)+.035*math.sin(t*17+j)
   for e in [g[3],g[4]]:e.set('transform',f'translate(0 4) scale(1 {flicker}) translate(0 -4)')
 # Source-local smoke variation; particles drift in their own layer.
 for j,g in enumerate(ids['source-bound-smoke']):
  g.set('opacity',str(.75+.2*math.sin(t*1.25+j*1.7)));g.set('transform',g.get('transform','')+f' skewX({2.5*math.sin(t*1.3+j)})')
 for j,d in enumerate(ids['dust-motes']):
  d.set('transform',f'translate({2*math.sin(t*.9+j)} {-2.2*t+1.6*math.sin(j+t)})');d.set('opacity',str(float(d.get('opacity'))*(.75+.25*math.sin(t*1.4+j))))
 return E.tostring(r,encoding='utf-8')
def render(arg):
 i,tmp=arg;cairosvg.svg2png(bytestring=frame(i/FPS),write_to=str(Path(tmp)/f'{i:04}.png'),output_width=W,output_height=H)
if __name__=='__main__':
 import sys
 if '--preview' in sys.argv:
  for t in [0,1.25,3.6]:cairosvg.svg2png(bytestring=frame(t),write_to=str(ROOT/f'v3_preview_{t}.png'),output_width=W,output_height=H)
 else:
  with tempfile.TemporaryDirectory() as d:
   with ProcessPoolExecutor(max_workers=5) as ex:list(ex.map(render,[(i,d) for i in range(FPS*DURATION)]))
   subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',d+'/%04d.png','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'nachiketa_yama_motion_v3.mp4')],check=True)
   sheet=Image.new('RGB',(6*240,455),'#30241d');draw=ImageDraw.Draw(sheet)
   for j,i in enumerate([0,24,48,72,96,132]):
    im=Image.open(f'{d}/{i:04}.png').convert('RGB').resize((240,427));sheet.paste(im,(240*j,0));draw.text((240*j+9,434),f'{i/FPS:.1f}s',fill='#f3d39a')
   sheet.save(ROOT/'nachiketa_yama_motion_v3_QA.jpg',quality=95)
  (ROOT/'nachiketa_yama_motion_v3.svg').write_bytes(frame(3.6))
  cairosvg.svg2png(bytestring=frame(3.6),write_to=str(ROOT/'nachiketa_yama_motion_v3.png'),output_width=1080,output_height=1920)
