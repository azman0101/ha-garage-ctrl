"""Place chaque reference de serigraphie hors des pastilles, vias NPTH, corps et autres textes."""
def place(b,p,U1=(90.8,28.5),interdit=()):
    mm=p.FromMM; occ=[p.BOX2I(p.VECTOR2I(mm(x),mm(y)),p.VECTOR2I(mm(z-x),mm(t-y))) for x,y,z,t in interdit]
    for f in b.GetFootprints():
        for q in f.Pads(): bb=q.GetBoundingBox(); bb.Inflate(mm(.12)); occ.append(bb)
        for g in f.GraphicalItems():
            if g.GetLayer()==p.F_SilkS: bb=g.GetBoundingBox(); bb.Inflate(mm(.08)); occ.append(bb) if f.GetReference()!='U1' or min(bb.GetWidth(),bb.GetHeight())<mm(1) else 0
    for t in b.GetDrawings():
        if t.GetLayer()==p.F_SilkS: bb=t.GetBoundingBox(); bb.Inflate(mm(.1)); occ.append(bb)
    bad=[]
    for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
        r=f.Reference()
        if not r.IsVisible() or r.GetLayer()!=p.F_SilkS: continue
        if f.GetReference()=='U1': r.SetPosition(p.VECTOR2I(mm(U1[0]),mm(U1[1]))); continue
        c=f.GetBoundingBox(False); x0,y0=c.GetCenter().x,c.GetCenter().y; hw,hh=c.GetWidth()//2,c.GetHeight()//2; ok=False
        cand=[]
        for ang in(0,90):
            for dx in range(-60,61,2):
                for dy in range(-60,61,2): cand.append((abs(dx)+abs(dy)+(8 if ang else 0),dx,dy,ang))
        cand.sort()
        for _,dx,dy,ang in cand:
            r.SetTextAngleDegrees(ang); r.SetKeepUpright(True); r.SetPosition(p.VECTOR2I(x0+mm(dx/10),y0+mm(dy/10))); bb=r.GetBoundingBox()
            if p.ToMM(bb.GetLeft())<38.5 or p.ToMM(bb.GetRight())>99.3 or p.ToMM(bb.GetTop())<.6 or p.ToMM(bb.GetBottom())>49.4: continue
            if not any(bb.Intersects(o) for o in occ): ok=True; bb.Inflate(mm(.08)); occ.append(bb); break
        if not ok: bad.append(f.GetReference()); r.SetVisible(False)
    print('references non placees:',bad)
