import math, traceback, codecs
import System
import os
OUT = os.path.join(os.environ.get("QUERLENKER_DIR", r"C:\Querlenker"), r"03_Ansys\v4_7")
def L(s):
    f = codecs.open(OUT + r"\v4_7a_log.txt", "a", "utf-8")
    try: f.write(u"%s\n" % s)
    except: f.write(u"(Text nicht lesbar)\n")
    f.close()
try:
    for cfg in ExtAPI.Application.SolveConfigurations:
        try:
            cfg.SolveProcessSettings.MaxNumberOfCores = 2
            L(u"Kerne %s = %s" % (cfg.Name, cfg.SolveProcessSettings.MaxNumberOfCores))
        except: L("Kerne nicht gesetzt: " + traceback.format_exc().splitlines()[-1])
except: L("SolveConfigurations: " + traceback.format_exc().splitlines()[-1])
mm = lambda v: Quantity("%s [mm]" % v)
N = lambda v: Quantity("%s [N]" % v)
# Kraft auf den Lenker in CAD-Achsen (x, y oben, z = -y Fahrzeug)
F = {1:(-7617,134,-3206), 2:(558,-280,6730), 3:(-8048,235,-5652), 4:(-6607,-125,3002)}
P = {"BJ":(0,-125,70), "VL":(60,-140,430), "HL":(-230,-140,430)}
def sel(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities); s.Ids = ids
    return s
def export_values(res):
    p = OUT + r"\tmp_mises.txt"; res.ExportToTextFile(p)
    raw = open(p, "rb").read()
    txt = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("latin-1")
    val = {}
    for line in txt.splitlines()[1:]:
        q = line.split("\t")
        try: val[int(q[0])] = float(q[-1].replace(",", "."))
        except: pass
    return val
def bild(obj, name):
    try:
        obj.Activate()
        Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
        Graphics.Camera.SetFit()
        s = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
        s.CurrentGraphicsDisplay = False
        s.Background = GraphicsBackgroundType.White
        s.Width = 1600; s.Height = 900
        Graphics.ExportImage(OUT + "\\" + name + ".png", GraphicsImageExportFormat.PNG, s)
        L("Bild " + name)
    except:
        L(traceback.format_exc())
try:
    ExtAPI.Application.ActiveUnitSystem = MechanicalUnitSystem.StandardNMM
    body = Model.Geometry.GetChildren(DataModelObjectCategory.Body, True)[0]
    body.Material = "AW6082T6"
    faces = list(body.GetGeoBody().Faces)
    curved = [f for f in faces if f.SurfaceType != GeoSurfaceTypeEnum.GeoSurfacePlane]
    cyl = [f for f in curved if f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfaceCylinder]
    k = 1000.0 if max([f.Radius for f in cyl]) < 1.0 else 1.0
    main, fil = [], []
    for f in curved:
        try: r = f.Radius*k
        except: r = -1
        c = [v*k for v in f.Centroid]
        L("face id=%d %s r=%.2f A=%.0f c=(%.1f, %.1f, %.1f)" % (f.Id, f.SurfaceType, r, f.Area*k*k, c[0], c[1], c[2]))
        isc = f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfaceCylinder
        if isc and min(abs(r-x) for x in (19,20,26,28)) < 0.2: main.append(f)
        else: fil.append(f)
    def pick(r, key):
        x, y, z = P[key]
        ids = [f.Id for f in main if abs(f.Radius*k - r) < 0.2 and math.hypot(f.Centroid[0]*k - x, f.Centroid[2]*k - z) < 45]
        L("pick %s r=%s: %s" % (key, r, ids))
        if not ids: raise Exception("keine Bohrung " + key)
        return ids
    bores = {"BJ": pick(19,"BJ"), "VL": pick(20,"VL"), "HL": pick(20,"HL")}
    filids = [f.Id for f in fil]
    L("Verrundungsflaechen: %s" % filids)
    eyes = [f for f in main if abs(f.Radius*k - 26) < 0.2]
    eids = sorted(set([e.Id for f in eyes for e in f.Edges]))
    L("Augen-Kanten (2 mm): %d" % len(eids))
    ge = body.GetGeoBody()
    kurz = [(e.Id, e.Length*k) for e in ge.Edges if e.Length*k < 5]
    L("Kurze Kanten < 5 mm: %d, min=%s" % (len(kurz), min([l for i, l in kurz]) if kurz else None))
    rp = {}
    for key in ("BJ","VL","HL"):
        r = Model.AddRemotePoint(); r.Name = "RP " + key; r.Location = sel(bores[key])
        r.XCoordinate, r.YCoordinate, r.ZCoordinate = mm(P[key][0]), mm(P[key][1]), mm(P[key][2])
        r.Behavior = LoadBehavior.Deformable
        rp[key] = r
    mesh = Model.Mesh
    mesh.ElementSize = mm(5)
    fs = mesh.AddSizing(); fs.Location = sel(filids); fs.ElementSize = mm(5)
    es = mesh.AddSizing(); es.Location = sel(eids); es.ElementSize = mm(5)

    A = {}
    def build(i, an):
        an.Name = "Statik LF%d" % i
        a = {"an": an}
        for key in ("VL","HL"):
            d = an.AddRemoteDisplacement(); d.Name = "Lager %s" % key; d.Location = rp[key]
            for c in (d.XComponent, d.YComponent, d.ZComponent): c.Output.DiscreteValues = [mm(0)]
            a[key] = d
        d = an.AddRemoteDisplacement(); d.Name = "BJ vertikal"; d.Location = rp["BJ"]
        d.YComponent.Output.DiscreteValues = [mm(0)]
        a["BJ"] = d
        rf = an.AddRemoteForce(); rf.Name = "Kraft LF%d" % i; rf.Location = rp["BJ"]
        rf.DefineBy = LoadDefineBy.Components
        for c, v in zip((rf.XComponent, rf.YComponent, rf.ZComponent), F[i]): c.Output.DiscreteValues = [N(v)]
        so = an.Solution
        s = so.AddEquivalentStress(); s.Name = "Mises LF%d" % i; a["s"] = s
        sf = so.AddEquivalentStress(); sf.Name = "Mises R8 LF%d" % i; sf.Location = sel(filids); a["sf"] = sf
        u = so.AddTotalDeformation(); u.Name = "u LF%d" % i; a["u"] = u
        for ax, o in (("x", NormalOrientationType.XAxis), ("y", NormalOrientationType.YAxis), ("z", NormalOrientationType.ZAxis)):
            d = so.AddDirectionalDeformation(); d.NormalOrientation = o; d.Location = sel(bores["BJ"]); d.Name = "uBJ %s LF%d" % (ax, i); a[ax] = d
        ub = so.AddTotalDeformation(); ub.Location = sel(bores["BJ"]); ub.Name = "u BJ LF%d" % i; a["ub"] = ub
        for key in ("VL","HL","BJ"):
            r = so.AddForceReaction(); r.BoundaryConditionSelection = a[key]; r.Name = "R %s LF%d" % (key, i); a["R"+key] = r
        A[i] = a
        return a
    def result(a, tag):
        an = a["an"]
        an.Solve(True)
        if str(an.Solution.Status) != "Done":
            for m in ExtAPI.Application.Messages: L("MELDUNG %s" % m.DisplayString)
            raise Exception("Loesung fehlgeschlagen: %s %s" % (tag, an.Solution.Status))
        def av(q): return q.Average
        L("%s status=%s smax=%s sR8=%s umax=%s uBJmax=%s uBJ_avg x=%s y=%s z=%s" % (tag, an.Solution.Status, a["s"].Maximum, a["sf"].Maximum, a["u"].Maximum, a["ub"].Maximum, av(a["x"]), av(a["y"]), av(a["z"])))
        for key in ("VL","HL","BJ"):
            try:
                r = a["R"+key]
                if not (key == "BJ" and a["BJ"].Suppressed): L("%s R%s=(%s; %s; %s)" % (tag, key, r.XAxis, r.YAxis, r.ZAxis))
            except: L("%s R%s -" % (tag, key))

    a1 = build(1, Model.Analyses[0])
    mesh.GenerateMesh()
    # 2) Netzstudie an der Verrundung, Lagerung B
    final = 2.0
    for h in (5, 3, 2):
        fs.ElementSize = mm(h); es.ElementSize = mm(h); mesh.GenerateMesh()
        nn, ne = mesh.Nodes, mesh.Elements
        L("MESH 5/%s nodes=%d elements=%d" % (h, nn, ne))
        if nn > 128000 or ne > 128000:
            L("Student-Grenze, uebersprungen"); continue
        result(a1, "NETZ h=%s LF1" % h)
        final = h
    final = max(final, 2.0)
    fs.ElementSize = mm(final); es.ElementSize = mm(final); mesh.GenerateMesh()
    L("ENDNETZ 5/%s nodes=%d elements=%d" % (final, mesh.Nodes, mesh.Elements))
    # 3) je Lastfall eigene Statik und Beulen
    for i in (2,3,4):
        build(i, Model.AddStaticStructuralAnalysis())
    for i in (1,2,3,4):
        try:
            a = A[i]; result(a, "ERGEBNIS LF%d" % i)
            val = export_values(a["s"]); md = a["an"].MeshData
            a["s"].ExportToTextFile(OUT + "\\mises_LF%d.txt" % i)
            kk = 1000.0 if max(abs(n.Z) for n in md.Nodes) < 2.0 else 1.0
            top = sorted([(v, j) for j, v in val.items()], reverse=True)
            for v, j in top[:8]:
                n = md.NodeById(j); L("PEAK LF%d %.1f CAD(%.0f, %.0f, %.0f)" % (i, v, n.X*kk, n.Y*kk, n.Z*kk))
            for key in ("VL","HL"):
                dx, dz = P[key][0], P[key][2]-P["BJ"][2]; ln = math.hypot(dx,dz); dx, dz = dx/ln, dz/ln
                v = []
                for n in md.Nodes:
                    x, z = n.X*kk, n.Z*kk - P["BJ"][2]
                    if n.Id in val and abs(x*dx + z*dz - 0.5*ln) < 5 and abs(x*dz - z*dx) < 25: v.append(val[n.Id])
                if v: L("MITTE LF%d %s mean=%.1f max=%.1f" % (i, key, sum(v)/len(v), max(v)))
        except:
            L(traceback.format_exc())
    for i in (1,2,3,4):
        try:
            bk = Model.AddEigenvalueBucklingAnalysis(); bk.Name = "Beulen LF%d" % i
            bk.InitialConditions[0].PreStressICEnvironment = A[i]["an"]
            r = bk.Solution.AddTotalDeformation(); r.Name = "Beulform LF%d" % i
            bk.Solve(True)
            L("BEULEN LF%d Lastfaktor=%s Status=%s" % (i, r.LoadMultiplier, bk.Solution.Status))
            A[i]["bk"] = r
        except:
            L(traceback.format_exc())
    try:
        for name, F in (("EX",(1000,0,0)), ("EZ",(0,0,1000))):
            an = Model.AddStaticStructuralAnalysis(); an.Name = "Einheit " + name
            for key in ("VL","HL","BJ"):
                d = an.AddRemoteDisplacement(); d.Location = sel(bores[key])
                d.XCoordinate, d.YCoordinate, d.ZCoordinate = mm(P[key][0]), mm(P[key][1]), mm(P[key][2])
                d.Behavior = LoadBehavior.Deformable
                comps = (d.YComponent,) if key == "BJ" else (d.XComponent, d.YComponent, d.ZComponent)
                for c in comps: c.Output.DiscreteValues = [mm(0)]
            rf = an.AddRemoteForce(); rf.Location = sel(bores["BJ"])
            rf.XCoordinate, rf.YCoordinate, rf.ZCoordinate = mm(0), mm(-125), mm(70)
            rf.Behavior = LoadBehavior.Deformable
            rf.DefineBy = LoadDefineBy.Components
            for c, v in zip((rf.XComponent, rf.YComponent, rf.ZComponent), F): c.Output.DiscreteValues = [Quantity("%s [N]" % v)]
            so = an.Solution
            res = []
            for tag, o in (("sx",NormalOrientationType.XAxis), ("sy",NormalOrientationType.YAxis), ("sz",NormalOrientationType.ZAxis)):
                r = so.AddNormalStress(); r.NormalOrientation = o; res.append((tag, r))
            for tag, o in (("sxy",ShearOrientationType.XYPlane), ("syz",ShearOrientationType.YZPlane), ("sxz",ShearOrientationType.XZPlane)):
                r = so.AddShearStress(); r.ShearOrientation = o; res.append((tag, r))
            an.Solve(True)
            L("UNIT %s status=%s" % (name, so.Status))
            for tag, r in res:
                r.ExportToTextFile(OUT + "\\unit_%s_%s.txt" % (name, tag))
                L("UNIT %s %s min=%s max=%s" % (name, tag, r.Minimum, r.Maximum))
            md = an.MeshData
            f = open(OUT + r"\nodes.txt", "w")
            for n in md.Nodes: f.write("%d %.3f %.3f %.3f\n" % (n.Id, n.X, n.Y, n.Z))
            f.close()
    except:
        L(traceback.format_exc())
    bild(Model.Mesh, "v4_7_netz")
    for i in (1,3):
        bild(A[i]["s"], "v4_7_mises_LF%d" % i)
    bild(A[1]["u"], "v4_7_verformung_LF1")
    for i in (1,2):
        if "bk" in A[i]: bild(A[i]["bk"], "v4_7_beulform_LF%d" % i)
    bild(A[3]["u"], "v4_7_verformung_LF3")
    L("ENDE")
except:
    L(traceback.format_exc())
