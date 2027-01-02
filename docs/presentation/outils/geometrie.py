#!/usr/bin/python3
"""Extrait de la carte finale les formes utiles au time lapse et a la carte cliquable. Demande le module pcbnew (KiCad 9).
Usage : geometrie.py sortie.json"""
import json,os,re,sys
import pcbnew as p
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
b=p.LoadBoard(R+'/hardware/archive-batterie/garage-gateway.kicad_pcb'); bb=b.GetBoardEdgesBoundingBox(); X,Y=bb.GetX()+50000,bb.GetY()+50000
pt=lambda q:[round((q.x-X)/1e6,3),round((q.y-Y)/1e6,3)]
def polys(s): return [[pt(c.CPoint(i)) for i in range(c.PointCount())] for c in (s.Outline(k) for k in range(s.OutlineCount()))]
D={'pads':{},'pieces':{},'pistes':[],'vias':[],'zones':[]}
for f in b.GetFootprints():
    r=f.GetReference(); D['pads'][r]=[]
    for a in f.Pads():
        for c in ((p.F_Cu,'F'),(p.B_Cu,'B')):
            if a.IsOnLayer(c[0]): 
                s=p.SHAPE_POLY_SET(); a.TransformShapeToPolygon(s,c[0],0,5000,p.ERROR_INSIDE); D['pads'][r]+=[[c[1],q] for q in polys(s)]
    for g in f.GraphicalItems():
        if g.IsOnLayer(p.F_Cu) and hasattr(g,'TransformShapeToPolygon'): s=p.SHAPE_POLY_SET(); g.TransformShapeToPolygon(s,p.F_Cu,0,5000,p.ERROR_INSIDE); D['pads'][r]+=[['F',q] for q in polys(s)]
    x=f.GetBoundingBox(False); D['pieces'][r]=[*pt(f.GetPosition()),*pt(x.GetPosition()),*pt(x.GetEnd())]
for t in b.GetTracks():
    if t.Type()==p.PCB_VIA_T: D['vias'].append(pt(t.GetPosition()))
    else: D['pistes'].append(['F' if t.GetLayer()==p.F_Cu else 'B',*pt(t.GetStart()),*pt(t.GetEnd()),t.GetWidth()/1e6,t.GetNetname()])
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l,n in ((p.F_Cu,'F'),(p.B_Cu,'B')):
        if z.IsOnLayer(l): D['zones']+=[[n,q] for q in polys(z.GetFilledPolysList(l))]
bloc=None; D['blocs']=[]
for l in open(R+'/hardware/archive-batterie/docs/B2-table-connexions.md'):
    if l.startswith('### '): D['blocs'].append([l[4:].strip(),[]])
    elif l.startswith('## Par net'): break
    elif (m:=re.match(r'\| ([A-Z]+\d+)\b',l)) and D['blocs']: D['blocs'][-1][1].append(m[1])
json.dump(D,open(sys.argv[1],'w')); print({k:len(v) for k,v in D.items()},[(a,len(c)) for a,c in D['blocs']])
