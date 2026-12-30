import math, traceback
import os
OUT = os.path.join(os.environ.get("QUERLENKER_DIR", r"C:\Querlenker"), r"03_Ansys\topo")
def L(s):
    f = open(OUT + r"\topo_log.txt", "a"); f.write(str(s) + "\n"); f.close()
mm = lambda v: Quantity("%s [mm]" % v)
F = [(-7617,134,-3206), (558,-280,6730), (-8048,235,-5652), (-6607,-125,3002)]
P = {"BJ":(0,-125,70), "VL":(60,-140,430), "HL":(-230,-140,430)}
def sel(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities); s.Ids = ids
    return s
try:
    ExtAPI.Application.ActiveUnitSystem = MechanicalUnitSystem.StandardNMM
    body = Model.Geometry.GetChildren(DataModelObjectCategory.Body, True)[0]
    body.Material = "AW6082T6"
    cyl = [f for f in body.GetGeoBody().Faces if f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfaceCylinder]
    k = 1000.0 if max([f.Radius for f in cyl]) < 1.0 else 1.0
    def pick(r, key):
        x, y, z = P[key]
        ids = [f.Id for f in cyl if abs(f.Radius*k - r) < 0.2 and math.hypot(f.Centroid[0]*k - x, f.Centroid[2]*k - z) < 45]
        L("pick %s %s" % (key, ids))
        return ids
    bores = {"BJ": pick(19,"BJ"), "VL": pick(20,"VL"), "HL": pick(20,"HL")}
    rp = {}
    for key in ("BJ","VL","HL"):
        r = Model.AddRemotePoint(); r.Name = "RP " + key; r.Location = sel(bores[key])
        r.XCoordinate, r.YCoordinate, r.ZCoordinate = mm(P[key][0]), mm(P[key][1]), mm(P[key][2])
        r.Behavior = LoadBehavior.Deformable
        rp[key] = r
    mesh = Model.Mesh
    mesh.ElementSize = mm(7)
    mesh.GenerateMesh()
    L("MESH nodes=%d elements=%d" % (mesh.Nodes, mesh.Elements))
    an = Model.Analyses[0]; an.Name = "Statik LF1-LF4"
    st = an.AnalysisSettings
    st.NumberOfSteps = 4
    for key in ("VL","HL","BJ"):
        d = an.AddRemoteDisplacement(); d.Name = "Lager " + key; d.Location = rp[key]
        comps = (d.YComponent,) if key == "BJ" else (d.XComponent, d.YComponent, d.ZComponent)
        for c in comps: c.Output.DiscreteValues = [mm(0)]
    rf = an.AddRemoteForce(); rf.Name = "Kraft LF1-4"; rf.Location = rp["BJ"]
    rf.DefineBy = LoadDefineBy.Components
    for i, c in enumerate((rf.XComponent, rf.YComponent, rf.ZComponent)):
        c.Inputs[0].DiscreteValues = [Quantity("%d [s]" % t) for t in range(5)]
        c.Output.DiscreteValues = [Quantity("0 [N]")] + [Quantity("%s [N]" % F[j][i]) for j in range(4)]
    so = an.Solution
    ub = so.AddTotalDeformation(); ub.Location = sel(bores["BJ"]); ub.Name = "u BJ"
    seq = so.AddEquivalentStress()
    an.Solve(True)
    L("Statik status=%s" % so.Status)
    for t in (1,2,3,4):
        ub.DisplayTime = Quantity("%d [s]" % t); seq.DisplayTime = Quantity("%d [s]" % t)
        so.EvaluateAllResults()
        L("LF%d uBJmax=%s smax=%s" % (t, ub.Maximum, seq.Maximum))
    topo = Model.AddTopologyOptimizationAnalysis()
    topo.TransferDataFrom(an)
    L("Topo angelegt")
    for i, c in enumerate(topo.Children):
        L("child %d %s | %s" % (i, c.Name, c.GetType().Name))
    for c in topo.Children:
        t = c.GetType().Name
        if "Objective" in t or "Constraint" in t or "Region" in t:
            L("--- %s: %s" % (t, [a for a in dir(c) if not a.startswith("_")]))
            try:
                for p in c.VisibleProperties: L("   prop %s = %s" % (p.Caption, p.DisplayText))
            except: L("   keine VisibleProperties")
    L("ENDE1")
except:
    L(traceback.format_exc())
