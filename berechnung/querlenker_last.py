# Lastenheft vorderer unterer Querlenker - Lastfallrechnung (quasi-statisch)
# ALLE Eingaben mit [A#] sind ANNAHMEN (keine Herstellerdaten).
import numpy as np, json
g=9.81
P=dict(
 m=1500.0,        # [A1] Auslegungsmasse inkl. Zuladung (kg)
 psi_v=0.60,      # [A2] Gewichtsanteil Vorderachse
 L=2.65,          # [A3] Radstand (m)
 s=1.54,          # [A3] Spurweite vorn (m)
 h=0.55,          # [A3] Schwerpunkthoehe (m)
 rdyn=0.316,      # [A4] dyn. Reifenradius 205/55 R16 (m)
 ax=1.0, ay=1.0,  # [A5] Auslegungsverzoegerung/-querbeschl. in g (mu=1,0 trocken)
 eps_v=0.55,      # [A6] Anteil der Querlastverlagerung auf Vorderachse
 k_pot=3.0,       # [A7] dyn. Faktor Schlagloch auf stat. Radlast
 mu_pot=0.5,      # [A7] Laengskraft/Vertikalkraft beim Kantenstoss
)
# Geometrie relativ zur Radmitte WC (mm): x vorwaerts, y nach aussen, z oben  [A8]
G=dict(
 BJ=(0,-70,-125),      # Traggelenk
 VL=(60,-430,-140),    # Vorderlager (Querlenker)
 HL=(-230,-430,-140),  # Hinterlager (Querlenker)
 T =(-37,-190,405),    # Federbein-Kopflager
 TRo=(-115,-85,-105),  # Spurstange aussen
 TRi=(-125,-330,-85),  # Spurstange innen
 CP=(0,0,-316),        # Reifenaufstandspunkt
)
G={k:np.array(v,float) for k,v in G.items()}
def unit(v): return v/np.linalg.norm(v)
def cases(P):
    W=P['m']*g
    Fz_stat=W*P['psi_v']/2
    # Bremsen: ideale Verteilung, mu=ax
    Fz_b=W*(P['psi_v']+P['h']/P['L']*P['ax'])/2
    Fx_b=-P['ax']*Fz_b
    # Kurve (kurvenaeusseres linkes Rad, Rechtskurve)
    dF=P['m']*g*P['ay']*P['h']/P['s']*P['eps_v']
    Fz_k=Fz_stat+dF
    Fy_k=-P['ay']*Fz_k   # Strassenkraft zeigt zur Kurvenmitte (nach innen = -y)
    # Schlagloch/Kantenstoss
    Fz_p=P['k_pot']*Fz_stat
    Fx_p=-P['mu_pot']*Fz_p
    # Bremsen in der Kurve (Kammscher Kreis): ax=ay=0,7 g, Resultierende 0,99 g, mu=1  [A5]
    a=0.7
    Fz_c=Fz_stat+W*P['h']/P['L']*a/2+P['m']*g*a*P['h']/P['s']*P['eps_v']
    res=np.hypot(a,a); Fx_c=-Fz_c*a/res; Fy_c=-Fz_c*a/res
    # Zusatzfaelle mit Laengskraft nach vorn (+x)
    # LF5 Rueckwaertsbremsen: Achslastverlagerung nach hinten, mu=ax
    Fz_r=W*(P['psi_v']-P['h']/P['L']*P['ax'])/2
    Fx_r=P['ax']*Fz_r
    # LF6 Kantenstoss rueckwaerts: LF3 mit gespiegelter Laengskraft
    return {
      'LF0 statisch (1g)':(0,0,Fz_stat),
      'LF1 Bremsen':(Fx_b,0,Fz_b),
      'LF2 Kurve (aussen)':(0,Fy_k,Fz_k),
      'LF3 Schlagloch':(Fx_p,0,Fz_p),
      'LF4 Kurvenbremsen':(Fx_c,Fy_c,Fz_c),
      'LF5 Rueckwaertsbremsen':(Fx_r,0,Fz_r),
      'LF6 Kantenstoss rueckwaerts':(-Fx_p,0,Fz_p)}
def solve(F):
    # Knoten BJ: Querlenker = 2 Stabkraefte (BJ->VL, BJ->HL), Spurstange = 1 Stab, Federbein-Kopf = 3 Komponenten
    Fc=np.array(F,float)
    d1=unit(G['VL']-G['BJ']); d2=unit(G['HL']-G['BJ']); d3=unit(G['TRi']-G['TRo'])
    # Unbekannte: S1,S2 (Zug positiv, Kraft auf Achsschenkel zeigt zum Lager hin), S3 (Spurstange, Zug+), Tx,Ty,Tz
    A=np.zeros((6,6)); b=np.zeros(6)
    def col(pt,dirv): return np.concatenate([dirv,np.cross(pt-G['BJ'],dirv)])
    A[:,0]=col(G['BJ'],d1); A[:,1]=col(G['BJ'],d2); A[:,2]=col(G['TRo'],d3)
    for i in range(3):
        e=np.zeros(3); e[i]=1; A[:,3+i]=col(G['T'],e)
    ext=np.concatenate([Fc,np.cross(G['CP']-G['BJ'],Fc)])
    x=np.linalg.solve(A,-ext)
    S1,S2,S3,T=x[0],x[1],x[2],x[3:]
    # Kraefte auf den Lenker an den Lagern = Gegenkraft: Lenker zieht Achsschenkel zum Lager mit S -> Achsschenkel zieht Lenker zum BJ hin
    FBJ=S1*d1+S2*d2   # Kraft des Lenkers auf Achsschenkel
    res=Fc+S1*d1+S2*d2+S3*d3+T
    assert np.linalg.norm(res)<1e-6, res
    mo=np.cross(G['CP']-G['BJ'],Fc)+np.cross(G['TRo']-G['BJ'],S3*d3)+np.cross(G['T']-G['BJ'],T)
    assert np.linalg.norm(mo)<1e-4, mo
    return dict(S_VL=S1,S_HL=S2,S_TR=S3,T=T,F_BJ_on_arm=-FBJ,
                F_VL_on_body=-S1*(-d1)*1, F_HL_on_body=S2*d2*0)
if __name__=="__main__":
    out={}
    cs=cases(P)
    print({k:[round(x) for x in v] for k,v in cs.items()})
    for k,F in cs.items():
        r=solve(F)
        FBJ=-r['F_BJ_on_arm']
        print(k,"| Stab VL %.0f N, Stab HL %.0f N, Spurstange %.0f N, Federbein-Kopf %s N, |F_BJ| %.0f N, FBJ %s"%(r['S_VL'],r['S_HL'],r['S_TR'],np.round(r['T']),np.linalg.norm(FBJ),np.round(FBJ)))
        out[k]=dict(F=[float(x) for x in F],S_VL=float(r['S_VL']),S_HL=float(r['S_HL']),S_TR=float(r['S_TR']),T=[float(x) for x in r['T']],FBJ=[float(x) for x in FBJ])
    json.dump(dict(P=P,G={k:v.tolist() for k,v in G.items()},cases=out),open('ergebnis.json','w'),indent=1)
