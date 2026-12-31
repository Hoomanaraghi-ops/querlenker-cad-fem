# Schema: Lagerung und Kraefte im FEM-Modell, Draufsicht. Umriss aus cad/Querlenker_v3_1.STEP (benoetigt cadquery).
import os, math
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

HIER = os.path.dirname(os.path.abspath(__file__))
teil = cq.importers.importStep(os.path.join(HIER, "..", "cad", "Querlenker_v3_1.STEP"))
# CAD-Achsen: x vorwaerts, y oben, z = -y Fahrzeug -> Draufsicht (x, -z), aussen ist oben
fig, ax = plt.subplots(figsize=(10, 8.2), dpi=150)
for kante in teil.val().Edges():
    p = [kante.positionAt(t) for t in np.linspace(0, 1, 30)]
    ax.plot([q.x for q in p], [-q.z for q in p], color="#9c9c9c", lw=0.6)
# Kraefte am Traggelenk in CAD-Achsen (x, y, z), wie in ansys/ql_v33_netz_lastfaelle.py
F = {"LF1 Bremsen": (-7617, 134, -3206), "LF2 Kurve": (558, -280, 6730), "LF3 Schlagloch": (-8048, 235, -5652),
     "LF4 Kurvenbremsen": (-6607, -125, 3002), "LF5 Rückwärtsbremsen": (4087, 11, -255),
     "LF6 Kantenstoß rückw.": (9813, 111, -2663)}
BJ = (0, -70)
S = 0.014  # mm je N
for name, (fx, fy, fz) in F.items():
    e = (BJ[0] + S * fx, BJ[1] - S * fz)
    ax.annotate("", xy=e, xytext=BJ, arrowprops=dict(arrowstyle="-|>", color="#257de0", lw=1.8, shrinkA=0, shrinkB=0))
    u = np.array([fx, -fz]) / math.hypot(fx, fz)
    ax.text(e[0] + 6 * u[0], e[1] + 6 * u[1], "%s\n%s kN" % (name, ("%.1f" % (math.hypot(fx, fz) / 1000)).replace(".", ",")), fontsize=8.5,
            ha="right" if u[0] < -0.3 else "left" if u[0] > 0.3 else "center",
            va="bottom" if u[1] > 0.3 else "top" if u[1] < -0.3 else "center", color="#191919")
for x, z, name in ((0, 70, "Traggelenk"), (60, 430, "Vorderlager"), (-230, 430, "Hinterlager")):
    ax.add_patch(Circle((x, -z), 6, color="#191919", zorder=5))
ax.text(35, 30, "Traggelenk (BJ)\nKraft greift hier an, vertikal gehalten", ha="center", va="bottom", fontsize=9)
ax.text(60, -470, "Vorderlager (VL)\nVerschiebungen 0,\nDrehungen frei", ha="center", va="top", fontsize=9)
ax.text(-230, -470, "Hinterlager (HL)\nVerschiebungen 0,\nDrehungen frei", ha="center", va="top", fontsize=9)
ax.annotate("", xy=(175, -370), xytext=(105, -370), arrowprops=dict(arrowstyle="-|>", color="#666666"))
ax.text(140, -385, "vorwärts (x)", ha="center", va="top", fontsize=8.5, color="#666666")
ax.annotate("", xy=(105, -300), xytext=(105, -370), arrowprops=dict(arrowstyle="-|>", color="#666666"))
ax.text(112, -305, "außen", fontsize=8.5, color="#666666")
ax.set_title("Lagerung und Lastfälle im FEM-Modell (Draufsicht, Kraftanteile in der Ebene)", fontsize=11)
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(-330, 260); ax.set_ylim(-540, 75)
fig.tight_layout()
fig.savefig(os.path.join(HIER, "..", "bilder", "lastfaelle_randbedingungen.png"))
