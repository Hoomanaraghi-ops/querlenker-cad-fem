Attribute VB_Name = "Querlenker_Radien_v33"
Option Explicit
' Querlenker v3.3 = v3.1 (STEP) + Verrundungen an den scharfen Innenkanten
' (nur Nabe/Schenkel beidseitig). Nur neue Dateien, nichts ueberschreiben.
Const ORDNER As String = "C:\Querlenker\02_SolidWorks\"
Const DICHTE As Double = 2700

Dim swApp As SldWorks.SldWorks
Dim part As SldWorks.ModelDoc2

Private Sub Protokoll(s As String)
    Dim f As Integer
    f = FreeFile
    Open ORDNER & "v3_3\radien_log.txt" For Append As #f
    Print #f, Format(Now, "hh:nn:ss") & "  " & s
    Close #f
End Sub

' Kante, die dem Punkt [mm] am naechsten liegt
Private Function Kante(x As Double, y As Double, z As Double, ByRef abstand As Double) As SldWorks.Edge
    Dim bd As Variant, body As SldWorks.Body2, ed As Variant, e As SldWorks.Edge
    Dim p As Variant, i As Long, d As Double
    bd = part.GetBodies2(swSolidBody, True)
    Set body = bd(0)
    ed = body.GetEdges
    abstand = 1E+30
    For i = LBound(ed) To UBound(ed)
        Set e = ed(i)
        p = e.GetClosestPointOn(x / 1000#, y / 1000#, z / 1000#)
        d = Sqr((p(0) * 1000# - x) ^ 2 + (p(1) * 1000# - y) ^ 2 + (p(2) * 1000# - z) ^ 2)
        If d < abstand Then abstand = d: Set Kante = e
    Next i
End Function

Private Sub Runden(bez As String, x As Double, y As Double, z As Double)
    Dim e As SldWorks.Edge, d As Double, sd As SldWorks.SelectData
    Dim fd As Object, ft As SldWorks.Feature, r As Variant
    For Each r In Array(5#, 4#, 3#, 2#)
        Set e = Kante(x, y, z, d)
        If d > 0.5 Then Protokoll bez & ": keine Kante am Punkt, Abstand " & Format(d, "0.00"): Exit Sub
        part.ClearSelection2 True
        Set sd = part.SelectionManager.CreateSelectData
        sd.Mark = 1
        e.Select4 False, sd
        Set fd = part.FeatureManager.CreateDefinition(swFmFillet)
        fd.Initialize swFeatureFilletType_Simple
        fd.DefaultRadius = CDbl(r) / 1000#
        Set ft = part.FeatureManager.CreateFeature(fd)
        If Not ft Is Nothing Then Protokoll "ok: " & bez & " R" & r: Exit Sub
        Protokoll bez & ": R" & r & " fehlgeschlagen"
    Next r
End Sub

Public Sub main()
    On Error GoTo EH
    Dim er As Long, wa As Long, mp As SldWorks.MassProperty, bd As Variant
    If Dir(ORDNER & "v3_3\Querlenker_v3_3.STEP") <> "" Then MsgBox "v3_3 existiert schon": Exit Sub
    Set swApp = Application.SldWorks
    Protokoll "Start v3.3"
    Set part = swApp.LoadFile4(ORDNER & "Querlenker_v3_1.STEP", "r", Nothing, er)
    If part Is Nothing Then Protokoll "STEP nicht geladen, Fehler " & er: Exit Sub
    Set mp = part.Extension.CreateMassProperty
    Protokoll "vorher: Masse = " & Format(mp.Volume * DICHTE, "0.0000") & " kg"
    Runden "Nabe Seite A", 20.35, -125, 89.18
    Runden "Nabe Seite B", -26.3, -125, 79.6
    part.ForceRebuild3 False
    Set mp = part.Extension.CreateMassProperty
    bd = part.GetBodies2(swSolidBody, True)
    Protokoll "nachher: Masse = " & Format(mp.Volume * DICHTE, "0.0000") & " kg, Koerper = " & (UBound(bd) + 1)
    part.Extension.SaveAs ORDNER & "v3_3\Querlenker_v3_3.SLDPRT", 0, 1, Nothing, er, wa
    Protokoll "SLDPRT gespeichert, Fehlercode " & er
    part.Extension.SaveAs ORDNER & "v3_3\Querlenker_v3_3.STEP", 0, 1, Nothing, er, wa
    Protokoll "STEP exportiert, Fehlercode " & er
    Protokoll "Fertig"
    Exit Sub
EH:
    Protokoll "Abbruch: " & Err.Description & " (Nr " & Err.Number & ")"
End Sub
