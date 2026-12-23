# MA-Prüfbelege

Map- und Asset-Ausbau, vorgezogen am 2. Dezember 2026. Plan: [MA](../plan/03-prototyp-abnahme.md#ma--map--und-asset-ausbau-vorgezogen-am-2-dezember-2026).

## MA-01 · Stadtbild-Grundlage (Zwischenstand)

2. Dezember 2026. Privater Test-Place `79033653140107`, Wiederherstellungspunkt Version 120, Ergebnis als private TeamCreate-Version **122** gespeichert. Builder: [build-ma-01-townscape.luau](../../tools/studio/build-ma-01-townscape.luau), in Studio als `ServerStorage.ToolRun.MA01Townscape` (Prüfsumme `h*31+byte` gleich dem Repo). Ausführung im Edit-Datamodel per `require` auf eine frische Kopie.

**Vorgehen.** Die Spielgeometrie in `Workspace.CityGreybox` bleibt unverändert. Der Builder ändert an 897 vorhandenen Teilen nur Material, Farbe und Sichtbarkeit und merkt sich jeden Ausgangswert im Attribut `MA01Original`. Mit `MA01Mode = "revert"` stellt er den Greybox-Stand wieder her. Alles Neue liegt in `Workspace.CityArt` (6.799 Teile), ohne Kollision, Abfrage und Berührung: Mittelstreifen auf Straßen ab 6 m Breite, Bordsteine an allen Gehwegen, vollere Baumkronen, 37 Wohnhäuser, vier Läden am Platz, drei Werkstätten, Holzhandel und Möbelhandel. Häuser haben Putz, Sockel, Fenster mit Rahmen, Kreuz und Bank, Läden, Türen mit Vordach und Stufe, Ziegeldach mit Überstand, Ortgang, Rinne, First und Kamin. Läden haben Schaufenster und Markise, Werkstätten ein Sektionaltor, einen Ziegelsockel, ein Fensterband und Oberlichter. Dazu kommen Licht und Dunst (Atmosphäre, Farbkorrektur `MA01Grade`), auch hier mit gesicherten Ausgangswerten.

**Regression.** Vollständiger P10-05-Lauf (`ToolRun.P1005Loop`, Modus `plain`, `ToolRun.Drive`) mit der neuen Schicht: bestanden in 213 s. Alle fünf Etappen (807 m) mit 12 von 12 Hüllenecken je Zone, ohne Kontakte und ohne Rad neben dem Belag, zehn Soll-Ist-Punkte, Endguthaben 172 wie ohne Schicht.

**Bildprüfung** (Edit-Kamera): Übersicht, Wohnstraße, Marktplatz mit Läden, Werkstatt Süd, Möbelhandel. Gefunden und behoben: Bei den 4 bis 5 m hohen Häusern blieb über dem Erdgeschoss eine leere Wand, jetzt gibt es eine Kniestockreihe beziehungsweise volle Obergeschosse. Der Dunst war zu dicht und grünstichig.

**Offen.**

- Nutzerwünsche vom 2.12.: Die Assets kommen aus Blender und sollen alle sauber sein. Die Stadt soll realistische Höhenunterschiede haben. Die Teile-Fassaden sind deshalb eine Grundlage, die der Blender-Baukasten ersetzt (MA-03). Das Gelände (MA-02) kommt zuerst, weil es Lage und Höhe der Häuser verändert.
- Die Greybox-Schilder (zum Beispiel über dem Möbelhandel schwebend) und der dunkle Kreuzungsdeckel im Werkstatthof stammen aus der Greybox und gehören zu MA-05.
- Spielkamera und Zielprofil-Ansicht stehen aus. Die Teilezahl (6.799) prüft MA-08 auf dem Zielprofil.

## MA-02 · Gelände mit Höhen

4. Dezember 2026. Privater Test-Place `79033653140107`, Wiederherstellungspunkt Version 125 (Stand vor MA-02 mit eingespieltem Höhenplan und geänderter Fahrzeugbergung), Ergebnis als private TeamCreate-Version **134** gespeichert. Höhenplan [ma-02-plan.luau](../../tools/studio/ma-02-plan.luau) als `ServerStorage.ToolRun.MA02Plan`, Builder [build-ma-02-terrain.luau](../../tools/studio/build-ma-02-terrain.luau) als `ToolRun.MA02Terrain`, beide per Prüfsumme (`h*31+byte`) gleich dem Repo. Die 39 Factory-Module sind inhaltlich gleich dem Repo, fünf tragen in Studio ein doppeltes Schluss-Zeilenende. Ablauf im Edit-Datamodel: MA-01 zurückgestellt (`MA01Mode = "revert"`), MA-02 angewendet, MA-01 neu gebaut (6.830 Sichtteile, 986 umgestaltete Greybox-Teile). Regeln: [MAP](../design/MAP.md#höhen-ma-02).

**Ergebnis.** Die 87 Straßensegmente sind in 161 Stücke geteilt (74 neue Teile), die Lieferroute steigt höchstens 6,0 %, die übrigen Straßen 8,0 %. Straßen liegen zwischen −4,49 m (Süd) und +7,74 m (Nord). Terrassen: West 0, Nord 7,74, Markt 2,72, Ost −0,42, Handel −2,35, Privat −3,37, Holz −3,92, Süd −4,49. 46 Häuser stehen auf Sockeln (höchster 2,34 m an der Tischlerei Nord, Hanganschnitt höchstens 0,80 m), 41 Bäume und alle Schilder folgen dem Boden. 94 Mauern an Terrassenkanten (348 m, höchste 3,66 m) und 20 Mauern entlang von Straßen, die auf anderer Höhe in eine Terrasse laufen (65 m, höchste 3,80 m). Roblox-Terrain mit 429 × 429 Säulen in 196 Blöcken, Bach im Süden mit Wasser (−8,6 bis −7,6 m), Hügel ringsum. Drei Werkstattgrundstücke sind auf ihren ebenen Teil zugeschnitten (West bis x −62,25 und ab z −30,25, Ost ab x 96,25, Nord bis x −3 und z −77). `FableWorkshop` und `P02Greybox` liegen in `ServerStorage.MapPrototypes` (per Revert zurückholbar). Laufzeit des Builders 8 bis 10 s.

**Vorprüfung.** Lokal mit der Prüfumgebung (Luau 0.747): Steigungen, Gelände unter jeder Straße, Gelände im Bankett neben Straße und Gehweg, keine frei stehenden Mauern, Terrassen nie über Terrassenhöhe, Zuschnitt von Grundstücken und Höfen (kein Hof wird beschnitten). Vor dem ersten echten Lauf lief der Builder als Trockenlauf in Studio gegen eine Kopie der Stadt in einem ServerStorage-Sandkasten, mit echtem Roblox-API und einer Prüfattrappe statt Terrain: 196 gültige `WriteVoxels`-Blöcke, und `revert` stellte alle 951 Teile exakt wieder her.

**Gefunden und behoben.**

1. Roblox zeichnet die Terrain-Oberfläche einen halben Voxel (2 Studs, 0,56 m) über der einfachen Füllformel, gemessen bei zwölf Füllgraden von 0 bis 1,75. Das Gelände lag dadurch bis 0,25 m über dem Asphalt, und die Höfe verschwanden im Gras. Die Belegung ist jetzt um einen halben Voxel verschoben, auch beim Wasser.
2. Die Terrassen (die alten Grundstücksrechtecke) überlappten Straßen auf anderer Höhe: Nord (Nordstraße und Hintergasse, −1,2 m), West (Nordstraße, +2 m), Ost (Südstraße, +1,8 m) und Markt (Nordstraße, +3,8 m). Das Grundstück Nord schwebte über der Kreuzung, Gehwege lagen bis 1,8 m unter Gelände. Jetzt bekommt eine solche Straße eine Stützmauer entlang ihrer Kante, eine fast ebene Straße behält ihr Bankett, ein Grundstück schrumpft auf seinen ebenen Teil, und die Überblendung am Terrassenrand darf keinen Gehweg mehr verschütten.
3. Eine Aufnahme mit nur kurz versetzter Kamera zeigt das Terrain in grober LOD (scheinbare Nähte über dem Asphalt am Holzweg). Für die Bildprüfung stand die Edit-Kamera deshalb vorher einige Sekunden am Standort. Mit dieser Kamera sind die Ränder gerade und ohne Naht.

**Messung** (Raycasts auf das gezeichnete Terrain, Werte relativ zur Oberkante): Fahrbahnmitte −0,29 bis −0,32 m, Fahrbahnränder höchstens −0,14 m, Lieferhöfe −0,22 m, Marktpflaster −0,20 bis −0,24 m, Grundstücke höchstens +0,06 m an einer Ecke. Gehwege bis auf zwei Kreuzungsecken mindestens 0,02 m unter der Oberkante (Ausreißer +0,15 m Werkstattgasse an der Hauptstraße, +0,14 m Nordstraße am Markt). Keine Straßenkante ohne Gehweg liegt frei; an einer Gehwegecke der Hauptstraße fällt das Gelände in vier Proben 0,81 bis 0,85 m ab.

**Bildprüfung** (Edit-Kamera, Rohbilder lokal): Übersicht, Hauptstraße, Markt mit Mauer zur Nordstraße, Holzweg an der Terrassenkante des Holzlieferanten, Möbelhandel mit Bach, Nordhang mit der Tischlerei Nord, Start-Terrasse West, Tischlerei Ost. Keine schwebenden oder versunkenen Teile, geschlossener Asphalt, Wasser im Bachbett.

**Regression** (je ein frischer Play-Server, Server-Datamodel):

| Lauf | Ergebnis |
| --- | --- |
| `ToolRun.P1005Loop`, `plain`, mit `ToolRun.Drive` | Bestanden in 213 s. Fünf Etappen, 807,0 m, je Zone 12 von 12 Hüllenecken, keine Kontakte, kein Rad neben dem Belag, zehn Soll-Ist-Punkte. Montage 8 und 14 s, Hocker an den Händler für 100, Tisch an den Privatkunden für 112, Ende **172** (Revision 90) wie auf der flachen Karte. |
| `P1005Loop`, `jig` (Start 400) | Bestanden in 207 s mit denselben Fahrwerten. Montage 6 und 10 s, Tisch an den Händler für 140, Hocker privat für 100, Ende **290** (Revision 92). |
| `ToolRun.P1005Rejoin`, Phasen A und B | 14 + 15 Prüfungen bestanden (neuer Scope `P0607_53e84930…`): Vorrichtung, Tischwahl, Guthaben 170, Revision 3 und Tischholz kommen aus dem Speicher, der nächste Kauf ist wieder Tischholz (Guthaben 90). Die Bergung stellt das Gespann an der Start-Werkstatt ab, Pivot 1,02 m über dem Boden. |
| `ToolRun.P0607Rejoin`, Phasen A und B | Bestanden (Scope `P0607_70f07685…`). A belädt das Gespann auf dem Lieferantenhof (−3,85 m) mit zwei Paketen und fährt 7,0 m aus dem Hof. Nach dem Serverwechsel setzt die geänderte [Fahrzeugbergung](../../src/server/VehicleRecovery.luau) es wieder auf diesen Hof: Räder 0 bis 5 mm über der Hofoberkante, Pivot 0,952 m, aufrecht. Beide Anhängerplätze, der Lieferbestand und die Reservierungen sind exakt wiederhergestellt. |

Die gemeldete größte Bahnabweichung (5,5 bis 8,6 m) liegt im Bereich der flachen Karte (P06-02: 5,8 bis 8,7 m) und entsteht beim Start in der Hofmitte. Die Probe [test-p06-07-rejoin.luau](../../tools/studio/test-p06-07-rejoin.luau) stellt Gespann und Avatar jetzt auf die Höhe des Lieferantenhofs statt auf eine feste Höhe, auf flachem Boden ergibt das dieselben Werte.

**Offen.**

- Kreuzungsecken, an denen sich die Böschungen zweier Straßen auf verschiedener Höhe widersprechen (siehe Messung), und Ecken ohne Gehweg mit sichtbarer Erde gehören zu MA-06.
- Hohe Sockel brauchen Treppen (MA-03). Die Mauern sind Teile-Platzhalter aus Kopfsteinpflaster.
- P06-07 Phase C (Ersatzgespann mit Bergungsauflagen) wurde nicht wiederholt.
- `ServerStorage.P02Overview` und alte P02-Prüfskripte beziehen sich auf die flache Karte beziehungsweise auf die archivierten Modelle.
- Teilezahl und Terrain-Leistung prüft MA-08 auf dem Zielprofil. Die Greybox-Schilder schweben weiterhin (MA-05).

## MA-02b · Straßenraum aus Blender

9. Dezember 2026. Privater Test-Place `79033653140107`, Wiederherstellungspunkt Version 134 (MA-02). Auftrag von Jonas: „make sure the grass isnt clipping through the ground, and the junctions and streets still look like shit“, danach „mach mit Blender, nicht mit Roblox“. Paket: [assets/streets](../../assets/streets/README.md). Builder: [build-ma-02b-streets.luau](../../tools/studio/build-ma-02b-streets.luau) als `ServerStorage.ToolRun.MA02bStreets`, Daten [ma-02b-data.luau](../../tools/studio/ma-02b-data.luau) als `ToolRun.MA02bData`. Beide und `ToolRun.P1005Loop` sind per Prüfsumme (`h*31+byte`) gleich dem Repo. Regeln: [MAP](../design/MAP.md#straßenraum-ma-02b).

**Blender-Layout** ([layout.py](../../assets/streets/tools/layout.py), Bericht im Manifest):

- 34 Straßenzüge, 80 Knoten, 18 Kreuzungen.
- Ecken: 53 mit Bordsteinradius, 6 runde Rückecken.
- Bordsteinradius 5,0 m. Verkleinert an drei Stellen: Nordstraße/Hintergasse auf 1,5 m, Zufahrt Handel und Lindenweg auf je 4,0 m.
- 57 Gehwegstreifen und 40 Knickfüllungen.
- Markierungen: 28 Mittelstrichreihen, 25 Zebrastreifen, 4 Haltelinien.

Prüflisten ohne Befund:

- Kreuzungsdeckel außerhalb der Fläche
- Asphalt auf Hofplatten
- Hindernisse im Gehwegband
- sichtbarer Asphalt ohne Kollision
- Gehwegüberlappungen
- fehlerhafte Kreuzungssterne

Das Modell `Strassenraum01` hat 35 MeshParts und 16.386 Dreiecke, mit PBR-Texturen für Asphalt, Platten und Bordstein. Blender-Ansichten: [Übersicht](../../assets/streets/renders/overview.png), [Markt](../../assets/streets/renders/kreuzung-markt.png), [West](../../assets/streets/renders/kreuzung-west.png), [Ost](../../assets/streets/renders/kreuzung-ost.png).

**Gefunden und behoben im Layout:**

1. Lange, spitze Fächerdreiecke an spitzen Kreuzungsnasen gaben streifigen Asphalt. Jetzt kommt die Fläche aus einer eingeschränkten Delaunay-Triangulierung mit 1-m-Raster, die Höhe wird glatt zwischen den Armen gemittelt.
2. Zwischen den nahen Kreuzungen (−64, 5) und (−49, −4) fehlte ein Gehwegstreifen. Ein übersprungenes Fahrbahnband ließ auch die Gehwege aus.
3. An Höfen lagen schmale Asphaltreste auf den Platten. Der Straßenraum wird jetzt an allen Platten auf Straßenhöhe ausgeschnitten: 47 Asphalt-, 99 Platten-, 132 Bordstein- und 6 Markierungsflächen.

**Studio, Kollision und Gelände.** Der Lauf im Edit-Datamodel dauerte 10,6 s:

- Neu: 486 Gehwegplatten und 662 Keile (331 Dreiecke).
- Straßenstücke und Kreuzungsdeckel behalten ihre Kollision und tragen `HiddenGround` (188 Teile).
- Die 158 alten Gehwege verlieren Kollision und Abfrage.

Die Terrain-Messung prüft im 1-m-Raster über der ganzen Stadt (61.425 Punkte). Sie misst Raycasts auf das gezeichnete Terrain unter jeder harten Fläche, ausgenommen die Aufbauten auf den Höfen:

| | vorher | nachher |
|---|---:|---:|
| Punkte über harter Fläche | 13.827 | 14.362 (neue Gehwege und Eckflächen) |
| Terrain über der Oberkante | 4 (bis +0,14 m) | **0** |
| Gras näher als 0,21 m unter der Oberkante | 2.943 | **9** (davon 8 bei 0,20 bis 0,21 m, Gras 0,196 m) |

Der erste Lauf setzte die Randzellen auf 0,22 m unter die Fläche. Damit blieben 88 Graspunkte, fast alle an den Kanten der Werkstattgrundstücke, wo Smooth Terrain die Randzelle mit dem offenen Boden daneben mischt. Mit 0,30 m sind es noch 9. Verändert wurden 6.115 Säulen abgesenkt und 33 angehoben, 2.592 Säulen tragen Erde statt Gras.

**Regression.** Frischer Play-Server, Server-Datamodel. Der Builder lief im Modus `force`: alte Straßenbilder unsichtbar, nur die neue Kollision und `HiddenGround`, also der spätere Endstand ohne das Sichtmodell.

| Lauf | Ergebnis |
| --- | --- |
| `ToolRun.P1005Loop`, `plain`, mit `ToolRun.Drive` | Bestanden in 212 s. Fünf Etappen, 807 m (106,6 / 106,6 / 220,7 / 114,8 / 258,1 m), je Zone 12 von 12 Hüllenecken, keine Hindernisproben, kein Rad neben dem Belag, zehn Soll-Ist-Punkte. Hocker an den Händler für 100, Tisch an den Privatkunden für 112, Ende **172** (Revision 90), gleich wie bei MA-02. |

Die Probe [test-p10-05-loop.luau](../../tools/studio/test-p10-05-loop.luau) nimmt beim Bodentest unter der Ware jetzt auch unsichtbare Teile mit `HiddenGround` an (Repo und `ToolRun.P1005Loop`). Der Lauf `jig` wurde nicht wiederholt, weil er dieselbe Strecke fährt.

**Bildprüfung** (Edit-Kamera, vorher 4 s am Standort, alte Straßenbilder sichtbar, Rohbilder lokal unter `.local/evidence/MA-02b-*.jpg`):

- Gehweg an der Zufahrt West (−114, 4), wo vorher Gras durch den Gehweg wuchs: Die Platten sind frei. Halme des Grünstreifens daneben hängen nur seitlich über die Kante.
- Westrand des Werkstatthofs West (−90, −15): Die Hofplatte ist frei von Gras.

**Upload und Platzierung.**

- Jonas hat den Ordner `assets/streets/exports` freigegeben.
- `Strassenraum01.glb` (7,05 MB) wurde einmal hochgeladen: Operation `eb27ff95-…`, Asset `92769351920643`, Moderation „Approved“ ([import-log.json](../../assets/streets/import-log.json)).
- Per `insert_asset` kam es als Paket nach `ServerStorage.MA02bImport`: 35 MeshParts, 27 Oberflächen mit Textur. Die 8 Markierungs-Meshes sind ohne Textur, wie vorgesehen.
- `apply` mit dem Modell lief in 10,7 s. Danach sind 188 Straßenteile unsichtbar mit `HiddenGround`, die 158 alten Gehwege ohne Kollision und die 417 MA-01-Straßenteile unsichtbar. Die Terrain-Messung bleibt bei 0 und 9 Punkten.
- Hüllenprüfung: Alle 35 MeshParts liegen höchstens 0,75 mm von ihrem Manifest-Platz entfernt, bei Maßstab 25/7 und Pivot im Stadtursprung. Keines hat Kollision, Abfrage oder Berührung.

**Bildprüfung mit dem Modell** (Edit-Kamera, 4 s am Standort, Rohbilder lokal unter `.local/evidence/MA-02b-kreuzung-*.jpg`). Die Kreuzungen Mitte (10, −2), West (die nahen Knoten bei −64, 5 und −49, −4) und Ost (62, −24) zeigen:

- runde Bordsteinecken, durchgehende Platten und Bordsteine
- Zebrastreifen und Mittelstriche
- glatten Asphalt ohne Streifen oder Lücken
- kein Gras auf Fahrbahn oder Gehweg

An der spitzen Nase West sieht man eine kleine Naht, wo Gehwegstreifen und Nasenfläche zusammenstoßen.

**Regression mit Modell.** Nicht wiederholt. Das Modell hat weder Kollision noch Abfrage, und die Spielgeometrie ist dieselbe wie im bestandenen `force`-Lauf.

**Ergebnis.** Als private TeamCreate-Version **140** gespeichert. Version 134 ist der Stand davor. `ToolRun.MA02bStreets`, `ToolRun.MA02bData` und `ToolRun.P1005Loop` sind per Prüfsumme gleich dem Repo.

**Offen.**

- Spielkamera- und Geräteansicht sowie die Dreiecks- und Draw-Call-Bilanz auf dem Zielprofil gehören zu MA-08.
- Die Naht an der spitzen Nase West.
- Laternen, Bänke und Grün am Straßenrand gehören zu MA-06.

## MA-03 · Architektur aus Blender (Zwischenstand)

9.12.2026. Paket und Regeln: [assets/architecture](../../assets/architecture/README.md).

**Eingabe.** Aus Studio (Edit) gelesen: 47 Gebäude in `CityGreybox.Buildings`. Davon kommen 46 mit `Body` in den Baukasten, `Tischlerei_West` ohne `Body` gehört zu MA-04. Je Gebäude: Körperrahmen, Maße, Giebelhöhe aus den Giebelkeilen, MA-02-Sockel und 7 Bodenstrahlen vor der Haustür ([buildings-studio.json](../../assets/architecture/buildings-studio.json)).

**Blender.** Baukasten, Texturen und Export laufen per Skript ([kit.py](../../assets/architecture/tools/kit.py), [textures.py](../../assets/architecture/tools/textures.py), [build_architecture.py](../../assets/architecture/tools/build_architecture.py)):

| Messgröße | Wert |
| --- | --- |
| MeshParts | 40 (33 Materialien, `Trim` in 9 Zellen) |
| Dreiecke | 81.096, je Gebäude 802 bis 4.398, größtes Mesh 7.550 |
| Teile | 999 Fenster, 45 Türen, 4 Ladenfronten, 4 Tore, 27 Kamine, 16 Oberlichter, 41 Podeste mit 22 Stufen |
| Meshprüfung | keine entarteten Flächen, keine doppelten Flächen, keine losen Punkte |
| Treppen | keine Stufe über 18 cm; Treppen enden vor Gehweg, Straße oder Hof |
| GLB | 15,3 MB mit 26 Texturen |

**Bildprüfung in Blender** (Materialansicht und EEVEE mit Sonne, [Marktstraße](../../assets/architecture/renders/marktstrasse.png), [Wohnhäuser](../../assets/architecture/renders/wohnhaeuser.png)):

- Fenster mit Rahmentiefe, Sprossen und Sims.
- Läden, Vordächer auf Konsolen, Markisen.
- Dachüberstand mit Rinne und Fallrohr, Kamine, Sockelband und Quader am Sockel.

Zwei Fehler wurden vor dem Export behoben:

- Das Stehfalzblech war zu fein (3 px), die Falze waren aus der Entfernung unsichtbar. Jetzt sind sie 12 mm breit und haben einen Schatten.
- Die Oberlichter waren hell und ungeteilt. Jetzt sind sie dunkler und haben zwei Sprossen.

**Studio.**

- `ToolRun.MA03Architecture` und `ToolRun.MA03Data` sind per Prüfsumme gleich dem Repo (9.613 Bytes / 518994150 und 5.095 Bytes / 1351879413).
- `run("apply")` ohne Modell meldet „blockiert“ und ändert nichts.
- Ausgangswerte: 9.278 Teile im Workspace, davon 6.290 MA-01-Teile in `CityArt.Houses`. Nach dem Setzen werden es etwa 3.030 sein (−6.290 + 40).

**Blockiert.** Der Upload braucht die Freigabe des Ordners `assets/architecture/exports` durch Jonas (Assistant Settings → MCP Permissions). Der Upload-Dienst hat die Datei abgelehnt, die Sperre wird nicht umgangen. Danach folgen:

1. Upload und Einfügen nach `ServerStorage.MA03Import`.
2. `apply`, Hüllenprüfung und Teilezahl.
3. Bilder aus der Edit-Kamera.
4. Speichern.

## MA-04 · HQ-Serie 1 als Sichtschicht auf der Linie (Zwischenstand)

9.12.2026. Privater Test-Place `79033653140107`, als private TeamCreate-Version **144** gespeichert. Auftrag aus dem MA-Plan: Die HQ-Serie 1 ([assets/hq](../../assets/hq/README.md), seit P10-04 als `ServerStorage.HQ1Import` im Place) legt sich als Sichtschicht auf die Linie. Warenwege, Auflagen und Proben bleiben unverändert. Die Start-Tischlerei als Werkhalle aus Blender (P03-03) ist der zweite Teil von MA-04 und steht noch aus.

**Aufbau.**

- **Stationen.** Der Builder [build-ma-04-line.luau](../../tools/studio/build-ma-04-line.luau) läuft als `ToolRun.MA04Line` mit den Modi `apply`, `revert` und `measure`. Er stellt `Saege01`, `Montagebank01`, `Finishplatz01` und `Packtisch01` in `Workspace.P02LineArt` genau auf die Greybox-Körper von `P02Line`:
  - Drehpunkt ist die Unterseitenmitte des Körpers. Die X-Achse zeigt in Flussrichtung vom Eingang zum Ausgang. Säge und Montage stehen bei 0°, Finish und Packen bei 180°.
  - Bei allen vier Stationen liegt die Bedienseite auf der Seite des Stationsschilds.
  - Die HQ-Auflagen auf 0,90 m treffen die Greybox-Auflagen mit 0 mm Abweichung.
  - 16 Greybox-Teile (4 Körper, 12 Auflagen) werden unsichtbar und werfen keinen Schatten. Kollision, Abfrage und `Transfer` bleiben, der Ausgangszustand steht in `MA04Original`.
  - Kein Kunstteil ist fest. Schilder, Bodenmarken, Lager und Wege bleiben, wie sie sind.
- **Waren.** [WareArt.luau](../../src/server/WareArt.luau) zieht in `WareView.create` jeder Hocker-Ware ihr HQ-Modell als Kindmodell `Art` an:
  - `Holzpaket` erhält `Holzpaket01`, `Bausatz` erhält `Hocker01_Kit`, `Rohhocker` erhält `Hocker01_Raw`, `Fertig` erhält `Hocker01_Finish` und `Karton` erhält `Hockerkarton01`.
  - Die Greybox-Ansicht bleibt als unsichtbarer Körper erhalten: Namen, `WoodPiece`, Schilder, Hülle und Schweißungen. Deshalb messen Proben, Statusschilder und Anhängerplätze dasselbe wie vorher.
  - Der Karton zeigt kein Greybox-Piktogramm mehr, die Chargenschrift bleibt.
  - Der Beistelltisch hat noch keine HQ-Serie und bleibt Greybox.
- **Band.** `BeltRoute.spawn` stellt `Band01_030` für die 0,30-m-Lücke zwischen Säge und Montage auf den Boden. Die Greybox des Bands wird unsichtbar, ihre Anschlusspunkte bleiben. Nur die Puffermarke bleibt sichtbar.
- **Etikettfeld.** `Model:GetBoundingBox` rechnet jedes Teil mindestens 0,05 Studs dick. Das 1,2 mm dünne Etikettfeld an der Vorderkante des HQ-Bausatzes verschob die Box der Ware um 3,2 mm nach vorn, die Mitte also um 0,0115 Studs. Der erste P05-08-Lauf schlug deshalb in Zeile 109 fehl, die Grenze dort ist 0,01 Studs. Seitdem werden dünne Warenteile nach innen auf 0,05 Studs verdickt, die Außenfläche bleibt stehen. Die Probe ist unverändert.

**Proben.** `WareArt`, `WareView`, `BeltRoute`, `ToolRun.MA04Line`, `ToolRun.P1005Loop`, `ToolRun.Drive`, `ToolRun.LineDemo` und `ToolRun.P0901BeltProbe` sind per Prüfsumme (`h*31+byte`) gleich dem Repo.

| Probe | Ergebnis |
| --- | --- |
| Boxvergleich, 5 Hocker-Stufen auf allen 12 Stationsauflagen | 60 Ansichten. Die Box mit `Art` weicht in der Mitte höchstens 0,00003 Studs und in der Größe höchstens 0,00016 Studs von der Greybox-Box ab. Kein dünnes Teil bleibt übrig. |
| [test-p05-08-line.luau](../../tools/studio/test-p05-08-line.luau) | Nach der Etikett-Korrektur bestanden. Vier Gruppen: Ansichten an ihrem Platz, Rückstau, Wiederanlauf, fehlendes Holz. 6 Kartons, Guthaben 17, 17 Schreibvorgänge. |
| `ToolRun.P0901BeltProbe`, Phase `install` | Bestanden: `BELT_INSTALLED`, Guthaben 60, Revision 1, Pufferabstand 0,328 Studs, `RELEASED`. Das HQ-Band ist 0,30 m lang, seine Seitenführung steht 16 mm über der Auflage. Kein Kunstteil ist fest. |
| `ToolRun.P1005Loop`, `plain`, mit `ToolRun.Drive`, Endstand | Bestanden in 212 s:<br>• Fahrt: fünf Etappen mit 807 m, je Zone 12 von 12 Hüllenecken, keine Hindernisproben, kein Rad neben dem Belag.<br>• Ware: zehn Soll-Ist-Punkte, 25 Passproben mit Spalt 0 und kleinstem Rand 0,025 m.<br>• Verkauf: Hocker an den Händler für 100, Tisch an den Privatkunden für 112.<br>• Ende **172** bei Revision 90, gleich wie bei MA-02b. |
| Builder `revert` und erneutes `apply` | `revert` entfernt `P02LineArt` und macht alle 16 Greybox-Teile wieder sichtbar. Danach `apply` erneut: 4 Stationen, 0 mm, 0 feste Kunstteile. |

Die Passproben messen die sichtbaren Teile. Die Hocker-Waren haben jetzt die HQ-Maße. Die Greybox-Maße stehen jeweils in Klammern:

- Paket 0,583 × 0,145 × 0,44 m (0,60 × 0,15 × 0,45 m)
- Bausatz 0,60 × 0,179 × 0,50 m (0,60 × 0,18 × 0,50 m)
- Hocker 0,40 × 0,45 × 0,40 m (gleich)
- Karton 0,459 × 0,509 × 0,459 m (0,46 × 0,51 × 0,46 m)

Nicht einzeln wiederholt wurden P05-04, P05-05, P05-06/07, P06-03 und P06-08. Ihre Prüfungen messen `GetExtentsSize`, den tiefsten Punkt, die `WoodPiece`-Teile und die Schweißungen. Der Boxvergleich zeigt dieselben Boxen. `holdOnCarrier` schweißt alle Nachfahren, also auch `Art`. P10-05 führt jede Stufe über alle vier echten Stationen, die Lager, die Hand und den Anhänger.

**Bildprüfung** (Edit-Kamera, Vorschauwaren nicht gespeichert):

- Die vier HQ-Stationen stehen in der Halle.
- Holzpaket, Bausätze, Roh- und Finishhocker und Karton liegen auf den Auflagen, dazu die Pakete im Rohstofflager und die Kartons im Fertiglager.
- Zwischen den beiden Bausätzen läuft das HQ-Band.
- Die Stufenschilder und Stationsschilder sind unverändert.

**Offen.**

- Der zweite Teil von MA-04, die Start-Tischlerei als Werkhalle aus Blender (P03-03), braucht einen Upload und damit eine Ordnerfreigabe.
- `P1005Loop` im Modus `jig` wurde nicht wiederholt.
- Die Spanngurte am Anhänger liegen auf der Greybox-Oberkante (0,15 m). Das HQ-Paket ist 5 mm niedriger. Der Spalt wird mit dem Fahrzeug in MA-07 bewertet.
- Text auf den Etikettfeldern (`Label_*`), Statuslampe und bewegte Teile (Blatt, Drehteller, Lüfter) kommen mit den Animationen, siehe [HQ-README](../../assets/hq/README.md#nächste-schritte-in-studio).

## MA-04 · Werkhalle West01 aus Blender

15.12.2026 · [Paket](../../assets/workshop/ma04/README.md) · Test-Place 79033653140107, Version 144 im Edit-Modus ausgelesen. Die Unterseite der Bodenplatte liegt mittig bei (47,4 / 0 / 105) m. Das Tor zeigt nach +Z. Blender 5.1.1 exportierte vier Meshes mit 7.852 Dreiecken. Der Rückimport ergab 0 mm Abweichung.

`python tools/tests/ma04-workshop.py` mit trimesh 4.12.2 prüfte die GLB gegen die gemessenen Maße. Das 4 × 4 m große Tor und der Bereich um die vier Stationen sind frei. Die 4,04 m breite Gegenprobe traf 422 Dreiecke. Das vorhandene Schild schneidet 133 Dreiecke am Dach. Am vorgeschlagenen Mittelpunkt (0 / 5,95 / 5,6125) m relativ zur Bodenunterseite sind es null. Beide SurfaceGuis erhalten. Dach, Glas, Kamerasicht, Warenwege und Schild sind nach dem Import im Spiel zu prüfen.

Jonas legte die GLB im freigegebenen Ordner `~/RobloxUploads` ab. SHA-256 `B60331C3E2E4C2A56E81B0EDBDCBBAF8D451BBF18E089A19E9792730BE6C3510` stimmt mit der geprüften Ausgabe überein. Asset `136471114971487`, Revision 1, freigegeben. Die vier MeshParts liegen nach Drehung und Skalierung höchstens 0,046 mm von den Sollhüllen entfernt. Alle sind verankert und ohne Kollision, Berührung oder Abfrage. Die drei Texturzuordnungen sind vorhanden. Glas erhielt die fehlende Tönung und 54 % Transparenz.

Der [Builder](../../tools/studio/build-ma-04-workshop.luau) setzte das Schild vor die Traufe und korrigierte die Schriftstauchung über die CanvasSize beider SurfaceGuis von 800 × 600 auf 1200 × 84. In Studio zeigen beide den Text „Tischlerei West“. [Hofansicht im Spiel](../../assets/workshop/ma04/renders/WestStreet.jpg). [MA04Roof](../../tools/studio/ma-04-roof.client.luau) blendet das Dach lokal bei Kamerafokus in der Halle ab 4,90 m Kamerahöhe bis 5,60 m aus. Im Play-Client mit festen Kamerapositionen geprüft. Von oben war der Transparenzmodifikator 1, innen auf Augenhöhe und außerhalb 0. [Blick von oben](../../assets/workshop/ma04/renders/WestInside.jpg). Bei laufender Demo überschneiden sich einzelne Stationshinweise in der Aufsicht. Das Dach wirft absichtlich keinen Schatten, damit die Linie lesbar bleibt.

**Fehler und Wiederholung.** Der erste P10-05-Lauf `plain` stoppte bei „Montage · Rohhocker“ nach 59 s mit 1,493 m statt höchstens 1,45 m. Die Messung übersprang die unsichtbare, weiterhin kollidierende Bodenplatte. Mit dem vorhandenen Attribut `HiddenGround` maß sie auf dem Boden wieder 1,350 m und 0 m Abstand zur Auflage. Grenzwerte, Messskript und Spielgeometrie blieben unverändert.
