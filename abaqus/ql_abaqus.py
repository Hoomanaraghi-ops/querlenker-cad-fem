# -*- coding: utf-8 -*-
# Querlenker v3.1 als Balkenmodell in Abaqus/CAE (Learning Edition, < 1000 Knoten)
# Start: File -> Run Script.  Einheiten: mm, N, MPa. Achsen wie im CAD (y = oben).
# Ergebnisse: ql_log.txt und ql_riks_LF*.csv im Ordner WORK.
from __future__ import print_function
import os, math, traceback
try:  # Abaqus ueberschreibt sum/max/min/abs mit eigenen Funktionen
    from builtins import sum, max, min, abs
except ImportError:
    from __builtin__ import sum, max, min, abs

WORK = os.path.join(os.environ.get("QUERLENKER_DIR", r"C:\Querlenker"), "05_Abaqus")
BJ, VL, HL = (0., -125., 70.), (60., -140., 430.), (-230., -140., 430.)
NEL = 40                                   # Elemente je Schenkel
H, B, T = 34., 34., 5.                     # I-Profil v3.1
E, NU = 70000., 0.33
PLASTIC = ((260., 0.0), (310., 0.06))      # ANNAHME: EN AW-6082 T6, Rp0.2 / Rm
IMPERF = 0.5                               # ANNAHME: Vorkruemmung in Schenkelmitte [mm]
F = {1: (-7617., 134., -3206.), 3: (-8048., 235., -5652.),
     5: (4087., 11., -255.), 6: (9813., 111., -2663.)}
RIKS = (1, 3, 6)

def sub(a, b): return [a[i] - b[i] for i in range(3)]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def unit(a):
    n = math.sqrt(sum(x*x for x in a)); return [x/n for x in a]

def mesh(imperf):
    nodes, elems, n1 = {1: BJ}, {"VL": [], "HL": []}, {}
    nid, eid, ends = 1, 0, {}
    for name, end in (("VL", VL), ("HL", HL)):
        d = sub(end, BJ)
        n1[name] = unit(cross(d, [0., 1., 0.]))       # quer zum Schenkel, in der Lenkerebene
        prev = 1
        for i in range(1, NEL + 1):
            s = i / float(NEL); nid += 1
            a = imperf * math.sin(math.pi * s)
            nodes[nid] = [BJ[k] + s*d[k] + a*n1[name][k] for k in range(3)]
            eid += 1; elems[name].append((eid, prev, nid)); prev = nid
        ends[name] = prev
    return nodes, elems, n1, ends

def head(imperf, plastic):
    nodes, elems, n1, ends = mesh(imperf)
    L = ["*Heading", "Querlenker v3.1 Balkenmodell", "*Node"]
    L += ["%d, %.5f, %.5f, %.5f" % ((k,) + tuple(v)) for k, v in sorted(nodes.items())]
    for name in ("VL", "HL"):
        L.append("*Element, type=B31, elset=%s" % name)
        L += ["%d, %d, %d" % e for e in elems[name]]
    L += ["*Elset, elset=ALLE", "VL, HL",
          "*Nset, nset=BJSET", "1",
          "*Nset, nset=VLSET", str(ends["VL"]),
          "*Nset, nset=HLSET", str(ends["HL"]),
          "*Nset, nset=SUP", "1, %d, %d" % (ends["VL"], ends["HL"])]
    for name in ("VL", "HL"):
        L += ["*Beam Section, elset=%s, material=AW6082, section=I" % name,
              "%g, %g, %g, %g, %g, %g, %g" % (H/2, H, B, B, T, T, T),
              "%.6f, %.6f, %.6f" % tuple(n1[name])]
    L += ["*Material, name=AW6082", "*Elastic", "%g, %g" % (E, NU)]
    if plastic:
        L.append("*Plastic")
        L += ["%g, %g" % p for p in PLASTIC]
    L += ["*Boundary", "VLSET, 1, 3", "HLSET, 1, 3", "BJSET, 2, 2"]
    return L

def cload(i):
    return ["BJSET, %d, %g" % (k + 1, F[i][k]) for k in range(3)]

def inp_elastic():
    L = head(0.0, False)
    for i in sorted(F):
        L += ["*Step, name=LF%d, perturbation" % i, "*Static",
              "*Cload, op=NEW"] + cload(i)
        L += ["*Output, field", "*Node Output", "U, RF",
              "*Element Output", "SF, S", "*End Step"]
    return "\n".join(L) + "\n"

def inp_riks(i):
    L = head(IMPERF, True)
    L += ["*Step, name=LF%d, nlgeom=YES, inc=400" % i, "*Static, riks",
          "0.5, 1.0, 1e-06, 0.5, 40.0, BJSET, 1, 15.0",
          "*Cload"] + cload(i)
    L += ["*Output, field", "*Node Output", "U", "*Element Output", "S, PEEQ",
          "*Output, history, frequency=1", "*Energy Output", "ALLPD",
          "*Node Output, nset=SUP", "RF1, RF2, RF3",
          "*Node Output, nset=BJSET", "U1, U2, U3", "*End Step"]
    return "\n".join(L) + "\n"

def log(s):
    print(s)
    f = open(os.path.join(WORK, "ql_log.txt"), "a"); f.write(s + "\n"); f.close()

def run(name, text):
    from abaqus import mdb
    from abaqusConstants import OFF
    f = open(name + ".inp", "w"); f.write(text); f.close()
    if name in mdb.jobs.keys(): del mdb.jobs[name]
    job = mdb.JobFromInputFile(name=name, inputFileName=os.path.join(WORK, name + ".inp"))
    job.submit(consistencyChecking=OFF); job.waitForCompletion()
    log("Job %s: %s" % (name, job.status))

def post_elastic():
    from odbAccess import openOdb
    odb = openOdb("ql_elast.odb", readOnly=True)
    for i in sorted(F):
        fr = odb.steps["LF%d" % i].frames[-1]
        u = [v.data for v in fr.fieldOutputs["U"].values if v.nodeLabel == 1][0]
        sf = {}
        for v in fr.fieldOutputs["SF"].values: sf[v.elementLabel] = v.data[0]
        log("ELASTISCH LF%d: u_BJ = %.3f mm (%.3f, %.3f, %.3f); N_VL = %.0f N; N_HL = %.0f N"
            % (i, math.sqrt(sum(x*x for x in u)), u[0], u[1], u[2], sf[NEL//2], sf[NEL + NEL//2]))
    odb.close()

def post_riks(i):
    from odbAccess import openOdb
    odb = openOdb("ql_riks_LF%d.odb" % i, readOnly=True)
    regions = odb.steps["LF%d" % i].historyRegions
    rf, u, pd = {}, {}, {}
    for key in regions.keys():
        out = regions[key].historyOutputs
        label = key.split(".")[-1]
        for k in out.keys():
            for t, val in out[k].data:
                if k.startswith("RF"):
                    rf.setdefault(t, [0., 0., 0.])[int(k[2]) - 1] += val
                elif k in ("U1", "U2", "U3") and label == "1":
                    u.setdefault(t, [0., 0., 0.])[int(k[1]) - 1] = val
                elif k == "ALLPD":
                    pd[t] = val
    ff = sum(x*x for x in F[i])
    rows = []
    for t in sorted(rf):
        lam = -sum(rf[t][k]*F[i][k] for k in range(3)) / ff
        d = math.sqrt(sum(x*x for x in u.get(t, [0, 0, 0])))
        rows.append((lam, d, pd.get(t, 0.0)))
    f = open("ql_riks_LF%d.csv" % i, "w"); f.write("lambda;u_BJ_mm;ALLPD_Nmm\n")
    for r in rows: f.write("%.4f;%.4f;%.3f\n" % r)
    f.close()
    first = [r for r in rows if r[2] > 1.0]
    top = sorted([r for r in rows if r[1] <= 15.3])[-1]   # nur bis u_BJ = 15 mm (einzelne Ausreisser danach)
    if first:
        log("RIKS LF%d: plastisch ab lambda ca. %.2f (u_BJ %.2f mm)" % (i, first[0][0], first[0][1]))
    else:
        log("RIKS LF%d: kein Fliessen erreicht" % i)
    log("RIKS LF%d: groesster Lastfaktor %.2f bei u_BJ %.2f mm%s"
        % (i, top[0], top[1], " (Ende der Kurve, kein Maximum erreicht)" if top == rows[-1] else ""))
    odb.close()

def main():
    if not os.path.isdir(WORK): os.makedirs(WORK)
    os.chdir(WORK)
    open("ql_log.txt", "w").close()
    try:
        run("ql_elast", inp_elastic()); post_elastic()
        for i in RIKS:
            run("ql_riks_LF%d" % i, inp_riks(i)); post_riks(i)
        log("FERTIG")
    except Exception:
        log(traceback.format_exc())

if __name__ == "__main__":
    main()
