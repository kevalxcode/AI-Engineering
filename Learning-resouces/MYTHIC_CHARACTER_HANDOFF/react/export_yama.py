"""Export exact V4 portrait geometry to React JSX; no raster tracing or redraw."""
from pathlib import Path
import xml.etree.ElementTree as ET
import json
root=Path(__file__).resolve().parents[1]
attrs={'stroke-width':'strokeWidth','stroke-linejoin':'strokeLinejoin','stroke-linecap':'strokeLinecap','fill-rule':'fillRule','clip-rule':'clipRule'}
def jsx(e,depth=1):
    tag=e.tag.split('}')[-1]; a=[]
    for k,v in e.attrib.items():
        if k=='id': a.append('data-part='+json.dumps(v)); continue
        if k in ('fill','stroke'):a.append(f'{k}={{color({json.dumps(v)})}}')
        else:a.append(attrs.get(k,k)+'='+json.dumps(v))
    s='  '*depth+'<'+tag+(' '+' '.join(a) if a else '')
    if not len(e):return s+' />'
    return s+'>\n'+'\n'.join(jsx(c,depth+1) for c in e)+'\n'+'  '*depth+'</'+tag+'>'
header='''// Generated from baseline SVGs by export_yama.py. Do not hand-edit this export.
import React from "react";
export type View = "threeQuarter" | "profile";
export type PaletteOverrides = Readonly<Record<string, string>>;
// Exact original pigment substitution only; not a new character or anatomical redesign.
export type PortraitProps = { view: View; palette?: PaletteOverrides; transform?: string };
'''
for name,v in [('Quarter','three_quarter'),('Profile','profile')]:
    el=ET.parse(root/'baseline'/f'yama_{v}_v4.svg').getroot()
    for part in ['RearHair','Head','Neck','Shoulders','Portrait']:
        groups=list(el)
        if part=='RearHair':groups=groups[:1]
        elif part=='Neck':groups=groups[1:2]
        elif part=='Head':groups=groups[2:5]
        elif part=='Shoulders':groups=groups[5:]
        header+=f'\nexport function Yama{name}{part}({{palette = {{}}, transform}}: Omit<PortraitProps,"view">) {{\n  const color = (original: string) => palette[original] ?? original;\n  return (<g transform={{transform}}>\n'+ '\n'.join(jsx(g,2) for g in groups)+'\n  </g>);\n}\n'
header+='''
export function YamaPortrait({view,palette,transform}: PortraitProps) {
  return view === "threeQuarter" ? <YamaQuarterPortrait palette={palette} transform={transform}/> : <YamaProfilePortrait palette={palette} transform={transform}/>;
}
// Standalone portrait preview; the neck and shoulders here are static reference art.
export function YamaPortraitPreview(props: PortraitProps) {
  return <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 310 445"><YamaPortrait {...props}/></svg>;
}
'''
(root/'react/YamaPortrait.tsx').write_text(header)
