import math, traceback, codecs
import System
import os
OUT = os.path.join(os.environ.get("QUERLENKER_DIR", r"C:\Querlenker"), r"03_Ansys\v3_1_netz_lf5")
def L(s):
    f = codecs.open(OUT + r"\netz_log.txt", "a", "utf-8")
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
F = {1:(-7617,134,-3206), 2:(558,-280,6730), 3:(-8048,235,-5652), 4:(-6607,-125,3002),
     5:(4087,11,-255),     # LF5 Rueckwaertsbremsen 1,0 g
     6:(9813,111,-2663)}   # LF6 Kantenstoss rueckwaerts (LF3 mit Fx nach vorn)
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
def bild(obj, name, view=ViewOrientationType.Iso):
    try:
        obj.Activate()
        Graphics.Camera.SetSpecificViewOrientation(view)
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
    rp = {}
    for key in ("BJ","VL","HL"):
        r = Model.AddRemotePoint(); r.Name = "RP " + key; r.Location = sel(bores[key])
        r.XCoordinate, r.YCoordinate, r.ZCoordinate = mm(P[key][0]), mm(P[key][1]), mm(P[key][2])
        r.Behavior = LoadBehavior.Deformable
        rp[key] = r
    mesh = Model.Mesh
    mesh.ElementSize = mm(5)
    fs = mesh.AddSizing(); fs.Location = sel(filids); fs.ElementSize = mm(2)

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

    ans = {1: build(1, Model.Analyses[0])}
    for i in (3,5,6): ans[i] = build(i, Model.AddStaticStructuralAnalysis())
    mesh.GenerateMesh()
    L("GRUNDNETZ 5/2 nodes=%d elements=%d" % (mesh.Nodes, mesh.Elements))
    bild(Model.Geometry, "v31_cad_oben", ViewOrientationType.Top)
    # 1) Alle vier Faelle auf dem Grundnetz, Beulen fuer die neuen Faelle (LF1 zur Kontrolle)
    for i in (1,3,5,6):
        a = ans[i]; result(a, "ERGEBNIS LF%d" % i)
        val = export_values(a["s"]); md = a["an"].MeshData
        kk = 1000.0 if max(abs(n.Z) for n in md.Nodes) < 2.0 else 1.0
        for v, j in sorted([(v, j) for j, v in val.items()], reverse=True)[:3]:
            n = md.NodeById(j); L("PEAK LF%d %.1f CAD(%.1f, %.1f, %.1f)" % (i, v, n.X*kk, n.Y*kk, n.Z*kk))
    bild(ans[1]["s"], "v31_mises_LF1_oben", ViewOrientationType.Top)
    bild(ans[5]["s"], "v31_mises_LF5")
    bild(ans[6]["s"], "v31_mises_LF6")
    for i in (1,5,6):
        try:
            bk = Model.AddEigenvalueBucklingAnalysis(); bk.Name = "Beulen LF%d" % i
            bk.InitialConditions[0].PreStressICEnvironment = ans[i]["an"]
            r = bk.Solution.AddTotalDeformation(); r.Name = "Beulform LF%d" % i
            bk.Solve(True)
            L("BEULEN LF%d Lastfaktor=%s Status=%s" % (i, r.LoadMultiplier, bk.Solution.Status))
        except:
            L(traceback.format_exc())
    # 2) Lokale Netzverfeinerung mit Einflusskugeln an den Spitzen
    PTS = [("HL_A", (-200.0,-157.0,410.0)), ("HL_B", (-200.0,-121.5,411.0)), ("NABE", (20.0,-110.0,89.0)), ("VL", (49.0,-156.0,408.0))]
    RK = 4.0
    bs = sel([body.GetGeoBody().Id])
    cs_all = Model.CoordinateSystems
    if cs_all is None: cs_all = Model.AddCoordinateSystems()
    sph = []
    for name, p in PTS:
        cs = cs_all.AddCoordinateSystem(); cs.Name = "K " + name
        cs.SetOriginLocation(mm(p[0]), mm(p[1]), mm(p[2]))
        sz = mesh.AddSizing(); sz.Name = "Kugel " + name; sz.Location = bs
        sz.Type = SizingType.SphereOfInfluence
        sz.SphereCenter = cs; sz.SphereRadius = mm(RK); sz.ElementSize = mm(2)
        sph.append(sz)
    for h in (2.0, 1.5, 1.0, 0.7, 0.5):
        for sz in sph: sz.ElementSize = mm(h)
        mesh.GenerateMesh()
        L("h=%s nodes=%d elements=%d" % (h, mesh.Nodes, mesh.Elements))
        if mesh.Nodes > 128000 or mesh.Elements > 128000:
            L("Student-Grenze"); break
        for i in (1,3,5,6):
            a = ans[i]; a["an"].Solve(True)
            val = export_values(a["s"]); md = a["an"].MeshData
            kk = 1000.0 if max(abs(n.Z) for n in md.Nodes) < 2.0 else 1.0
            co = {}
            for n in md.Nodes: co[n.Id] = (n.X*kk, n.Y*kk, n.Z*kk)
            gv, gj = max((v, j) for j, v in val.items())
            q = co[gj]
            L("h=%s LF%d status=%s global=%.1f @(%.1f, %.1f, %.1f) uBJ=%s" % (h, i, a["an"].Solution.Status, gv, q[0], q[1], q[2], a["ub"].Maximum))
            for name, p in PTS:
                nah = []
                for j, v in val.items():
                    q = co[j]
                    if (q[0]-p[0])**2 + (q[1]-p[1])**2 + (q[2]-p[2])**2 <= 16.0: nah.append((v, q))
                if nah:
                    v, q = max(nah)
                    L("PUNKT h=%s LF%d %s max=%.1f @(%.2f, %.2f, %.2f) n=%d" % (h, i, name, v, q[0], q[1], q[2], len(nah)))
    L("ENDE")
except:
    L(traceback.format_exc())
