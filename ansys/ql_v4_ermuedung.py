# ql19_fatigue.py - Ermuedungsnachweis v4_7 (oertlich, in Anlehnung an FKM; Verfahren wie ql5_fatigue.py / v3.1)
# Aufruf: python ql19_fatigue.py   (im Ordner 03_Ansys\\v4_7)
import numpy as np, importlib.util, os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","")
spec=importlib.util.spec_from_file_location("ql",ROOT+"01_Lastenheft/querlenker_last.py")
ql=importlib.util.module_from_spec(spec); spec.loader.exec_module(ql)
P=ql.P; g=9.81; W=P['m']*g; Fzs=W*P['psi_v']/2
def rd(f):
    b=open(f,'rb').read()
    t=b.decode('utf-16') if b[:2] in (b'\xff\xfe',b'\xfe\xff') else b.decode('latin-1')
    d={}
    for l in t.splitlines()[1:]:
        p=l.split('\t')
        try: d[int(p[0])]=float(p[-1].replace(',','.'))
        except ValueError: pass
    return d

def load(v):
    D=ROOT+f"03_Ansys/{v}/"; U={}
    for c in ('EX','EZ'):
        M=[rd(D+f"unit_{c}_{k}.txt") for k in ['sx','sy','sz','sxy','syz','sxz']]
        ids=sorted(M[0]); U[c]=np.array([[m[i] for m in M] for i in ids])/1000.0
    P0={int(p[0]):[float(x.replace(',','.')) for x in p[1:]] for p in (l.split() for l in open(D+"nodes.txt"))}
    return U, np.array([P0[i] for i in ids])

def vm(s):
    x,y,z,a,b,c=s.T
    return np.sqrt(.5*((x-y)**2+(y-z)**2+(z-x)**2)+3*(a*a+b*b+c*c))

def arm(F):
    a=ql.solve(F)['F_BJ_on_arm']   # F_BJ on arm = -(-r), as in ql5_fatigue.py
    return np.array([a[0],a[2],-a[1]])

def brake(ax):
    Fz=W*(P['psi_v']+P['h']/P['L']*ax)/2; return (-ax*Fz,0,Fz)

def corner(ay):
    Fz=Fzs+P['m']*g*ay*P['h']/P['s']*P['eps_v']; return (0,-ay*Fz,Fz)

def rough(k): return (-0.3*k*Fzs,0,(1+k)*Fzs)

def both(a):
    Fz=Fzs+W*P['h']/P['L']*a/2+P['m']*g*a*P['h']/P['s']*P['eps_v']; return (-a*Fz,-a*Fz,Fz)

states={'B1':(brake(0),brake(0.5)),'B2':(corner(-0.5),corner(0.5)),'B3':(rough(-0.7),rough(0.7)),'B4':(both(0),both(0.35))}
Rm=310.; fW=0.30; Rz=100.; aR=0.22; Rmin=133.; jD=1.5
sW=fW*Rm; KR=1-aR*np.log10(Rz)*np.log10(2*Rm/Rmin); M=1.0e-3*Rm-0.04; sWK=sW*KR
k8=(1e6/1e8)**(1/15)
def fatigue(U,XYZ,scale=1.0):
    out={}
    for n,(F1,F2) in states.items():
        a1,a2=arm(F1),arm(F2)
        s1=scale*(a1[0]*U['EX']+a1[2]*U['EZ']); s2=scale*(a2[0]*U['EX']+a2[2]*U['EZ'])
        sa=vm((s2-s1)/2); I1=((s2+s1)/2)[:,:3].sum(1)
        smv=np.maximum(I1,-sWK/(1-M)); A=sWK-M*smv
        A=np.where(smv>sWK/(1+M), sWK*(1+M/3)/(1+M)-(M/3)*smv, A)
        util=sa*jD/A; i=int(util.argmax())
        out[n]=dict(sa=sa[i],sm=I1[i],A6=A[i],A8=A[i]*k8,u6=util[i],u8=util[i]/k8,at=XYZ[i].round().astype(int))
    return out

U,XYZ=load("v4_7")
for sc in (1.0, 103.5/98.7):   # 103.5 = konvergierte Spitze aus der lokalen Netzstudie (ql18)
    print("Skalierung",round(sc,3))
    for n,r in fatigue(U,XYZ,sc).items():
        print(n, "sa=%.1f A8=%.1f Ausl=%.2f S=%.2f CAD=%s"%(r['sa'],r['A8'],r['u8'],r['A8']/r['sa'],r['at']))
