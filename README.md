# Vorderer unterer Querlenker – Auslegung, CAD und FEM

Eigenprojekt: Dreieckslenker aus **EN AW-6082 T6 (geschmiedet)** für die Vorderachse eines Kompaktwagens (Auslegungsmasse ca. 1500 kg). Vom Lastenheft über Lastfallrechnung, Topologieoptimierung, parametrisches SolidWorks-Modell und FEM in Ansys bis zur tolerierten Fertigungszeichnung.

> **English:** Personal design study of a front lower control arm (forged EN AW-6082 T6): load cases, topology optimisation, parametric SolidWorks model (VBA), Ansys Mechanical static, buckling and simplified fatigue analysis, and a toleranced drawing. All loads are assumptions; nothing has been tested physically.

![Vom Topologieergebnis über das CAD-Modell zur FEM](bilder/titel_topologie_cad_fem.png)

## Ergebnis (Modell v3.1)

| Kriterium | Anforderung | Ergebnis |
|---|---|---|
| Masse | ≤ 2,0 kg | 1,41 kg |
| Sicherheit gegen Fließen (LF1, LF2, LF4) | ≥ 1,5 | ≥ 2,43 ¹ |
| Sicherheit gegen Fließen (LF3, Schlagloch) | ≥ 1,2 | 2,43 ¹ |
| Sicherheit gegen Fließen (Zusatzfälle LF5 / LF6) | ≥ 1,5 / ≥ 1,2 | 4,2 / 1,69 ¹ |
| Beullastfaktor, betragsmäßig kleinster (LF1–LF6) | \|λ\| ≥ 1,5 | \|λ\| ≥ 18,7 |
| Verschiebung am Traggelenk, LF1 | ≤ 0,5 mm | 0,46 mm |
| Ermüdungs-Auslastung (vereinfacht, 10⁸ Zyklen, j_D = 1,5, nur LF1–LF4) | ≤ 1 | max. 0,72 ¹ |

¹ Netz mit 2 mm an den Radien. An zwei scharfen Innenkanten steigt die Spannung bei feinerem Netz weiter; dort ist der Nachweis mit diesem Modell **nicht** erbracht (siehe [Netzstudie](#netzstudie-v31)).

## Lastfälle

Quasistatisch, Kräfte am Reifenaufstandspunkt (x vorwärts, y nach außen, z nach oben):

| Lastfall | F_x [kN] | F_y [kN] | F_z [kN] |
|---|---|---|---|
| LF1 Bremsen (1,0 g) | −5,9 | 0 | 5,9 |
| LF2 Kurvenfahrt (1,0 g) | 0 | −7,3 | 7,3 |
| LF3 Schlagloch / Kantenstoß | −6,6 | 0 | 13,2 |
| LF4 Bremsen in der Kurve | −5,3 | −5,3 | 7,5 |
| LF5 Rückwärtsbremsen (1,0 g), Zusatzfall | +2,9 | 0 | 2,9 |
| LF6 Kantenstoß rückwärts (LF3 gespiegelt in x), Zusatzfall | +6,6 | 0 | 13,2 |

LF5 und LF6 decken Längskräfte nach vorn ab. LF5 nutzt die Achslastverlagerung nach hinten; Beschleunigen bei Frontantrieb ist nicht getrennt gerechnet.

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

## Netzstudie v3.1

Lokale Verfeinerung mit Einflusskugeln (r = 4 mm) an vier Spannungsspitzen, sonst 5 mm global und 2 mm an den Verrundungen. Ansys Student, maximal 128 000 Knoten. Vergleichsspannung in MPa:

| Elementgröße in der Kugel | Knoten | Hinteres Auge, oben (LF1) | Hinteres Auge, unten (LF1) | Nabe (LF1) | Nabe (LF3) |
|---|---|---|---|---|---|
| 2,0 mm | 53 864 | 98,0 | 87,3 | 89,6 | 106,1 |
| 1,5 mm | 55 624 | 100,1 | 98,5 | 103,9 | 123,0 |
| 1,0 mm | 60 920 | 102,5 | 114,2 | 111,5 | 131,9 |
| 0,7 mm | 72 674 | 100,4 | 137,7 | 120,9 | 143,1 |
| 0,5 mm | 101 548 | 99,7 | 145,7 | 155,8 | 184,4 |

- **Konvergiert:** die Verschiebung am Traggelenk (0,464 mm) und die Spitze oben am hinteren Auge (ca. 100 MPa).
- **Nicht konvergiert:** unten am hinteren Auge und an der Nabe. Das Verhalten spricht für eine Spannungssingularität an scharfen Innenkanten; durch eine Ausrundung nachgewiesen ist das noch nicht.
- Beim feinsten Netz liegt der höchste Wert bei 184 MPa (LF3, S = 1,41) bzw. 211 MPa (LF6, S = 1,23), Tendenz steigend.
- Nächster Schritt: Radien an diesen Kanten modellieren und neu rechnen. LF2 und LF4 wurden nicht verfeinert.

![Vergleichsspannung LF6](bilder/v31_mises_LF6.png)

## Beullastfaktoren

Lineares Beulen; angegeben ist der betragsmäßig kleinste Faktor λ.

| | LF1 | LF2 | LF3 | LF4 | LF5 | LF6 |
|---|---|---|---|---|---|---|
| v3.1 | −26,3 | +39,4 | −21,3 | +21,9 | −46,5 | −18,7 |
| v4_7 | −21,4 | +42,4 | −17,7 | −44,2 | – | – |

Ein **negatives** Vorzeichen heißt: Diese Eigenform tritt erst bei **umgekehrter** Lastrichtung auf, z. B. bei LF1 nicht beim Bremsen, sondern bei einer 26,3-fachen Kraft in Gegenrichtung. In der angesetzten Richtung liegt der kritische Faktor dann betragsmäßig höher.

## Studie: Schmiedeentwurf v4 aus der Topologieoptimierung

v4_7 ist steifer als v3.1, aber 0,29 kg schwerer. **v3.1 bleibt der Hauptentwurf**, v4_7 ist eine Studie ohne Zeichnung.

**Topologievergleich (nur Rohergebnisse, nicht geglättet und nicht nachgerechnet):** A minimale Nachgiebigkeit, B minimale Masse mit Spannungsgrenze, C zusätzlich u ≤ 0,5 mm je Komponente in LF1, D wie C mit 107 MPa. B ist nicht zusammenhängend. C und D sind praktisch gleich, die Steifigkeit bestimmt das Ergebnis. Aus C wurde die Grundform übernommen.

![Topologievarianten A bis D](bilder/topo_A_bis_D.png)

**Schmiedegerechte Gestaltung (Annahmen):** H-Profil, 36 × 34 mm, Steg 6 mm, 3° Aushebeschräge, R6,5 an den Augen, R8 an der Nabe, 6 mm Freistich in der hinteren Augenbohrung.

| Größe | v3.1 | v4_7 |
|---|---|---|
| Masse [kg] | 1,409 | 1,695 |
| σ_v max [MPa], LF1 / LF2 / LF3 / LF4 | 106,6 / 37,4 / 107,0 / 106,9 | 98,7 / 40,6 / 106,6 / 98,9 |
| Verschiebung Traggelenk [mm] | 0,461 / 0,115 / 0,512 / 0,342 | 0,369 / 0,092 / 0,409 / 0,275 |
| Beullastfaktor LF1 bis LF4 (siehe oben) | −26,3 / +39,4 / −21,3 / +21,9 | −21,4 / +42,4 / −17,7 / −44,2 |
| Ermüdungs-Auslastung B1 / B2 / B3 / B4 | 0,72 / 0,38 / 0,47 / 0,65 | 0,70 / 0,43 / 0,53 / 0,63 |

Die Netze sind nicht gleich (31 953 bzw. 114 644 Knoten, jeweils 2 mm an den Radien). Eine lokale Netzstudie ergibt am hinteren Auge von v4_7 etwa 103 bis 104 MPa; an einer scharfen Innenkante an der Nabe ist die Konvergenz nicht bewiesen. Für die Ermüdung wurden die Spannungen pauschal mit 1,049 hochgerechnet.

![v4_7, Vergleichsspannung LF1](bilder/v4_7_mises_LF1.png)

## Fertigungszeichnung

![Zeichnung](zeichnung/Querlenker_Fertigungszeichnung_v3_1.png)

[PDF](zeichnung/Querlenker_Fertigungszeichnung_v3_1.pdf)

## Grenzen der Arbeit

- Alle Lasten sind angenommen, nicht gemessen.
- Nur Simulation, keine Bauteilversuche.
- Gummi-Metall-Buchsen sind nicht modelliert.
- Der Ermüdungsnachweis ist vereinfacht und **kein vollständiger FKM-Nachweis**.
- An zwei scharfen Innenkanten konvergiert die Spannung nicht (siehe Netzstudie).
- Die Handrechnung wurde an v3 durchgeführt und für v3.1 nicht wiederholt.
- LF5 und LF6 sind nicht in der Ermüdungsrechnung enthalten.
- Die Zeichnung ist ein Entwurf, nicht freigegeben und ohne Schmiedeschrägen. Normangaben sind vor einer Verwendung zu prüfen.

## Inhalt

| Ordner | Inhalt |
|---|---|
| `berechnung/` | Lastfallrechnung (Python) und Ergebnisse |
| `cad/` | STEP-Modell und SolidWorks-Makro |
| `ansys/` | Skripte für Mechanical, Topologie und Ermüdung (Ansys-Exporte nicht enthalten) |
| `zeichnung/` | Zeichnung als PDF und PNG |
| `bilder/` | Ergebnisbilder |

## Reproduzierbarkeit

**Lastfälle (ohne Ansys):** benötigt Python 3 mit NumPy.

```
cd berechnung
python querlenker_last.py
```

Die Ausgabe enthält LF0 bis LF6 (Fahrzeugachsen) und schreibt `ergebnis.json`. In CAD-Achsen gilt (x, y, z) = (Fx, Fz, −Fy) der Kraft auf den Lenker. Die ausgegebene Größe `FBJ` ist die Gegenkraft (Lenker auf Radträger) und hat das umgekehrte Vorzeichen.

**Netzstudie und LF5/LF6 (Ansys 2027 R1 Student):**

1. Arbeitsordner anlegen, Standard ist `C:\Querlenker`. Ein anderer Ort wird über die Umgebungsvariable `QUERLENKER_DIR` gesetzt.
2. `cad/Querlenker_v3_1.STEP` nach `02_SolidWorks\` kopieren.
3. `ansys/ql_netz_lastfaelle.py` und `ansys/ql_netz_start.wbjn` nach `03_Ansys\v3_1_netz_lf5\` kopieren.
4. In Workbench: Datei → Skripterstellung → Skriptdatei ausführen → `ql_netz_start.wbjn`.

Die übrigen Mechanical-Skripte lesen denselben Arbeitsordner, haben aber keine Startdatei im Repository. Die Umstellung auf `QUERLENKER_DIR` wurde noch nicht in Ansys getestet. Die Ansys-Exporte für die Ermüdungsrechnung sind nicht enthalten.
