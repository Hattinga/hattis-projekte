# Architektur · MA-03

> **Stand 28.12.2026:** Teil des Prototyps. Ein Upload ist nicht belegt, im [MA-Beleg](../../docs/evidence/MA.md) steht er unter MA-03 als blockiert. Die Häuser im heutigen Spiel kommen aus [opus/houses](../opus/houses/README.md).

9.12.2026, Opus 5.5. Auftrag aus dem MA-Plan: Ein Baukasten aus Fenstern, Türen, Ladenfronten, Toren, Dachkanten, Kaminen und Sockeln ersetzt die Teile-Details der Häuser und senkt die Teilezahl. An Sockeln, die über dem Gelände stehen, kommen Treppen dazu. Die Assets stammen aus Blender und erfüllen die Sauberkeitsregeln des MA-Plans.

![Marktstraße](renders/marktstrasse.png)

![Wohnhäuser](renders/wohnhaeuser.png)

## Umfang

`Architektur01` ist ein Modell aus 40 MeshParts mit 81.096 Dreiecken. Es enthält die Details aller 46 Stadtgebäude, einschließlich Läden, Hallen und Möbelhandel. Nicht enthalten ist `Tischlerei_West`: Die begehbare Start-Halle kommt in MA-04.

| Teil | Anzahl | Aufbau |
|---|---:|---|
| Fenster | 999 | Rahmenring 8 cm breit und 6 cm tief, Glas 12 mm vor der Wand, Sprossenkreuz bei den Wohnhäusern, Steinsims; Läden auf jedem dritten Haus wie in MA-01 |
| Türen | 45 | Rahmen, Blatt mit zwei Füllungen, Griff; Vordach in Dachfarbe auf zwei Stahlkonsolen; Hallentür mit Stahlrahmen |
| Ladenfronten | 4 | Schaufenster mit Stahlrahmen und Brüstung, Tür, Markise mit Volant |
| Tore | 4 | Sektionaltor 4,0 × 3,6 m, sechs Paneele, Signalband, Griff, Stahlzarge |
| Dächer | 46 | zwei Platten mit Gehrung am First, Ziegel- bzw. Blechoberseite, Untersicht, Stirnbrett, Ortgang, Firstkappe, Rinnen und Fallrohre |
| Kamine | 27 | Ziegel, Steinkappe, Stahlaufsatz |
| Oberlichter | 16 | Glasstreifen auf Stahlrahmen, zwei Sprossen |
| Sockel | 46 | Putzsockel 0,5 m (Wohnhäuser) bzw. Ziegelsockel 1,0 m (Hallen), um Öffnungen geteilt; Quaderverkleidung auf dem MA-02-Sockel |
| Treppen | 41 Podeste, 22 Stufen | Podest 0,6 m vor jeder Haustür, Stufen 30 cm tief und höchstens 18 cm hoch bis zum Gelände davor; sie enden vor Gehweg, Straße oder Hof |

Pro Gebäude sind es 802 bis 4.398 Dreiecke. Die Maße und Regeln entsprechen MA-01: Fensterreihen, Abstände, Türplätze, Ladenfronten, Tore, Dachneigung und Farben verwenden dieselbe Saat (`hash` und `pick` aus [build-ma-01-townscape.luau](../../tools/studio/build-ma-01-townscape.luau)).

## Materialien

Ein Mesh je Material und Kartenzelle. Jedes Gebäude liegt ganz in einer Zelle. `Trim` ist in 3 × 3 Zellen geteilt, damit kein Mesh mehr als 12.000 Dreiecke hat. Alle anderen Materialien sind ein Mesh.

| Gruppe | Materialien | Studio |
|---|---|---|
| Texturiert (PBR, 512 px je Meter, Kachel 1 m) | `RoofRed`, `RoofDark`, `RoofBrown`, `RoofOrange` (Pfannen, MA-01-Dachfarben), `RoofSlate`, `RoofMetalGrey/Red/Green` (Stehfalz alle 0,5 m), `Brick`, `Plinth` (Quader 0,5 × 0,25 m), `Stone`, `Socle` | SurfaceAppearance aus dem GLB |
| Flach (MeshPart-Farbe, ART-Vertrag) | `Trim`, `Glass`, `Skylight`, `Steel`, `Metal`, `Gate`, `Orange`, `WoodDark`, `Shutter1`–`4`, `Door1`–`5`, `Awning*` | Farbe und Roblox-Material aus der Tabelle im Builder |

Die Farben der Läden, Türen und Markisen sind die MA-01-Paletten. Die Wände bleiben die Greybox-Körper und -Giebel mit den MA-01-Putzfarben. Sie sind Spielgeometrie und ändern sich nicht.

## Aufbau

- **Eingabe** ist [buildings-studio.json](buildings-studio.json), aus Studio gelesen. Sie enthält für jedes Gebäude:
  - Körperrahmen relativ zum Stadtursprung, Breite, Höhe, Tiefe und Giebelhöhe.
  - Den MA-02-Sockel.
  - Den Boden vor der Haustür: 7 Strahlen von 0,3 bis 4,0 m mit Art der Fläche (Gelände, Gehweg, Straße, Hof).
- **Baukasten** ([kit.py](tools/kit.py), reines Python): Jedes Teil ist ein Mesh mit Tiefe. Flächen, die an der Wand liegen, entfallen, weil sie nie sichtbar sind. Die Teile liegen auf der Wand, sie durchdringen sie nicht. Der Giebel steht wie in MA-01 6 cm vor. Die Sockelbänder stoßen an den Ecken stumpf aneinander.
- **Texturen** ([textures.py](tools/textures.py)): kachelbar mit festen Zufallswerten, gleiches Verfahren wie bei den Straßen. Die Farbvarianten eines Dachtyps teilen sich Normal- und Rauheitskarte.
- **Prüfungen** (im Manifest unter `meshCheck` und `report`): Kein Mesh hat entartete Flächen, doppelte Flächen oder lose Punkte. Keine Treppe hat eine Stufe über 18 cm.

**Abweichung von der Sauberkeitsregel:** Die Kanten sind nicht gefast. Bei Teilen unter 10 cm Breite würde eine Fase die Dreieckszahl etwa verdreifachen. Die Normalen sind ab 30° hart. Ob das aus der Spielkamera stört, wird in MA-08 bewertet.

## Erzeugen

```text
python assets/architecture/tools/textures.py               # Texturen (numpy, Pillow)
python assets/architecture/tools/kit.py                    # Bericht ohne Blender (optional)
Blender: build_architecture.py ausführen (siehe Kopf)      # Meshes, Vorschau, GLB, Manifest
python assets/architecture/tools/export_manifest_luau.py   # -> tools/studio/ma-03-data.luau
```

Die Blender-Quelle ist [architektur-v1.blend](architektur-v1.blend). Sie enthält die Sammlungen `Architektur01` und `Architektur01_Preview` mit Wänden, Giebeln, Sockeln und Boden für die Ansichten. Die Texturen sind relativ verknüpft. Die GLB hat 15,3 MB.

## Studio

Der Builder ist [build-ma-03-architecture.luau](../../tools/studio/build-ma-03-architecture.luau) (`ServerStorage.ToolRun.MA03Architecture` mit `ToolRun.MA03Data`). Er setzt das hochgeladene Modell aus `ServerStorage.MA03Import` wie den Straßenraum: Klon, Skalierung 25/7, 180° zurückgedreht, auf den Stadtursprung gesetzt, ohne Kollision, Abfrage und Berührung.

Die MA-01-Teile in `CityArt.Houses` (6.290 Teile) wandern nach `ServerStorage.MA03ArchivedHouses`. `run("revert")` holt sie zurück. Ohne Modell meldet `run("apply")` „blockiert“ und ändert nichts.

## Upload

Ausstehend. Der Ordner `assets/architecture/exports` ist noch nicht für Uploads freigegeben (Assistant Settings → MCP Permissions). Nach der Freigabe wird `Architektur01.glb` einmal hochgeladen, als Paket nach `ServerStorage.MA03Import` eingefügt und mit dem Builder gesetzt.
