from pathlib import Path
from copy import deepcopy
from lxml import etree as E
import sys, tempfile, subprocess
from concurrent.futures import ProcessPoolExecutor
import cairosvg
import nachiketa_yama_motion_v3 as base
ROOT=Path(__file__).resolve().parent
NS=base.NS
FPS=24; W=720; H=1280; DURATION=6

def grp(id,transform=None):
 e=E.Element('{'+NS+'}g',id=id)
 if transform:e.set('transform',transform)
 return e

def frame(t,view='quarter'):
 r=E.fromstring(base.frame(t)); ids={e.get('id'):e for e in r.iter() if e.get('id')}
 y=ids['yama']; old=ids['yama-head']; pose=old.get('transform')
 portrait=E.parse(str(ROOT/('yama_three_quarter_v4.svg' if view=='quarter' else 'yama_profile_v4.svg'))).getroot()
 parts={e.get('id'):e for e in portrait}
 fit='translate(-78 -156) scale(.52)' if view=='quarter' else 'translate(-72 -166) scale(.52)'
 hair_id='quarter-back-hair' if view=='quarter' else 'profile-hair-back'
 rear=grp('yama-moving-rear-hair',pose); h=grp('yama-rear-hair-fit',fit);h.append(deepcopy(parts[hair_id]));rear.append(h)
 paths=[e for e in y if e.tag.endswith('}path')]
 body=paths[0]; y.insert(y.index(body),rear);body.set('id','yama-neck-and-torso');body.set('fill','#4b6565')
 # Torso-anchored neck; top is hidden beneath moving jaw. No detached portrait neck.
 if view=='quarter':
  body.set('d','M-25 -35 Q-6 -41 22 -34 L26 -19 Q20 -1 44 10 Q76 14 88 38 Q79 65 59 79 Q52 117 38 151 L43 174 Q0 188 -42 174 L-37 153 Q-52 117 -59 79 Q-79 65 -88 38 Q-80 16 -45 13 Q-23 6 -25 -17Z')
  paths[1].set('d','M-8 -30 Q8 -40 22 -34 L26 -19 Q18 -3 44 10 Q61 15 74 40 Q58 60 40 70 Q35 100 21 111 L31 154 L43 174 Q17 181 4 178 L-6 123 L3 80 Q-5 64 4 10 Q-9 -2 -8 -30Z')
  paths[2].set('d','M-24 -23 Q-12 -14 -2 -8 L-7 12 Q-16 18 -25 24 Q-51 22 -73 34 L-61 53 Q-34 57 -4 49 L-21 32 Q-13 21 -8 9 Q-19 0 -24 -23Z')
 else:
  body.set('d','M-13 -35 Q6 -40 25 -31 L25 -12 Q24 1 46 12 Q79 18 88 38 Q79 65 59 79 Q52 117 38 151 L43 174 Q0 188 -42 174 L-37 153 Q-52 117 -59 79 Q-79 65 -88 38 Q-80 16 -45 13 Q-22 7 -15 -5Z')
  paths[1].set('d','M1 -33 Q14 -34 25 -31 L25 -12 Q24 1 46 12 Q61 15 74 40 Q58 60 40 70 Q35 100 21 111 L31 154 L43 174 Q17 181 4 178 L-6 123 L3 80 Q-5 64 4 10 Q0 -5 1 -33Z')
  paths[2].set('d','M-13 -24 Q-8 -12 4 -4 Q-2 12 -20 20 Q-52 23 -73 34 L-61 53 Q-34 57 -4 49 L-21 32 Q-12 16 -8 7Z')
 paths[1].set('fill','#344c4e');paths[2].set('fill','#5e7672');paths[3].set('stroke','#344c4e');y.remove(paths[4])
 new=grp('yama-head',pose); inner=grp('yama-view-art',fit)
 for k in [view+'-face',view+'-ear-and-hairline',view+'-crown']:inner.append(deepcopy(parts[k]))
 new.append(inner);y.replace(old,new)
 for e in y.iter():
  if e.get('fill') in {'#536d69','#374d50','#78908a'}:e.set('fill',{'#536d69':'#4b6565','#374d50':'#344c4e','#78908a':'#5e7672'}[e.get('fill')])
 assert not r.xpath('//*[local-name()="image"]')
 return E.tostring(r,encoding='utf-8')

def render(arg):
 i,d,view=arg;cairosvg.svg2png(bytestring=frame(i/FPS,view),write_to=str(Path(d)/f'{i:04d}.png'),output_width=W,output_height=H)

if __name__=='__main__':
 if '--preview' in sys.argv:
  for view in ['quarter','profile']:
   for t in [0,1.25,3.6]:
    cairosvg.svg2png(bytestring=frame(t,view),write_to=f'/tmp/v5_{view}_{t}.png',output_width=1080,output_height=1920)
 else:
  for view in ['quarter','profile']:
   data=frame(3.6,view);(ROOT/f'yama_v5_{view}_scene.svg').write_bytes(data);cairosvg.svg2png(bytestring=data,write_to=str(ROOT/f'yama_v5_{view}_scene.png'),output_width=1080,output_height=1920)
  with tempfile.TemporaryDirectory() as d:
   args=[(i,d,'quarter' if i<96 else 'profile') for i in range(FPS*DURATION)]
   with ProcessPoolExecutor(max_workers=6) as pool:
    for n,_ in enumerate(pool.map(render,args)):
     if n%36==0:print('Rendered',n+1,flush=True)
   subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',d+'/%04d.png','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'yama_v5_assembly_motion.mp4')],check=True)
