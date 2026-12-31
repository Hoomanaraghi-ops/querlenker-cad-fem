# Last-Verschiebungs-Kurven aus dem Abaqus-Balkenmodell (abaqus/ergebnisse/ql_riks_LF*.csv)
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HIER = os.path.dirname(os.path.abspath(__file__))
fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
for lf, name, farbe, stil in ((1, "LF1 Bremsen", "#257de0", "-"), (3, "LF3 Schlagloch", "#f47230", "--"),
                              (6, "LF6 Kantenstoß rückw.", "#00b894", "-.")):
    r = list(csv.DictReader(open(os.path.join(HIER, "..", "abaqus", "ergebnisse", "ql_riks_LF%d.csv" % lf)), delimiter=";"))
    d = [(float(z["u_BJ_mm"]), float(z["lambda"]), float(z["ALLPD_Nmm"])) for z in r]
    d = [p for p in d if p[0] <= 15.3]  # danach einzelne Ausreisser
    ax.plot([p[0] for p in d], [p[1] for p in d], color=farbe, ls=stil, lw=2, label=name)
    erst = next(p for p in d if p[2] > 1.0)  # erste plastische Arbeit
    ax.plot(erst[0], erst[1], "o", color=farbe, ms=8)
ax.set_xlim(0, 16)
ax.set_ylim(0, 11)
ax.grid(axis="y", color="#e6e6e6")
ax.spines[["top", "right"]].set_visible(False)
ax.set_xlabel("Verschiebung am Traggelenk u_BJ [mm]")
ax.set_ylabel("Lastfaktor λ (Vielfaches der Auslegungslast)")
ax.set_title("Balkenmodell v3.1: globale Tragfähigkeit (Punkt = erste Plastizität)", fontsize=10)
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(os.path.join(HIER, "..", "bilder", "abaqus_riks.png"))
