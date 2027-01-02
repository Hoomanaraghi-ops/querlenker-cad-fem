# Querlenker v3.3 · Elastoplastische Analyse LF6

Lokale Netzweite 0,5 mm · 102 655 Knoten · 67 324 Elemente · Ansys Mechanical Student 2027 R1

Die elastische Auswertung (216 MPa, S = 1,20) beruht auf gemittelten Knotenspannungen. Elastoplastisch tritt bereits bei λ = 0,9 eine sehr lokale plastische Dehnung auf; bis λ = 1,5 bleibt sie unter 0,07 %.

S = 260 / 216 beschreibt das Verhältnis der angenommenen Fließgrenze zur gemittelten elastischen Vergleichsspannung bei Nennlast. Daraus lässt sich der Lastfaktor für das erste lokale Fließen nicht direkt ableiten. Bei 0,5 mm ist λ = 0,9 der erste gespeicherte Zustand mit positiver plastischer Vergleichsdehnung, bei 0,7 mm ist es λ = 1,0.

![Netz](bilder/02_Netz.png)

![Netzvergleich](LF6_Netzvergleich.svg)

[Excel-Auswertung](LF6_Vergleich_v2.xlsx) · [0,5 mm](h05.csv) · [0,7 mm](h07.csv)

## Belastung und Entlastung

Maximalwerte am gesamten Bauteil aus den dargestellten Konturen. Die Maxima können an verschiedenen Stellen liegen. Die Zeit dient der Laststeuerung.

| Lastzustand | Lastfaktor | von Mises [MPa] | Plastische Vergleichsdehnung [%] | Gesamtverformung [mm] |
|---|---:|---:|---:|---:|
| 1 s · Nennlast | 1,0 | 215,93 | 0,0081213 | 0,53255 |
| 2 s · Spitzenlast | 1,5 | 250,73 | 0,063837 | 0,79843 |
| 3 s · entlastet | 0,0 | 47,181 | 0,063764 | 0,00043592 |

![Vergleichsspannung bei Spitzenlast](bilder/2s_Spitzenlast_Mises_Kontur.png)

![Gesamtverformung bei Spitzenlast](bilder/2s_Spitzenlast_Verformung_Kontur.png)

## Einfluss der Netzweite

Bei Spitzenlast ändert sich die maximale Gesamtverformung beim Übergang von 0,7 auf 0,5 mm von 0,79831 auf 0,79843 mm. Die maximale plastische Vergleichsdehnung steigt von 0,04800 % auf 0,06384 % (rund 33 %). Die lokale Dehnung ist damit weiterhin netzempfindlich.

![Plastische Vergleichsdehnung bei Spitzenlast](bilder/2s_Spitzenlast_Plastische_Dehnung_Kontur.png)

Nach der Entlastung liegt das Maximum der verbleibenden Verschiebung am hinteren Lagerübergang. Die maximale Restverschiebung beträgt 0,436 µm bei 0,5 mm und 0,500 µm bei 0,7 mm. Das entspricht jeweils weniger als 0,07 % der maximalen Verschiebung unter Spitzenlast.

## Herkunft der Ergebnisse und Reproduzierbarkeit

Der automatisierte Lauf mit 0,5 mm Netzweite brach beim Einlesen von SOLID187 ab. Die Ergebnisse für dieses Netz stammen aus dem anschließenden manuellen Lauf in Ansys Mechanical. Für alle 45 gespeicherten Zustände stimmen die drei Maximalwerte und die Verschiebungen am Pilotknoten 102656 in `h05.csv` mit den exportierten CSV-Dateien überein.

**Archivprüfung vom 02.01.2027 laut Projektprotokoll.** Das lokale Archiv `03_Ansys/v3_3_plast_LF6/LF6_h0p5.wbpz` wurde als `LF6_h0p5_restored.wbpj` wiederhergestellt. Ohne Neuberechnung waren der Status „Fertig“, die Lagerreaktionen und die Ergebnisse bei 3 s ablesbar (maximale plastische Vergleichsdehnung 0,00063764 mm/mm, maximale Restverschiebung 0,00043592 mm). Der automatisierte Lauf ist weiterhin nicht reproduziert. Die Ursache der SOLID187-Meldung ist ungeklärt. Das Archiv ist lokal gespeichert und nicht Teil des Repositories.

## Kräftegleichgewicht bei Spitzenlast

Für h = 0,7 mm und λ = 1,5 (2 s) wurden die Reaktionen aus `netz_log.txt` mit der aufgebrachten Kraft in CAD-Achsen verglichen. [Komponenten in N als CSV](kraftbilanz_h07.csv)

| Kraft | Fx [N] | Fy [N] | Fz [N] |
|---|---:|---:|---:|
| 1,5 × LF6 | 14 719,500 | 166,500 | −3 994,500 |
| Lager VL + HL | −14 719,497 | −166,473 | 3 994,501 |
| Summe | 0,003 | 0,027 | 0,001 |

Der Betrag der Restkraft beträgt rund **0,027 N**.

Lagerreaktionen bei λ = 1,5 (t = 2 s), 0,5 mm, auf fünf Stellen abgelesen in Mechanical:

| | Fx [N] | Fy [N] | Fz [N] |
|---|---:|---:|---:|
| Aufgebrachte Last (1,5 × LF6) | 14719,5 | 166,5 | −3994,5 |
| Lager VL | −2500,1 | 628,93 | −15091 |
| Lager HL | −12219 | −795,4 | 19086 |
| Summe | 0,4 | 0,03 | 0,5 |

Aus den gerundeten Anzeigewerten ergibt sich ein Restkraftbetrag von **0,64 N**. Das Kräftegleichgewicht ist für beide Netze bei Spitzenlast innerhalb der jeweiligen Ausgabegenauigkeit erfüllt. Die Restbeträge eignen sich wegen der unterschiedlichen Rundung nicht zum Vergleich der Netzqualität. Die Momentenbilanz bleibt offen. [Ablesewerte für 0,5 mm als CSV](kraftbilanz_h05.csv)

## Grenzen

Die Farbskalen variieren zwischen den Bildern. Die gemittelten Spannungen erlauben keine direkte Bestimmung des Fließbeginns an den Integrationspunkten. Für das MISO-Modell wurden 260 MPa bei 0 % und 310 MPa bei 6 % plastischer Dehnung angenommen. Große Verformungen waren aktiviert. Eine experimentelle Validierung steht aus.

## Zeitlicher Verlauf und lokale Maxima

Nach Einsetzen der Plastizität schwanken die gemittelten Spannungsmaxima. Bei 0,7 mm fällt das höchste gespeicherte Maximum mit der Spitzenlast zusammen, bei 0,5 mm nicht. Daraus folgt keine allgemeine Aussage über den Zeitpunkt des Spannungsmaximums.

### Lokale plastische Dehnung am hinteren Lager

Bei Spitzenlast (λ = 1,5, t = 2 s) erreicht die plastische Vergleichsdehnung am Knoten 2512 maximal **0,06384 %**. Die farbige Zone liegt am Übergang vom Lagerauge zum Arm. [Isometrische Übersicht](bilder/HL_2512_Iso_35.png)

| Isometrische Detailansicht | Draufsicht auf dieselbe Stelle |
|---|---|
| ![Übergang am Lagerauge](bilder/HL_2512_Iso_9.png) | ![Verlauf entlang der Kante](bilder/HL_2512_Top_9.png) |

Beide Ansichten verwenden dieselbe Skala von 0 bis 0,00063837 mm/mm. Der dunkelblaue Bereich umfasst auch kleine positive Werte. Die Farbgrenze zeigt daher nicht den genauen Rand der plastischen Zone.

Bei 0,5 mm zeigen 192 von 102 655 Knoten positive plastische Vergleichsdehnungen, bei Nennlast sind es 14. Diese Knotenzahlen erlauben keine Bestimmung des plastifizierten Volumens.

## Kantenprüfung am hinteren Lagerauge

Die STEP-Prüfung mit OpenCascade vom 02.01.2027 ordnet das Dehnungsmaximum der Ecke bei **X = −200,000 mm, Y = −122,196 mm, Z = 411,052 mm** zu. Die Winkel sind auf der Materialseite gemessen.

| Stand | Lange Kante in X-Richtung | Stufenkante |
|---|---|---|
| v3.1 und v3.3 | scharf, ca. 43 mm, 230° | scharf, ca. 4,3 mm, 270° |
| v3.2 | mit R2 ausgerundet | scharf, ca. 5,2 mm, 270° |

Die verbleibende Stufenkante könnte erklären, warum R2 in v3.2 die Spannung nicht senkte. Der Anstieg der maximalen plastischen Dehnung um rund 33 % bei Netzverfeinerung ist mit einer geometrisch bedingten Singularität vereinbar. Zwei Netzweiten reichen für einen Nachweis nicht aus.

**Vorschlag für v3.4 (offen).** Die Stufe konstruktiv beseitigen oder beide Kanten gemeinsam ausrunden. In v3.2 ließen sich R3 bis R5 an der langen Kante nicht realisieren. Anschließend LF6 mit 0,7 und 0,5 mm bei unverändertem Lastverlauf und Materialmodell erneut rechnen und mit v3.3 vergleichen.

### Weitere Ergebnisse für v3.3

Bei 2 s liegen die Maxima der Vergleichsspannung und der plastischen Vergleichsdehnung an unterschiedlichen Knoten (2526 und 2512). Nach Entlastung beträgt die Verschiebung am Pilotknoten 102656 rund 0,00000633 mm. Dieser sehr kleine numerische Restwert ist ohne Toleranzstudie physikalisch nicht belastbar.

Die CSV-Dateien enthalten je 45 Zustände. Die plastische Dehnung ist in mm/mm angegeben, die Verschiebungen in mm. Die Lagerreaktionen beider Netze sind separat für die Spitzenlast dokumentiert.
