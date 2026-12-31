# Diagramm zur Netzstudie: Vergleichsspannung ueber Elementgroesse (Daten aus netzstudie.csv)
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HIER = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HIER, "netzstudie.csv"))))
ZUL = 260 / 1.2  # Rp0,2 / S_min (LF3, LF6)
felder = [("NABE", "LF3", "Nabe, ausgerundete Kante (LF3)"),
          ("HL_B", "LF6", "Hinteres Auge, unten (LF6)"),
          ("HL_A", "LF6", "Hinteres Auge, oben (LF6)")]
farben = {"v3.1": ("#f47230", "s", "v3.1 (scharfe Nabenkante)"), "v3.3": ("#257de0", "o", "v3.3 (R5 an der Nabe)")}
fig, axs = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True, dpi=150)
for ax, (stelle, lf, titel) in zip(axs, felder):
    for ver, (farbe, marke, name) in farben.items():
        d = sorted((float(r["h_mm"]), float(r["sigma_v_MPa"])) for r in rows
                   if r["version"] == ver and r["stelle"] == stelle and r["lastfall"] == lf)
        ax.plot([p[0] for p in d], [p[1] for p in d], color=farbe, marker=marke, lw=2, ms=7, label=name)
    ax.axhline(ZUL, color="#666666", lw=1, ls="--")
    ax.set_title(titel, fontsize=10)
    ax.set_xscale("log")
    ax.set_xticks([2.0, 1.5, 1.0, 0.7, 0.5], ["2,0", "1,5", "1,0", "0,7", "0,5"])
    ax.minorticks_off()
    ax.set_xlim(2.3, 0.45)  # feineres Netz nach rechts
    ax.set_ylim(0, 240)
    ax.grid(axis="y", color="#e6e6e6")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel("Elementgröße in der Kugel [mm]")
axs[0].set_ylabel("Vergleichsspannung [MPa]")
axs[0].text(2.2, ZUL + 4, "Grenze bei S = 1,2: 217 MPa", fontsize=8, color="#666666")
fig.legend(*axs[0].get_legend_handles_labels(), loc="upper center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig(os.path.join(HIER, "..", "bilder", "netzkonvergenz.png"))
