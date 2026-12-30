import traceback
import os
OUT = os.path.join(os.environ.get("QUERLENKER_DIR", r"C:\Querlenker"), r"03_Ansys\v3_1")
def L(s):
    f = open(OUT + r"\netz2_log.txt", "a"); f.write(str(s) + "\n"); f.close()
try:
    ExtAPI.Application.ActiveUnitSystem = MechanicalUnitSystem.StandardNMM
    mesh = Model.Mesh
    fs = [c for c in mesh.Children if c.GetType().Name == "Sizing"][0]
    an = Model.Analyses[0]
    res = {c.Name: c for c in an.Solution.Children}
    for h in (1.5, 1.0, 0.7):
        fs.ElementSize = Quantity("%s [mm]" % h); mesh.GenerateMesh()
        L("h=%s nodes=%d elements=%d" % (h, mesh.Nodes, mesh.Elements))
        if mesh.Nodes > 128000 or mesh.Elements > 128000:
            L("Student-Grenze"); break
        an.Solve(True)
        L("h=%s smax=%s uBJ=%s" % (h, res["Mises LF1"].Maximum, res["u BJ LF1"].Maximum))
    L("ENDE")
except:
    L(traceback.format_exc())
