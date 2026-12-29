Attribute VB_Name = "Querlenker_Modell32"
Option Explicit
'=====================================================================
' Vorderer unterer Querlenker (Dreieckslenker), parametrisch per Makro
' Lastenheft: Abschnitt 3 (Anschlusspunkte, Bauraum) und 7 (Parameterliste)
' Koordinaten in mm, Fahrzeugsystem relativ zur Radmitte WC:
'   x nach vorn, y nach aussen, z nach oben.
' SolidWorks-Modell: X = x, Y = z, Z = -y  (Draufsicht = Ebene von oben)
' MODELL v3.1: Nabenachse wird nach dem Bau gemessen und auf y = BJ_Y korrigiert.
' MODELL v2 (Annahme A15): Schenkel liegen geneigt zwischen BJ (z=-125) und
' den Buchsenachsen (z=-140). Die Schenkel werden direkt auf einer Winkelebene
' (Mittelebene, Neigung um die Weltachse X durch BJ) skizziert und symmetrisch
' extrudiert. Lageraugen Durchm. 52 (Bohrung 40), damit die Huellkontur z >= -166
' eingehalten wird. Verrundung R8 am Uebergang Schenkel -> Auge (Kantenauswahl).
'=====================================================================

' ---- Parameter [mm] ----
Const BJ_X As Double = 0
Const BJ_Y As Double = -70
Const BJ_Z As Double = -125
Const VL_X As Double = 60
Const VL_Y As Double = -430
Const VL_Z As Double = -140
Const HL_X As Double = -230
Const HL_Y As Double = -430
Const HL_Z As Double = -140

Const PROFIL_B As Double = 34      ' Flanschbreite (v2, v1: 28)
Const PROFIL_H As Double = 34      ' Profilhoehe (v1: 30)
Const PROFIL_T As Double = 5       ' Flansch- und Stegdicke (v1: 5)
Const ZC As Double = -125          ' Mittelhoehe der Schenkel beim Bau (= BJ-Hoehe), danach Neigung
Const FILLET_R As Double = 8       ' Verrundung Schenkel/Auge

Const VL_DI As Double = 40         ' Bohrung Buchse vorn (v1: 44)
Const VL_DA As Double = 52         ' Aussendurchmesser Auge vorn
Const VL_L As Double = 55          ' Laenge Auge vorn (Achse x)
Const HL_DI As Double = 40
Const HL_DA As Double = 52
Const HL_L As Double = 60
Const BJ_DI As Double = 38         ' Sitz Traggelenk
Const BJ_DA As Double = 56
Const BJ_L As Double = 30          ' Laenge Nabe (Achse z)

Const POCKET_START As Double = 60  ' Taschenbeginn ab BJ entlang Schenkel
Const POCKET_ENDE As Double = 36   ' Tasche endet so weit vor der Buchsenachse

Const DICHTE As Double = 2700      ' kg/m3, EN AW-6082 T6
Const AUSGABE As String = "C:\Querlenker\02_SolidWorks\"

Dim swApp As SldWorks.SldWorks
Dim part As SldWorks.ModelDoc2
Dim swMath As SldWorks.MathUtility
Dim pl(1 To 3) As SldWorks.Feature   ' 1 Front, 2 Top, 3 Right
Dim logNr As Long
Dim tp As SldWorks.Feature      ' geneigte Mittelebene der Schenkel
Dim tanA As Double

Private Function mm(v As Double) As Double
    mm = v / 1000#
End Function

Private Sub Protokoll(s As String)
    Dim f As Integer
    f = FreeFile
    Open AUSGABE & "makro_log.txt" For Append As #f
    Print #f, Format(Now, "hh:nn:ss") & "  " & s
    Close #f
End Sub

Private Sub Fehler(msg As String)
    Protokoll "FEHLER: " & msg
    Err.Raise vbObjectError + 1, , msg
End Sub

' MathPoint mit typisiertem Double-Array (Variant-Arrays liefern hier stillschweigend Nullen)
Private Function MP(X As Double, Y As Double, Z As Double) As SldWorks.MathPoint
    Dim a(0 To 2) As Double
    a(0) = X: a(1) = Y: a(2) = Z
    Set MP = swMath.CreatePoint(a)
End Function

' Abstand [m] eines Weltpunkts von der Ebene f, gemessen entlang der Skizzen-Normalen
Private Function ZImSkizzenraum(f As SldWorks.Feature, X As Double, Y As Double, Z As Double) As Double
    Dim sk As SldWorks.Sketch, p As SldWorks.MathPoint, d As Variant
    part.ClearSelection2 True
    f.Select2 False, 0
    part.SketchManager.InsertSketch True
    Set sk = part.SketchManager.ActiveSketch
    If sk Is Nothing Then Fehler "Testskizze nicht moeglich"
    Set p = MP(X, Y, Z)
    Set p = p.MultiplyTransform(sk.ModelToSketchTransform)
    d = p.ArrayData
    ZImSkizzenraum = d(2)
    part.SketchManager.InsertSketch True
    part.ClearSelection2 True
End Function

' Die ersten drei RefPlane-Features sind die Standardebenen. Sortierung nach der echten Normalen:
' pl(1) Normale Z (Vorne), pl(2) Normale Y (Oben), pl(3) Normale X (Rechts)
Private Sub FindePlanes()
    Dim f As SldWorks.Feature, n As Long, tmp(1 To 3) As SldWorks.Feature
    Dim i As Long, slot As Long, zx As Double, zy As Double, zz As Double
    Set f = part.FirstFeature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "RefPlane" Then
            n = n + 1
            If n <= 3 Then Set tmp(n) = f
            If n = 3 Then Exit Do
        End If
        Set f = f.GetNextFeature
    Loop
    If n < 3 Then Fehler "Standardebenen nicht gefunden"
    For i = 1 To 3
        zx = ZImSkizzenraum(tmp(i), 1, 0, 0)
        zy = ZImSkizzenraum(tmp(i), 0, 1, 0)
        zz = ZImSkizzenraum(tmp(i), 0, 0, 1)
        Protokoll "Plane " & i & " '" & tmp(i).Name & "' z(X/Y/Z)=" & Format(zx, "0.00") & "/" & Format(zy, "0.00") & "/" & Format(zz, "0.00")
        slot = 0
        If Abs(zz) > 0.9 Then slot = 1
        If Abs(zy) > 0.9 Then slot = 2
        If Abs(zx) > 0.9 Then slot = 3
        If slot = 0 Then Fehler "Normale der Standardebene " & i & " unklar"
        Set pl(slot) = tmp(i)
    Next i
End Sub

' Offsetebene: Abstand 'wert' [m] vom Ursprung entlang der Weltachse der Basisebene
' (basis 2 = Welt-Y, basis 3 = Welt-X). Pruefung: Weltpunkt auf der Ebene muss Skizzen-z = 0 haben.
Private Function Ebene(basis As Long, wert As Double) As SldWorks.Feature
    Dim ft As SldWorks.Feature, k As Long, arg As Double, dz As Double
    For k = 1 To 2
        part.ClearSelection2 True
        pl(basis).Select2 False, 0
        arg = Abs(wert)
        If k = 1 Then
            Set ft = part.FeatureManager.InsertRefPlane(8, arg, 0, 0, 0, 0)
        Else
            Set ft = part.FeatureManager.InsertRefPlane(264, arg, 0, 0, 0, 0)   ' Abstand mit Flip (8 + 256, wie im Makrorecorder)
        End If
        If ft Is Nothing Then Fehler "Offsetebene fehlgeschlagen"
        part.ForceRebuild3 False
        If basis = 2 Then dz = ZImSkizzenraum(ft, 0, wert, 0) Else dz = ZImSkizzenraum(ft, wert, 0, 0)
        Protokoll "Ebene Versuch " & k & ": basis=" & basis & " wert=" & wert & " arg=" & arg & " dz=" & dz
        If Abs(dz) < 0.00001 Then
            Set Ebene = ft
            part.ClearSelection2 True
            Exit Function
        End If
        part.ClearSelection2 True
        ft.Select2 False, 0
        part.Extension.DeleteSelection2 0
    Next k
    Fehler "Ebene liegt nicht bei " & wert
End Function

Private Function StartSkizze(eb As SldWorks.Feature) As SldWorks.Sketch
    part.ClearSelection2 True
    eb.Select2 False, 0
    part.SketchManager.InsertSketch True
    Set StartSkizze = part.SketchManager.ActiveSketch
End Function

Private Sub NachSkizze(sk As SldWorks.Sketch, X As Double, Y As Double, Z As Double, ByRef u As Double, ByRef v As Double)
    Dim p As SldWorks.MathPoint, d As Variant
    Set p = MP(X, Y, Z)
    Set p = p.MultiplyTransform(sk.ModelToSketchTransform)
    d = p.ArrayData
    u = d(0): v = d(1)
End Sub

' Polygon in der Draufsicht (Fahrzeug x,y in mm) auf Skizzenebene bei Hoehe zp [mm]
Private Sub Polygon(sk As SldWorks.Sketch, px() As Double, py() As Double, zp As Double)
    Dim i As Long, j As Long, u1 As Double, v1 As Double, u2 As Double, v2 As Double
    For i = 0 To 3
        j = (i + 1) Mod 4
        NachSkizze sk, mm(px(i)), mm(zp), -mm(py(i)), u1, v1
        NachSkizze sk, mm(px(j)), mm(zp), -mm(py(j)), u2, v2
        part.SketchManager.CreateLine u1, v1, 0, u2, v2, 0
    Next i
End Sub

' Rechteck laengs Strecke (x0,y0)->(x1,y1), seitlich von l1 bis l2, laengs von s1 bis s2
Private Sub StreifenPunkte(x0 As Double, y0 As Double, x1 As Double, y1 As Double, _
        s1 As Double, s2 As Double, l1 As Double, l2 As Double, px() As Double, py() As Double)
    Dim dx As Double, dy As Double, L As Double, nx As Double, ny As Double
    dx = x1 - x0: dy = y1 - y0
    L = Sqr(dx * dx + dy * dy)
    dx = dx / L: dy = dy / L
    nx = -dy: ny = dx
    px(0) = x0 + dx * s1 + nx * l1: py(0) = y0 + dy * s1 + ny * l1
    px(1) = x0 + dx * s2 + nx * l1: py(1) = y0 + dy * s2 + ny * l1
    px(2) = x0 + dx * s2 + nx * l2: py(2) = y0 + dy * s2 + ny * l2
    px(3) = x0 + dx * s1 + nx * l2: py(3) = y0 + dy * s1 + ny * l2
End Sub

Private Function Laenge(x0 As Double, y0 As Double, x1 As Double, y1 As Double) As Double
    Laenge = Sqr((x1 - x0) ^ 2 + (y1 - y0) ^ 2)
End Function

Private Sub Aufbau(tiefe As Double, mitte As Boolean, schnitt As Boolean, bez As String)
    Dim sf As SldWorks.Feature, ft As SldWorks.Feature, t1 As Long
    part.SketchManager.InsertSketch True    ' Skizze verlassen
    Set sf = part.FeatureByPositionReverse(0)
    part.ClearSelection2 True
    sf.Select2 False, 0
    If mitte Then t1 = 6 Else t1 = 0
    If schnitt Then
        Set ft = part.FeatureManager.FeatureCut3(True, False, True, t1, 0, tiefe, 0, False, False, False, False, 0, 0, False, False, False, False, False, True, True, False, False, False, 0, 0, False)
    Else
        Set ft = part.FeatureManager.FeatureExtrusion2(True, False, False, t1, 0, tiefe, 0, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 0, 0, False)
    End If
    If ft Is Nothing Then Fehler "Feature fehlgeschlagen: " & bez
    Protokoll "ok: " & bez
End Sub

' Zylinder / Bohrung mit Achse in x (Auge) auf Ebene bei x=ex
Private Sub AugeX(ex As Double, ez As Double, ey As Double, durchm As Double, lang As Double, schnitt As Boolean, bez As String)
    Dim e As SldWorks.Feature, sk As SldWorks.Sketch, u As Double, v As Double
    Set e = Ebene(3, mm(ex))
    Set sk = StartSkizze(e)
    NachSkizze sk, mm(ex), mm(ez), -mm(ey), u, v
    part.SketchManager.CreateCircleByRadius u, v, 0, mm(durchm) / 2
    Aufbau mm(lang), True, schnitt, bez
End Sub

Private Sub MittelEbene(winkel As Double)
    Dim e As SldWorks.Feature, sk As SldWorks.Sketch, seg As SldWorks.SketchSegment
    Dim u1 As Double, v1 As Double, u2 As Double, v2 As Double
    Dim sd As SldWorks.SelectData, ft As SldWorks.Feature, c2 As Variant, w As Variant, ordn As Long
    Dim d2 As Double, d3 As Double, segs As Variant
    On Error GoTo WE
    Set e = Ebene(2, mm(ZC))
    Set sk = StartSkizze(e)
    NachSkizze sk, 0, mm(ZC), -mm(BJ_Y), u1, v1
    NachSkizze sk, 0.1, mm(ZC), -mm(BJ_Y), u2, v2
    Set seg = part.SketchManager.CreateLine(u1, v1, 0, u2, v2, 0)
    part.SketchManager.InsertSketch True
    Protokoll "Achsenlinie erstellt: " & Not (seg Is Nothing)
    Set sd = part.SelectionManager.CreateSelectData
    For ordn = 1 To 2
      For Each c2 In Array(2, 4, 1, 8)
        For Each w In Array(winkel, -winkel)
            part.ClearSelection2 True
            Set sk = Nothing
            Dim f As SldWorks.Feature
            Set f = part.FeatureByPositionReverse(0)
            ' Skizzenfeature der Achslinie suchen (letztes Skizzenfeature)
            Dim g As SldWorks.Feature
            Set g = part.FirstFeature
            Do While Not g Is Nothing
                If g.GetTypeName2 = "ProfileFeature" Then Set f = g
                Set g = g.GetNextFeature
            Loop
            Set sk = f.GetSpecificFeature2
            segs = sk.GetSketchSegments
            sd.Mark = IIf(ordn = 1, 1, 0)
            segs(0).Select4 False, sd
            If ordn = 1 Then e.Select2 True, 0 Else e.Select2 True, 1
            Set ft = Nothing
            Err.Clear
            On Error Resume Next
            Set ft = part.FeatureManager.InsertRefPlane(16, CDbl(w), CLng(c2), 0, 0, 0)
            Protokoll "WinkelEbene ordn=" & ordn & " c2=" & c2 & " w=" & Format(CDbl(w), "0.0000") & " ft=" & Not (ft Is Nothing) & " Err=" & Err.Number
            On Error GoTo WE
            If Not ft Is Nothing Then
                part.ForceRebuild3 False
                d2 = ZImSkizzenraum(ft, 0.1, mm(ZC), -mm(BJ_Y))
                d3 = ZImSkizzenraum(ft, 0, mm(VL_Z), -mm(VL_Y))
                Protokoll "   dz(P2)=" & Format(d2, "0.000000") & " dz(P3 am Auge)=" & Format(d3, "0.000000")
                If Abs(d2) < 0.00001 And Abs(d3) < 0.00001 Then
                    Protokoll "   --> Mittelebene ok: ordn=" & ordn & " c2=" & c2 & " w=" & CDbl(w)
                    Set tp = ft
                    part.ClearSelection2 True
                    Exit Sub
                End If
                part.ClearSelection2 True
                ft.Select2 False, 0
                part.Extension.DeleteSelection2 0
            End If
        Next w
      Next c2
    Next ordn
    Fehler "Winkelebene nicht erzeugt"
    Exit Sub
WE:
    Protokoll "FEHLER Mittelebene: " & Err.Description
    Err.Raise vbObjectError + 1, , "Mittelebene"
End Sub


' Polygon auf der geneigten Mittelebene: Weltpunkt (x, z(y), -y) mit z(y) = ZC + (y - BJ_Y) * tanA
Private Sub PolygonT(sk As SldWorks.Sketch, px() As Double, py() As Double)
    Dim i As Long, j As Long, u1 As Double, v1 As Double, u2 As Double, v2 As Double
    Dim zi As Double, zj As Double
    For i = 0 To 3
        j = (i + 1) Mod 4
        zi = ZC + (py(i) - BJ_Y) * tanA
        zj = ZC + (py(j) - BJ_Y) * tanA
        NachSkizze sk, mm(px(i)), mm(zi), -mm(py(i)), u1, v1
        NachSkizze sk, mm(px(j)), mm(zj), -mm(py(j)), u2, v2
        part.SketchManager.CreateLine u1, v1, 0, u2, v2, 0
    Next i
End Sub

' Verrundung der Kanten Schenkel/Zylinder (aussen) der beiden Lageraugen
Private Sub VerrundeAugen()
    Dim bd As Variant, body As SldWorks.Body2, fc As Variant, f As SldWorks.Face2
    Dim ed As Variant, e As SldWorks.Edge, adj As Variant, o As SldWorks.Face2
    Dim sf As SldWorks.Surface, cp As Variant, n As Long, i As Long, j As Long
    Dim sd As SldWorks.SelectData, rr As Variant, ft As SldWorks.Feature
    Dim fd As Object, nrm As Variant, id1 As Long
    On Error GoTo FE
    bd = part.GetBodies2(swSolidBody, True)
    Set body = bd(0)
    Set sd = part.SelectionManager.CreateSelectData
    sd.Mark = 1
    part.ClearSelection2 True
    fc = body.GetFaces
    For i = LBound(fc) To UBound(fc)
        Set f = fc(i)
        Set sf = f.GetSurface
        If sf.IsCylinder Then
            cp = sf.CylinderParams
            If Abs(cp(6) - mm(VL_DA) / 2) < 0.00005 And Abs(cp(3)) > 0.99 Then
                id1 = f.GetFaceId
                ed = f.GetEdges
                For j = LBound(ed) To UBound(ed)
                    Set e = ed(j)
                    adj = e.GetTwoAdjacentFaces2
                    If Not IsEmpty(adj) Then
                        If adj(0).GetFaceId = id1 Then Set o = adj(1) Else Set o = adj(0)
                        If o.GetSurface.IsPlane Then
                            nrm = o.Normal
                            If Abs(nrm(0)) < 0.99 Then
                                e.Select4 True, sd
                                n = n + 1
                            End If
                        End If
                    End If
                Next j
            End If
        End If
    Next i
    Protokoll "Verrundung: " & n & " Kanten gewaehlt"
    If n = 0 Then Protokoll "FEHLER: keine Kanten fuer Verrundung gefunden": Exit Sub
    Dim r As Variant
    For Each r In Array(FILLET_R, 6#, 4#)
        Set fd = part.FeatureManager.CreateDefinition(swFmFillet)
        fd.Initialize swFeatureFilletType_Simple
        fd.DefaultRadius = mm(CDbl(r))
        Set ft = part.FeatureManager.CreateFeature(fd)
        If Not ft Is Nothing Then
            Protokoll "ok: Verrundung R" & r & " an " & n & " Kanten"
            Exit Sub
        End If
        Protokoll "Verrundung R" & r & " fehlgeschlagen"
    Next r
    Exit Sub
FE:
    Protokoll "FEHLER Verrundung: " & Err.Description
End Sub


' Achsenlage y [mm, Fahrzeug] des senkrechten Zylinders mit Durchmesser durchm; 1E9 wenn nicht gefunden
Private Function MesseAchseY(durchm As Double) As Double
    Dim bd As Variant, body As SldWorks.Body2, fc As Variant, f As SldWorks.Face2
    Dim sf As SldWorks.Surface, cp As Variant, i As Long
    MesseAchseY = 1000000000#
    bd = part.GetBodies2(swSolidBody, True)
    Set body = bd(0)
    fc = body.GetFaces
    For i = LBound(fc) To UBound(fc)
        Set f = fc(i)
        Set sf = f.GetSurface
        If sf.IsCylinder Then
            cp = sf.CylinderParams
            If Abs(cp(6) - mm(durchm) / 2) < 0.00005 And Abs(cp(4)) > 0.99 Then
                MesseAchseY = -cp(2) * 1000#
                Protokoll "   Messung Zylinder D=" & durchm & ": Achse x=" & Format(cp(0) * 1000#, "0.000") & " y=" & Format(-cp(2) * 1000#, "0.000")
                Exit Function
            End If
        End If
    Next i
End Function

Private Sub LogKreisMitte(sk As SldWorks.Sketch, u As Double, v As Double)
    Dim segs As Variant, arc As SldWorks.SketchArc, sp As SldWorks.SketchPoint
    On Error Resume Next
    segs = sk.GetSketchSegments
    Set arc = segs(0)
    Set sp = arc.GetCenterPoint2
    Protokoll "   Kreis Soll u/v=" & Format(u * 1000#, "0.000") & "/" & Format(v * 1000#, "0.000") & "  Ist=" & Format(sp.X * 1000#, "0.000") & "/" & Format(sp.Y * 1000#, "0.000")
End Sub

' Senkrechter Zylinder (Nabe bzw. Bohrung) auf Offsetebene zE; die Achsenlage wird nach dem Bau gemessen
' und bei Abweichung durch Neuaufbau mit versetzter Skizze korrigiert.
Private Sub NabeZylinder(zE As Double, durchm As Double, lang As Double, schnitt As Boolean, bez As String)
    Dim e As SldWorks.Feature, sk As SldWorks.Sketch, u As Double, v As Double
    Dim dy As Double, k As Long, yM As Double, ft As SldWorks.Feature
    Set e = Ebene(2, mm(zE))
    dy = 0
    For k = 1 To 3
        Set sk = StartSkizze(e)
        NachSkizze sk, mm(BJ_X), mm(zE), -mm(BJ_Y + dy), u, v
        part.SketchManager.AddToDB = True      ' ohne Fangen/Inferenz (Raster-Snap verschob den Mittelpunkt um 0,708 mm)
        part.SketchManager.CreateCircleByRadius u, v, 0, mm(durchm) / 2
        part.SketchManager.AddToDB = False
        LogKreisMitte sk, u, v
        Aufbau mm(lang), False, schnitt, bez & " (Versuch " & k & ", dy=" & Format(dy, "0.000") & ")"
        part.ForceRebuild3 False
        yM = MesseAchseY(durchm)
        If yM > 100000000# Then Protokoll "WARNUNG: Zylinder D=" & durchm & " nicht messbar": Exit Sub
        Protokoll bez & ": Achse y=" & Format(yM, "0.000") & " (Soll " & BJ_Y & ")"
        If Abs(yM - BJ_Y) < 0.02 Then Exit Sub
        part.ClearSelection2 True
        Set ft = part.FeatureByPositionReverse(0)
        ft.Select2 False, 0
        part.Extension.DeleteSelection2 3
        dy = dy - (yM - BJ_Y)
        Protokoll "   Korrektur: neuer Versatz dy=" & Format(dy, "0.000")
    Next k
    Fehler "Nabenachse liegt nicht auf Sollmass: " & bez
End Sub

Public Sub main()
    On Error GoTo EH
    Dim tmpl As String, e As SldWorks.Feature, sk As SldWorks.Sketch
    Dim px(0 To 3) As Double, py(0 To 3) As Double
    Dim u As Double, v As Double, zUnten As Double, zOben As Double
    Dim LV As Double, LH As Double, k As Long

    Set swApp = Application.SldWorks
    Set swMath = swApp.GetMathUtility
    Protokoll "Start v3.1 (Winkelebene, Nabenkorrektur), Profil b=" & PROFIL_B & " H=" & PROFIL_H & " t=" & PROFIL_T

    tmpl = swApp.GetUserPreferenceStringValue(swDefaultTemplatePart)
    Set part = swApp.NewDocument(tmpl, 0, 0, 0)
    If part Is Nothing Then Fehler "Neues Teil nicht erstellt (Vorlage: " & tmpl & ")"
    FindePlanes

    zUnten = ZC - PROFIL_H / 2
    zOben = ZC + PROFIL_H / 2
    LV = Laenge(BJ_X, BJ_Y, VL_X, VL_Y)
    LH = Laenge(BJ_X, BJ_Y, HL_X, HL_Y)
    Protokoll "Schenkellaengen BJ-VL=" & Format(LV, "0.0") & " BJ-HL=" & Format(LH, "0.0")

    ' --- geneigte Mittelebene (Winkelebene durch die BJ-Achse) ---
    tanA = (BJ_Z - VL_Z) / Laenge(BJ_X, BJ_Y, BJ_X, VL_Y)
    Protokoll "Neigung tan(a) = " & Format(tanA, "0.00000") & "  (" & Format(Atn(tanA) * 180 / 3.14159265358979, "0.000") & " Grad)"
    MittelEbene Atn(tanA)

    ' --- Schenkel vorn (Vollprofil als Block, symmetrisch zur Mittelebene) ---
    Set sk = StartSkizze(tp)
    StreifenPunkte BJ_X, BJ_Y, VL_X, VL_Y, 0, LV, -PROFIL_B / 2, PROFIL_B / 2, px, py
    PolygonT sk, px, py
    Aufbau mm(PROFIL_H), True, False, "Schenkel vorn Block"

    ' --- Schenkel hinten ---
    Set sk = StartSkizze(tp)
    StreifenPunkte BJ_X, BJ_Y, HL_X, HL_Y, 0, LH, -PROFIL_B / 2, PROFIL_B / 2, px, py
    PolygonT sk, px, py
    Aufbau mm(PROFIL_H), True, False, "Schenkel hinten Block"

    ' --- Taschen beidseitig des Stegs (macht das I-Profil), symmetrisch zur Mittelebene ---
    Set sk = StartSkizze(tp)
    StreifenPunkte BJ_X, BJ_Y, VL_X, VL_Y, POCKET_START, LV - POCKET_ENDE, PROFIL_T / 2, PROFIL_B / 2, px, py
    PolygonT sk, px, py
    StreifenPunkte BJ_X, BJ_Y, VL_X, VL_Y, POCKET_START, LV - POCKET_ENDE, -PROFIL_B / 2, -PROFIL_T / 2, px, py
    PolygonT sk, px, py
    StreifenPunkte BJ_X, BJ_Y, HL_X, HL_Y, POCKET_START, LH - POCKET_ENDE, PROFIL_T / 2, PROFIL_B / 2, px, py
    PolygonT sk, px, py
    StreifenPunkte BJ_X, BJ_Y, HL_X, HL_Y, POCKET_START, LH - POCKET_ENDE, -PROFIL_B / 2, -PROFIL_T / 2, px, py
    PolygonT sk, px, py
    Aufbau mm(PROFIL_H - 2 * PROFIL_T), True, True, "Taschen"

    ' --- Nabe Traggelenk (Achse z), Ebene unten bei BJ_Z - BJ_L/2 ---
    NabeZylinder BJ_Z - BJ_L / 2, BJ_DA, BJ_L, False, "Nabe BJ"

    ' --- Augen der Buchsen (Achse x) ---
    AugeX VL_X, VL_Z, VL_Y, VL_DA, VL_L, False, "Auge vorn"
    AugeX HL_X, HL_Z, HL_Y, HL_DA, HL_L, False, "Auge hinten"

    ' --- Bohrungen ---
    AugeX VL_X, VL_Z, VL_Y, VL_DI, VL_L, True, "Bohrung vorn"
    AugeX HL_X, HL_Z, HL_Y, HL_DI, HL_L, True, "Bohrung hinten"
    NabeZylinder BJ_Z - BJ_L / 2 - 8, BJ_DI, BJ_L + 16, True, "Bohrung BJ"

    ' --- Verrundung R8 Schenkel/Auge ---
    VerrundeAugen

    ' --- Auswertung, Speichern, STEP ---
    Dim mp As SldWorks.MassProperty, vol As Double, bb As Variant
    Set mp = part.Extension.CreateMassProperty
    vol = mp.Volume
    bb = part.GetPartBox(True)
    Protokoll "Volumen = " & Format(vol * 1000000000#, "0") & " mm3, Masse = " & Format(vol * DICHTE, "0.000") & " kg (rho " & DICHTE & ")"
    Protokoll "Box [mm] x " & Format(bb(0) * 1000, "0.0") & ".." & Format(bb(3) * 1000, "0.0") & _
        "  y(SW) " & Format(bb(1) * 1000, "0.0") & ".." & Format(bb(4) * 1000, "0.0") & _
        "  z(SW) " & Format(bb(2) * 1000, "0.0") & ".." & Format(bb(5) * 1000, "0.0")

    Dim er As Long, wa As Long
    part.ViewZoomtofit2
    part.Extension.SaveAs AUSGABE & "Querlenker_v3_1.SLDPRT", 0, 1, Nothing, er, wa
    Protokoll "SLDPRT gespeichert, Fehlercode " & er
    part.Extension.SaveAs AUSGABE & "Querlenker_v3_1.STEP", 0, 1, Nothing, er, wa
    Protokoll "STEP exportiert, Fehlercode " & er
    Protokoll "Fertig"
    Exit Sub
EH:
    Protokoll "Abbruch: " & Err.Description & " (Nr " & Err.Number & ")"
End Sub
