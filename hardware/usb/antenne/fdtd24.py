"""FDTD 3D a 2,4 GHz : antenne du module ESP32-C6-WROOM-1 posee sur une carte. Calcul, pas mesure.

Contour de l'antenne releve dans le modele 3D officiel d'Espressif :
https://github.com/espressif/kicad-libraries/blob/main/3dmodels/espressif.3dshapes/ESP32-C6-WROOM-1.STEP
Conducteurs parfaits. Le circuit d'adaptation du module n'est pas publie : on compare des placements entre eux.
Repere en mm : x et y comme KiCad (y vers le bas), z = 0 sur la carte, sous le module."""
import numpy as np
from numba import njit, prange
C0 = 299792458.; E0 = 8.8541878128e-12; M0 = 4e-7*np.pi

# (X, Y) dans le repere du module, 18 x 25,5 mm, antenne en haut ; coins de 0,13 mm ignores
ANTENNE = [(14.80, 19.42), (15.68, 19.42), (15.68, 25.08), (10.55, 25.08), (10.55, 22.38), (8.79, 22.38), (8.79, 25.08), (5.74, 25.08), (5.74, 22.38), (3.99, 22.38), (3.99, 25.08),
           (1.04, 25.08), (1.04, 20.70), (1.79, 20.70), (1.79, 24.32), (3.24, 24.32), (3.24, 21.62), (6.49, 21.62), (6.49, 24.32), (8.04, 24.32), (8.04, 21.62), (11.30, 21.62),
           (11.30, 24.32), (12.62, 24.32), (12.62, 19.42), (13.38, 19.42), (13.38, 24.32), (14.80, 24.32)]
MASSE_Y = 19.04                  # bord de la masse du module, 0,38 mm sous les pattes : place du port
COURT, PORT = (14.80, 15.68), (12.62, 13.38)
EPM = .86                        # circuit imprime du module


@njit(parallel=True, fastmath=True, cache=True)
def pas_h(Ex, Ey, Ez, Hx, Hy, Hz, da, db, ix, iy, iz):
    nx, ny, nz = Ex.shape[0]-1, Ex.shape[1]-1, Ex.shape[2]-1
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                a = da[i, j, k]; b = db[i, j, k]
                Hx[i, j, k] = a*Hx[i, j, k]-b*((Ez[i, j+1, k]-Ez[i, j, k])*iy[j]-(Ey[i, j, k+1]-Ey[i, j, k])*iz[k])
                Hy[i, j, k] = a*Hy[i, j, k]-b*((Ex[i, j, k+1]-Ex[i, j, k])*iz[k]-(Ez[i+1, j, k]-Ez[i, j, k])*ix[i])
                Hz[i, j, k] = a*Hz[i, j, k]-b*((Ey[i+1, j, k]-Ey[i, j, k])*ix[i]-(Ex[i, j+1, k]-Ex[i, j, k])*iy[j])


@njit(parallel=True, fastmath=True, cache=True)
def pas_e(Ex, Ey, Ez, Hx, Hy, Hz, ax, bx, ay, by, az, bz, jx, jy, jz):
    nx, ny, nz = Ex.shape[0]-1, Ex.shape[1]-1, Ex.shape[2]-1
    for i in prange(1, nx):
        for j in range(1, ny):
            for k in range(1, nz):
                Ex[i, j, k] = ax[i, j, k]*Ex[i, j, k]+bx[i, j, k]*((Hz[i, j, k]-Hz[i, j-1, k])*jy[j]-(Hy[i, j, k]-Hy[i, j, k-1])*jz[k])
                Ey[i, j, k] = ay[i, j, k]*Ey[i, j, k]+by[i, j, k]*((Hx[i, j, k]-Hx[i, j, k-1])*jz[k]-(Hz[i, j, k]-Hz[i-1, j, k])*jx[i])
                Ez[i, j, k] = az[i, j, k]*Ez[i, j, k]+bz[i, j, k]*((Hy[i, j, k]-Hy[i-1, j, k])*jx[i]-(Hx[i, j, k]-Hx[i, j-1, k])*jy[j])


def lignes(cles, zone, fin, gros, marge, npml=8):
    """Lignes de maillage passant par toutes les `cles`, fines dans `zone`, de plus en plus larges dehors."""
    c = sorted(set(round(v, 3) for v in cles)); u = [c[0]]
    for v in c[1:]:
        assert not .05 < v-u[-1] < .14, f'lignes de maillage trop proches : {u[-1]} et {v}'
        if v-u[-1] > .05: u.append(v)                    # presque egales : confondues
    u = [u[0]-marge]+u+[u[-1]+marge]
    taille = lambda x: np.minimum(gros, fin+.22*np.maximum(0, np.maximum(zone[0]-x, x-zone[1])))
    o = [u[0]]
    for a, b in zip(u, u[1:]):
        t = np.linspace(a, b, 400); s = np.concatenate([[0], np.cumsum(np.diff(t)/taille((t[1:]+t[:-1])/2))])
        n = 1 if b-a < .4 else max(1, int(np.ceil(s[-1]-.15)));      # le port tient dans une seule maille
        o += list(np.interp(np.arange(1, n+1)/n*s[-1], s, t))
    return np.array([o[0]-gros*i for i in range(npml, 0, -1)]+o+[o[-1]+gros*i for i in range(1, npml+1)])


def simule(dielectriques, metaux, rubans, port, cles, zone, fin=.38, gros=6, marge=42, tns=7, f0=2.45e9, bande=(2.0e9, 3.0e9), fp=(2.405e9, 2.442e9, 2.48e9)):
    """dielectriques, metaux : paves (x0, x1, y0, y1, z0, z1[, er, tand]) ; un dielectrique remplace les precedents (er = 1 : trou).
    rubans : polygones rectilignes [(x0, x1, y0, y1)], z ; port : (axe, x, y, z), une arete du maillage. Rend f, Z(f), rendement aux frequences fp."""
    npml = 8
    x, y, z = [lignes(c, zo, fi, gros, marge)*1e-3 for c, zo, fi in zip(cles, zone, (fin, fin, .4))]
    d = [np.diff(c) for c in (x, y, z)]; dt = .98/(C0*np.sqrt(sum(1/q.min()**2 for q in d)))
    ext = [np.append(q, q[-1]) for q in d]; dual = [np.concatenate([[q[0]], (q[1:]+q[:-1])/2]) for q in ext]
    inv, jnv = [(1/q).astype(np.float32) for q in ext], [(1/q).astype(np.float32) for q in dual]
    forme = (len(x), len(y), len(z)); mil = [c+e/2 for c, e in zip((x, y, z), ext)]
    er, sg = np.ones(forme), np.zeros(forme); w = 2*np.pi*f0
    boite = lambda cs, p: np.ix_(*[np.where((c > p[2*i]*1e-3) & (c < p[2*i+1]*1e-3))[0] for i, c in enumerate(cs)])
    for p in dielectriques: q = boite(mil, p); er[q] = p[6]; sg[q] = w*E0*p[6]*p[7]
    def moy(a, axes):
        for t in axes: a = (a+np.roll(a, 1, t))/2
        return a
    def prof(c):
        s = np.zeros(len(c)); m = C0*np.log(1e4)*1.5/abs(c[npml]-c[0])
        for i in range(npml): s[i] = s[-1-i] = ((npml-i)/npml)**3*m
        return s
    S = prof(x)[:, None, None]+prof(y)[None, :, None]+prof(z)[None, None, :]
    A = []; EP = []
    for axes in ((1, 2), (0, 2), (0, 1)):
        e = moy(er, axes)*E0; k = (moy(sg, axes)/e+S)*dt/2; A += [(1-k)/(1+k), dt/e/(1+k)]; EP.append(e)
    k = S*dt/2; da, db = ((1-k)/(1+k)).astype(np.float32), (dt/M0/(1+k)).astype(np.float32)
    eps = 2e-5
    def metal(p):
        p = [v*1e-3 for v in p]
        for t in range(3):
            sel = [np.where(((mil[i] if i == t else c) >= p[2*i]-eps) & ((mil[i] if i == t else c) <= p[2*i+1]+eps))[0] for i, c in enumerate((x, y, z))]
            if all(len(q) for q in sel): A[2*t][np.ix_(*sel)] = 0; A[2*t+1][np.ix_(*sel)] = 0
    for p in metaux+rubans: metal(p)
    t, *pt = port; ii = [int(np.argmin(abs((mil[i] if i == t else c)-v*1e-3))) for i, (c, v) in enumerate(zip((x, y, z), pt))]; ii = tuple(ii)
    Lp = ext[t][ii[t]]; aire = np.prod([dual[i][ii[i]] for i in range(3) if i != t]); R = 50.
    e = EP[t][ii]; kk = dt*Lp/(2*R*e*aire); A[2*t][ii] = (1-kk)/(1+kk); A[2*t+1][ii] = dt/e/(1+kk); src = dt/(R*aire*e)/(1+kk)
    A = [a.astype(np.float32) for a in A]; F = [np.zeros(forme, np.float32) for _ in range(6)]
    nt = int(tns*1e-9/dt); T = 1/(2*np.pi*.55e9); t0 = 4.5*T; V, VS = np.zeros(nt), np.zeros(nt)
    # puissance rayonnee : flux a travers une boite, en regime sinusoidal (transformee de Fourier en cours de calcul)
    m = npml+3; lo, hi = (m,)*3, tuple(n-1-m for n in forme); faces = [(a, s) for a in range(3) for s in (0, 1)]
    def coupe(a, s, comp, decal=0):
        i = (lo if s == 0 else hi)[a]-decal; q = [slice(lo[b], hi[b]+1) for b in range(3)]; q[a] = i; return F[comp][tuple(q)]
    acc = {}; pas = max(1, int(1/(3.2e9*16*dt))); fp = np.array(fp)
    for n in range(nt):
        pas_h(*F, da, db, *inv); pas_e(*F, *A, *jnv)
        tt = (n+.5)*dt; VS[n] = np.exp(-((tt-t0)/T)**2/2)*np.sin(2*np.pi*f0*(tt-t0)); F[t][ii] += src*VS[n]; V[n] = F[t][ii]*Lp
        if n % pas == 0:
            pe, ph = np.exp(-2j*np.pi*fp*(n+1)*dt), np.exp(-2j*np.pi*fp*(n+.5)*dt)
            for a, s in faces:
                u, v = (a+1) % 3, (a+2) % 3
                for cle, champ, q in ((u, coupe(a, s, u), pe), (v, coupe(a, s, v), pe), (3+u, (coupe(a, s, 3+u)+coupe(a, s, 3+u, 1))/2, ph), (3+v, (coupe(a, s, 3+v)+coupe(a, s, 3+v, 1))/2, ph)):
                    w_ = acc.setdefault((a, s, cle), np.zeros((len(fp),)+champ.shape, np.complex64)); w_ += q[:, None, None]*champ*(pas*dt)
    f = np.linspace(*bande, 1001); ts = (np.arange(nt)+1)*dt
    ft = lambda s_, t_, f_: np.array([np.sum(s_*np.exp(-2j*np.pi*q*t_)) for q in f_])*dt
    def zi(f_): Vf, Sf = ft(V, ts, f_), ft(VS, ts-dt/2, f_); return Vf, (Sf-Vf)/R
    Vf, If = zi(f); Vp, Ip = zi(fp); entree = (Vp*Ip.conj()).real/2; flux = np.zeros(len(fp))
    for a, s in faces:
        u, v = (a+1) % 3, (a+2) % 3
        au, av = [q[lo[b]:hi[b]+1] for q, b in ((ext[u], u), (ext[v], v))]; du, dv = [q[lo[b]:hi[b]+1] for q, b in ((dual[u], u), (dual[v], v))]
        # les axes restants de la face sont ranges dans l'ordre croissant
        ordre = (u, v) if u < v else (v, u); poids = lambda p_, q_: (p_[:, None]*q_[None, :]) if ordre == (u, v) else (q_[:, None]*p_[None, :])
        # Eu est au milieu des mailles selon u et aux noeuds selon v ; Hv est au meme endroit. Idem pour Ev et Hu
        p1 = (acc[a, s, u]*acc[a, s, 3+v].conj()).real*poids(au, dv); p2 = (acc[a, s, v]*acc[a, s, 3+u].conj()).real*poids(du, av)
        flux += (1 if s else -1)*(p1-p2).sum((1, 2))/2
    return f, Vf/If, dict(rendement=flux/entree, cellules=int(np.prod(forme)), pas=nt, reste=float(abs(V[-nt//20:]).max()/abs(V).max()))
