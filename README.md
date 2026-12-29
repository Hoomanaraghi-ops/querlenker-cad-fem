# Vorderer unterer Querlenker – Auslegung, CAD und FEM

Eigenprojekt: Dreieckslenker aus **EN AW-6082 T6 (geschmiedet)** für die Vorderachse eines Kompaktwagens (Auslegungsmasse ca. 1500 kg). Vom Lastenheft über Lastfallrechnung, Topologieoptimierung, parametrisches SolidWorks-Modell und FEM in Ansys bis zur tolerierten Fertigungszeichnung.

> **English:** Personal design study of a front lower control arm (forged EN AW-6082 T6): load cases, topology optimisation, parametric SolidWorks model (VBA), Ansys Mechanical static, buckling and simplified fatigue analysis, and a toleranced drawing. All loads are assumptions; nothing has been tested physically.

![Vergleichsspannung im Lastfall Bremsen](bilder/v31_mises_LF1.png)

## Ergebnis (Modell v3.1)

| Kriterium | Anforderung | Ergebnis |
|---|---|---|
| Masse | ≤ 2,0 kg | 1,41 kg |
| Sicherheit gegen Fließen (LF1, LF2, LF4) | ≥ 1,5 | ≥ 2,43 |
| Sicherheit gegen Fließen (LF3, Schlagloch) | ≥ 1,2 | 2,43 |
| Beullastfaktor (Betrag) | ≥ 1,5 | ≥ 21 |
| Verschiebung am Traggelenk, LF1 | ≤ 0,5 mm | 0,46 mm |
| Ermüdungs-Auslastung (vereinfachter Nachweis, 10⁸ Zyklen, j_D = 1,5) | ≤ 1 | max. 0,72 |

## Lastfälle

Quasistatisch, Kräfte am Reifenaufstandspunkt (x vorwärts, y nach außen, z nach oben):

| Lastfall | F_x [kN] | F_y [kN] | F_z [kN] |
|---|---|---|---|
| LF1 Bremsen (1,0 g) | −5,9 | 0 | 5,9 |
| LF2 Kurvenfahrt (1,0 g) | 0 | −7,3 | 7,3 |
| LF3 Schlagloch / Kantenstoß | −6,6 | 0 | 13,2 |
| LF4 Bremsen in der Kurve | −5,3 | −5,3 | 7,5 |

Fahrzeugdaten und Anschlusspunkte sind Annahmen und stehen in [`berechnung/querlenker_last.py`](berechnung/querlenker_last.py).

## Vorgehen

1. **Lastenheft und Lastfälle** – Gleichgewicht am Radträger mit Python.
2. **Topologieoptimierung** – Ergebnis sind zwei direkte Schenkel; nur als Konzeptvorlage genutzt, nicht nachgerechnet.
3. **CAD** – parametrisches Modell per SolidWorks-VBA-Makro, I-Profil 34 × 34 × 5 mm, Radien R8.
4. **FEM** – Ansys Mechanical (Student): Statik, Netzstudie, lineares Beulen.
5. **Ermüdung** – lokaler Nachweis in Anlehnung an die FKM-Richtlinie mit angenommenen Lastkollektiven.
6. **Zeichnung** – Fertigteilzeichnung mit Maß-, Form- und Lagetoleranzen.

### Iterationen

| Version | Masse | Verschiebung Traggelenk (LF1) | Bewertung |
|---|---|---|---|
| v1 | 1,34 kg | 1,09 mm | Steifigkeit nicht erfüllt |
| v2 | 1,61 kg | 0,39 mm | erfüllt |
| v3 | 1,41 kg | 0,46 mm | I-Profil, ca. 13 % leichter als v2 |
| v3.1 | 1,41 kg | 0,46 mm | Lage der Nabenachse korrigiert |

| Topologieoptimierung | Netz |
|---|---|
| ![Topologie](bilder/topo04_oben.png) | ![Netz](bilder/v31_netz.png) |

| Verformung LF1 | Beulform LF1 |
|---|---|
| ![Verformung](bilder/v31_verformung_LF1.png) | ![Beulen](bilder/v31_beulform_LF1.png) |

## Fertigungszeichnung

![Zeichnung](zeichnung/Querlenker_Fertigungszeichnung_v3_1.png)

[PDF](zeichnung/Querlenker_Fertigungszeichnung_v3_1.pdf)

## Grenzen der Arbeit

- Alle Lasten sind angenommen, nicht gemessen.
- Nur Simulation, keine Bauteilversuche.
- Gummi-Metall-Buchsen sind nicht modelliert.
- Der Ermüdungsnachweis ist vereinfacht und **kein vollständiger FKM-Nachweis**.
- Netzstudie und Handrechnung wurden an v3 durchgeführt und für v3.1 nicht wiederholt.
- Die Zeichnung ist ein Entwurf, nicht freigegeben und ohne Schmiedeschrägen. Normangaben sind vor einer Verwendung zu prüfen.

## Inhalt

| Ordner | Inhalt |
|---|---|
| `berechnung/` | Lastfallrechnung (Python) und Ergebnisse |
| `cad/` | STEP-Modell und SolidWorks-Makro |
| `ansys/` | Skripte für Mechanical, Topologie und Ermüdung (Ansys-Exporte nicht enthalten) |
| `zeichnung/` | Zeichnung als PDF und PNG |
| `bilder/` | Ergebnisbilder |

Die Pfade in den Skripten (`C:\Querlenker\...`) sind an die eigene Umgebung anzupassen.
