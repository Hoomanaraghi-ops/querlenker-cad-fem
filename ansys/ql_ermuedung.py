import numpy as np, sys, importlib.util, json
D="./"  # Ordner mit den Ansys-Exporten (unit_EX_*, unit_EZ_*, nodes.txt), nicht im Repository
def rd(f):
    b=open(D+f,'rb').read()
    t=b.decode('utf-16') if b[:2] in (b'\xff\xfe',b'\xfe\xff') else b.decode('latin-1')
    d={}
    for l in t.splitlines()[1:]:
        p=l.split('\t')
        try: d[int(p[0])]=float(p[-1].replace(',','.'))
        except: pass
    return d
comps=['sx','sy','sz','sxy','syz','sxz']
U={}
for c in ('EX','EZ'):
    M=[rd(f"unit_{c}_{k}.txt") for k in comps]
    ids=sorted(M[0]); U[c]=np.array([[m[i] for m in M] for i in ids])/1000.0
P0={}
for l in open(D+"nodes.txt"):
    p=l.split(); P0[int(p[0])]=[float(x.replace(',','.')) for x in p[1:]]
XYZ=np.array([P0[i] for i in ids])
def vm(s):
    x,y,z,a,b,c=s.T
    return np.sqrt(.5*((x-y)**2+(y-z)**2+(z-x)**2)+3*(a*a+b*b+c*c))
def sig(Fveh_arm):  # CAD components
    FX,FZ=Fveh_arm
    return FX*U['EX']+FZ*U['EZ']
spec=importlib.util.spec_from_file_location("ql","../berechnung/querlenker_last.py")
ql=importlib.util.module_from_spec(spec); spec.loader.exec_module(ql)
P=ql.P; g=9.81; W=P['m']*g
Fzs=W*P['psi_v']/2
def arm(F):
    r=ql.solve(F); FBJ=-r['F_BJ_on_arm']          # vehicle, as in ergebnis.json
    a=-FBJ                                         # on arm, vehicle
    return np.array([a[0],a[2],-a[1]])             # CAD
def brake(ax):
    Fz=W*(P['psi_v']+P['h']/P['L']*ax)/2; return (-ax*Fz,0,Fz)
def corner(ay):   # ay>0: left wheel outer, road force points inward (-y)
    Fz=Fzs+P['m']*g*ay*P['h']/P['s']*P['eps_v']; return (0,-ay*Fz,Fz)
def rough(k):     # vertical +-, longitudinal 0.3 of the dynamic part
    return (-0.3*k*Fzs,0,(1+k)*Fzs)
def both(a):      # braking in left/right corner
    Fz=Fzs+W*P['h']/P['L']*a/2+P['m']*g*a*P['h']/P['s']*P['eps_v']; return (-a*Fz,-a*Fz,Fz)
states={
 'B1 Bremsen 0 <-> 0,5 g':(brake(0),brake(0.5)),
 'B2 Kurve -0,5 g <-> +0,5 g':(corner(-0.5),corner(0.5)),
 'B3 Fahrbahn 1g +-0,7g':(rough(-0.7),rough(0.7)),
 'B4 Kurvenbremsen 0 <-> 0,35 g':(both(0),both(0.35)),
}
# check superposition against static LF1
LF1=arm(ql.cases(P)['LF1 Bremsen']); print("LF1 arm CAD",LF1.round(), "peak vM", vm(sig(LF1[[0,2]])).max())
# FKM-like local check, forged EN AW-6082 T6
Rm=310.; fW=0.30; Rz=100.; aR=0.22; Rmin=133.; jD=1.5
sW=fW*Rm; KR=1-aR*np.log10(Rz)*np.log10(2*Rm/Rmin); M=1.0e-3*Rm-0.04
sWK=sW*KR
print("sW",sW,"KR",KR,"M",M,"sWK",sWK,"zul",sWK/jD)
for name,(F1,F2) in states.items():
    a1,a2=arm(F1),arm(F2)
    s1,s2=sig(a1[[0,2]]),sig(a2[[0,2]])
    sa=vm((s2-s1)/2); sm=(s2+s1)/2; I1=sm[:,:3].sum(1)
    R=np.where(sa>0, I1/np.maximum(sa,1e-9),0)
    # Haigh, FKM: -inf<R<=0 slope M, 0<R<0.5 slope M/3; no credit beyond R=-inf
    smv=np.maximum(I1,-sWK/(1-M))
    A=sWK-M*smv
    hi=smv>sWK/(1+M)
    A=np.where(hi, sWK*(1+M/3)/(1+M)-(M/3)*smv, A)
    util=sa*jD/(A*0.7356)
    i=int(util.argmax())
    print(f"{name}: F1={a1.round()} F2={a2.round()} | sa={sa[i]:.1f} sm={I1[i]:.1f} sAK={A[i]*0.7356:.1f} Ausl={util[i]:.2f} S={A[i]*0.7356/sa[i]:.2f} max_sa={sa.max():.1f} at CAD {XYZ[i].round()}")
