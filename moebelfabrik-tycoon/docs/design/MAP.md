# Spielkarte · organisch gewachsene Stadt

> Mess- und Entwurfsreferenz aus dem Prototyp. Für neue Aufgaben gilt die [aktuelle Fachplanung](WELT.md).

## Verbindlicher Neuaufbau in Blender · 16.12.2026

Jonas hat den vollständigen Neuaufbau der sichtbaren Stadt einschließlich Gelände in Blender beauftragt. Die jetzige Roblox-Terrain-Karte dient dem Fahr- und Spieltest. Für den Umbau bleiben die Anschlüsse von Grundstücken, Toren, Lieferhöfen, Straßen und Gehwegen messbare Referenzen. Hänge, Böschungen, Bachbett, Ufer, Wiesen und der Fernhorizont erhalten zusammenhängende Formen und Materialien. Keine nachträgliche Grasdecke über den Straßen.

Der erste Vergleichsausschnitt führt vom Bauplatz West über die Hofeinfahrt zur ersten Kreuzung. Abnahme aus Augenhöhe, Quad-Kamera und Fabrikübersicht mit Prüfung auf Nähte, freiliegende Kanten, Steigungen und Überdeckung. Den Rest der Stadt erst nach diesem Vergleich kachelweise anschließen. Für einen späteren Industrieausbau eigene Flächen für Lager, Lkw-Wendeplatz und weitere Linien reservieren. Die bestehenden Grundstücke und das Straßennetz nicht pauschal skalieren.


Stand 12. November 2026. **P02-03R**, erste Stadt-Greybox. Verbindliche Nutzerklärung: eine gewachsene Stadt ohne Spiegelung, mit mehreren Tischlereien. Die kleine Werkstatt bleibt ausschließlich das KI-Vergleichsobjekt. Die alte Ringfassung ist archiviert und kein Endkonzept.

## Aktueller Grundriss

Eine geschwungene Hauptstraße verbindet ungleich große Stadtblöcke. Nord-/Südstraße, Marktgasse, Kirchgasse, Mühlgasse, Gartenweg und weitere Seitenstraßen bilden Kreuzungen, kleine Schleifen und Sackgassen. Es gibt keinen übergeordneten Umfahrungsring und keine vier gespiegelten Quadranten. Ortskern, Wohnviertel und Gewerberand besitzen unterschiedliche Bebauungsdichten und Fluchten.

Gebaut: **19 Straßen/Zufahrten, 87 geglättete Segmente, vier Tischlereien, 47 Gebäudeplatzhalter und 41 Bäume**. Darunter stehen 33 entlang ihrer Straßenfront ausgerichtete Häuser; die übrigen Gebäude stellen Betriebe, Läden und Wohnhäuser dar. Gehwege ergänzen die öffentlichen Straßen. Der Ortskern besitzt einen kleinen Platz mit Läden und Bänken.

Führende Quelle: [Stadt-Builder](../../tools/studio/build-p02-03r-city.luau). Live-Modell `Workspace.CityGreybox`, Revision 1. Unabhängiger Ursprung **(430;0;450) Studs**, Grundfläche **260×210 m**; Maßfaktor 25/7 Studs/m. Alle folgenden Angaben sind lokale X/Z-Koordinaten in Metern.

| Ort | Gebäudezentrum X/Z | Ladehof X/Z |
| --- | --- | --- |
| Start-Tischlerei West | -73 / -21 | -72 / -7 |
| Tischlerei Nord | -12 / -80,8 | -11 / -93 |
| Tischlerei Süd | -51 / 81 | -50 / 66 |
| Tischlerei Ost | 100,7 / 18 | 99 / 34 |
| Holzlieferant am Gewerberand | -112 / 83 | -112 / 66 |
| Möbelhandel | 75 / 89 | 73 / 73 |
| Privatkunden im Lindenviertel | mehrere Wohnhäuser | 8 / 78 |

Jeder Betrieb besitzt eine eigene erreichbare Zufahrt und Ladefläche. Die vier Werkstattgrundstücke sind unterschiedlich zugeschnitten und über die Stadt verteilt; sie sind keine vier identischen Tycoon-Platten. Die Höfe sind zunächst 12×12-m-Prüfflächen. Hauptstraße 7,50 m, Nebenstraßen 5,50–6,50 m; die tatsächliche Fahrzeug- und Schleppflächenprüfung folgt mit dem Gespann.

**Teststrecke P06 (18.11.2026):** Werkstatt West → Holzlieferant → Werkstatt → Möbelhandel → Privatkunden → Werkstatt über das bestehende Straßennetz. Jeder dieser Höfe trägt eine `LoadZone` (volle Hoffläche, 3 m hoch, gelbe Randlinien, Einfahrtseite offen). Händler und Privatkunde haben eine Annahmeauflage in der hinteren linken Hofecke, außerhalb von Einfahrt, Wende und geparktem Gespann. Die Handlinie `P02Line` steht in der Halle der Start-Tischlerei, der Lagerzugang liegt im Tor. [Beleg](../evidence/P06-01.md)

**Entscheidung Hallentor (18.11.2026, vom Nutzer an Claude delegiert):** Das Gespann lädt und entlädt auf dem Ladehof in der Haltestellung aus P02-05. Dort sind die 3,5-m-Kehre und der Avatarplatz rund um den Anhänger geprüft. Die Halle wird im Normalbetrieb nicht befahren, und es gibt keine Ladezone in der Halle. Tor (4,00 m) und Halle bleiben unverändert. Ware geht zu Fuß durch das Tor zwischen Hof und Lager. Eine Einfahrt in die Halle bleibt technisch möglich, aber nur mit schrägem Anlauf (0,31 m Reserve). Sie ist kein geplanter Spielweg und wird nicht weiter geprüft. Größeres Tor oder tiefere Halle werden erst bei einer späteren Fahrzeugklasse neu bewertet.

Die Start-Tischlerei ist als betretbare Hallenprobe gebaut. Andere Gebäude sind äußere Platzhalter. Der Spawn liegt auf dem Fußbereich der Start-Tischlerei, außerhalb des Straßenverkehrs. Der technische Prüfträger liegt in `ServerStorage.P02CarryProbe` und gehört nicht zum automatischen Spielstart.

## Höhen (MA-02)

Stand 4. Dezember 2026. Die Stadt liegt an einem Südhang zum Mühlbach. Quelle sind der [Höhenplan](../../tools/studio/ma-02-plan.luau) (reines Luau, läuft auch lokal) und der [Builder](../../tools/studio/build-ma-02-terrain.luau). [Beleg](../evidence/MA.md#ma-02--gelände-mit-höhen)

- **Straßen zuerst.** Jedes Segment wird an Terrassenkanten und Kreuzungsbereichen geteilt. Stücke in einer Terrasse oder Kreuzung sind eben, die übrigen tragen die Steigung. Die Lieferroute (West → Holz → West → Handel → Privat → West) steigt höchstens 6 %, alle anderen Straßen höchstens 8 %. Die Start-Terrasse West mit Halle, `P02Line`, Spawn und Gespann bleibt auf 0.
- **Terrassen** sind die Werkstattgrundstücke, die Reserven der Betriebe und der Markt samt Ladenzeile. Höfe, Zonen, Annahmen, Bergungsplätze und Zielmarken liegen auf Terrassenhöhe. Ein Werkstattgrundstück reicht nur so weit, wie der Boden auf Terrassenhöhe liegt.
- **Gelände.** Unter dem Asphalt liegt der Boden 0,25 m unter der Oberfläche, unter dem Gehweg auf Straßenhöhe, daneben ein 1 m breites Bankett und eine Böschung mit höchstens 60 %. Außerhalb davon folgt das Gelände einem geglätteten Hang mit Hügeln ringsum. Ab 0,35 m Versatz hält eine Stützmauer die Terrassenkante. Läuft eine Straße auf anderer Höhe in eine Terrasse, steht die Mauer an ihrer Kante. Häuser stehen auf einem Podest knapp über dem Boden vor ihrer Front, schneiden höchstens 0,80 m in den Hang und haben einen Sockel bis unter den tiefsten Boden. Der Bach liegt bei z ≈ 116 m.
- **Terrain zeichnen.** Roblox zeichnet die Oberfläche des obersten gefüllten Voxels bei Unterkante + halbem Voxel + Belegung × Voxel. Die Belegung wird deshalb um einen halben Voxel verschoben. Eine senkrechte Stufe verschmiert über etwa einen Voxel (1,1 m), deshalb liegt der Boden unter einer Mauer und 0,3 m dahinter auf Mauerfuß.
- **Spielgeometrie.** `A`/`B` der Straßenstücke bleiben zweidimensional (y = 0), dazu kommen `HeightA`/`HeightB`. Jedes bewegte Teil merkt sich seinen Ausgangszustand in `MA02Original`, neue Teile tragen `MA02Added`. `run("revert")` stellt den flachen Stand wieder her, `apply` revertiert vorher selbst. MA-01 (`Workspace.CityArt`) wird vorher zurückgestellt und danach neu gebaut.

## Straßenraum (MA-02b)

Stand 9. Dezember 2026. Quelle: [Straßenraum-Paket](../../assets/streets/README.md), Studio-Builder [build-ma-02b-streets.luau](../../tools/studio/build-ma-02b-streets.luau). [Beleg](../evidence/MA.md#ma-02b--straßenraum-aus-blender)

- **Sichtbar ist nur Blender.** Fahrbahnen, Kreuzungen, Gehwege, Bordsteine und Markierungen bilden ein Blender-Modell (`Strassenraum01`, 35 MeshParts in 3 × 3 Kacheln, je Material ein Mesh). Straßenstücke, Kreuzungsdeckel und Gehwege der Greybox werden unsichtbar, ebenso Bordsteine und Mittelstreifen von MA-01. Neue Straßengestaltung entsteht im Layout ([layout.py](../../assets/streets/tools/layout.py)), nicht in Studio.
- **Kreuzungen.** Bordsteinradius 5 m, an Hofplatten kleiner (mindestens 0,6 m). Spitze Rückecken werden rund ausgeformt. Die Kreuzungsfläche ist glatt zwischen den Armen gemittelt. Platten auf Straßenhöhe (Höfe, Grundstücke, Markt) haben Vorrang vor dem Straßenraum.
- **Gehweg.** 1,5 m breit, 0,12 m über der Fahrbahn, Bordstein 0,16 m mit Fase. An Zufahrten und Platten ist der Bordstein abgesenkt. Die Rückkante trägt eine 0,45 m tiefe Schürze, damit der Übergang zum Gelände geschlossen bleibt.
- **Spielgeometrie.** Kollision und Abfrage bleiben bei Roblox-Teilen. Straßenstücke und Kreuzungsdeckel behalten ihre Maße und tragen `HiddenGround`. Neue Teile ergänzen sie:
  - Gehwegplatten (`MA02bWalk`) und Gehwegnasen (`MA02bWalkNose`) in `CityGreybox.Sidewalks`.
  - Asphalt außerhalb der alten Deckel an Eckradien und Knicken (`MA02bFill`, Keilpaare) in `CityGreybox.Junctions`. Der Routenläufer zählt sie dadurch als Belag.

  Proben, die sichtbaren Boden verlangen, nehmen auch `HiddenGround` an. `run("revert")` stellt den Stand vor MA-02b samt Terrain wieder her (`ServerStorage.MA02bTerrainBackup`). MA-02b wird vor MA-01 oder MA-02 zurückgestellt.
- **Änderungen an Straßen oder Höhen.** Sichtmodell und Kollision passen nur zusammen, weil beide aus demselben Netz ([network.json](../../assets/streets/network.json)) erzeugt werden. Wird in Studio eine Straße verschoben oder eine Höhe geändert, bewegt sich das hochgeladene Modell nicht mit. Das Gespann fährt dann neben dem sichtbaren Asphalt, oder der Asphalt schwebt. Bei solchen Änderungen deshalb in dieser Reihenfolge vorgehen:
  1. MA-02b zurückstellen.
  2. Das Netz neu exportieren.
  3. In Blender neu bauen.
  4. `export_collision_luau.py` ausführen.
  5. Das Modell neu hochladen, mit neuem Eintrag in `import-log.json`.
  6. `MA02bStreets` neu laufen lassen.
  7. P10-05 erneut fahren.
- **Gelände an harten Flächen.** Unter Straßen, Gehwegen, Höfen, Grundstücken und Markt liegt das Terrain 0,25 m tief und trägt Erde statt Gras. Zellen am Rand einer Fläche liegen 0,30 m unter ihrer niedrigsten Stelle. Der Grund: Smooth Terrain verschmiert die Höhe über etwa einen Voxel, und Gras ist 0,7 Studs (0,196 m) lang.

## Prüfung und verbleibende Arbeit

[Lesender Check](../../tools/studio/check-p02-03r-city.luau) und [Prüfbeleg](../evidence/P02-03R.md) dokumentieren Straßenzusammenhang, sieben angeschlossene Ziele, Gehwegfreiheit und Einstieg. Drei Sockel-/Gehwegkonflikte wurden anhand einer unabhängigen Gegenprüfung korrigiert. Die 47 Gebäude wurden anschließend gegen alle Gehwegstreifen geprüft.

Der alte Ring bleibt unter `ServerStorage.MapPrototypes.MapGreybox` erhalten. Vergleichsmodell, Maßfeld und Stationsprobe werden nicht als Spielgebäude wiederverwendet. Gebäude, Materialien, Landschaft und Details sind noch nicht die finale Art; die Benutzerfreigabe der endgültigen Gestaltung bleibt offen. Es gibt hier noch keine Warenproduktion, wirtschaftlichen Buchungen, NPC-Arbeit oder Persistenz. P02-02-Trageabnahme und Fahrzeugtests bleiben getrennte offene Aufgaben.
