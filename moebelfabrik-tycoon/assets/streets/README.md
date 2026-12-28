# Straßenraum · MA-02b

> **Stand 28.12.2026:** Teil des Prototyps. Die heutige Karte mit ihren Straßen kommt aus [WM-01](../wm01/README.md).

9.12.2026, Opus 5.5. Auftrag von Jonas: Die Kreuzungen und Straßen sehen schlecht aus und Gras ragt durch den Boden. Die Lösung soll aus Blender kommen, nicht aus Roblox-Teilen. Die sichtbaren Straßen sind deshalb Blender-Meshes. Roblox-Teile dienen nur noch als unsichtbare Kollision. Der Upload dieser Meshes ist freigegeben.

![Übersicht](renders/overview.png)

## Umfang

`Strassenraum01` ist ein Modell aus 35 MeshParts mit 16.386 Dreiecken. Es ist in 3 × 3 Kacheln geteilt, je Kachel gibt es ein Mesh pro Material:

| Material | Inhalt | Dreiecke | Meshes | Studio |
|---|---|---:|---:|---|
| `Asphalt` | Fahrbahnen, Kreuzungsflächen mit Eckradien, Zufahrten | 8.068 | 9 | SurfaceAppearance, Material Asphalt |
| `Paving` | Gehwegplatten 0,5 m, Rückkante mit Schürze 0,45 m nach unten | 3.114 | 9 | SurfaceAppearance, Material Pavement |
| `Kerb` | Bordstein 0,16 m breit, 0,12 m hoch, 25 mm Fase, an Übergängen abgesenkt | 4.812 | 9 | SurfaceAppearance, Material Concrete |
| `Marking` | Mittelstriche ab 6,5 m Fahrbahnbreite, Zebrastreifen an Nebenarmen, Haltelinien | 392 | 8 | Farbe #E6E6DE, SmoothPlastic |

Die Namen haben die Form `Strassenraum01__T<x><z>__<Material>`. Maße, Hüllen und Dreiecke je Objekt stehen in [manifest-strassenraum01.json](exports/manifest-strassenraum01.json).

## Aufbau

- **Grundlage** ist das Straßennetz des MA-02-Höhenplans ([network.json](network.json), erzeugt mit [export_network.luau](tools/export_network.luau)). Es enthält dieselben Stücke und Höhen wie die `RoadSegments` in Studio. Die Höfe, Grundstücke und der Markt ([sites-studio.json](sites-studio.json)) stammen ebenfalls aus Studio.
- **Kreuzungen** ([layout.py](tools/layout.py)). Die Arme werden nach Winkel sortiert, und jede Ecke bekommt eine Form:
  - Bordsteinradius 5 m. Er verkleinert sich bis auf 0,6 m, wenn eine Hofplatte im Weg liegt.
  - Eine runde Innenkante an spitzen Rückecken.
  - Bei Bedarf eine gerade Kante.

  Die Fläche der Kreuzung entsteht als eingeschränkte Delaunay-Triangulierung mit 1-m-Raster. Ihre Höhe wird glatt zwischen den Armen gemittelt, deshalb gibt es keine Fächerstreifen. Hof- und Grundstücksplatten auf Straßenhöhe haben Vorrang: Der Straßenraum wird an ihnen ausgeschnitten.
- **Gehwege und Bordsteine** laufen als Streifen entlang jeder Straßenseite. An den Ecken folgen sie dem Radius. An Zufahrten und Platten enden sie mit abgesenktem Bordstein.
- **Texturen** ([textures.py](tools/textures.py)): kachelbare PBR-Sätze (Farbe, Normal, Rauheit) mit festen Zufallswerten, gleiches Verfahren wie bei [HQ](../hq/README.md).

  | Material | Auflösung | Kachel |
  |---|---|---|
  | Asphalt | 1024 px | 4 m |
  | Paving | 512 px | 2 m, 4 × 4 Platten |
  | Kerb | 512 px | 1 m, Fuge bei u = 0 |

  Die UVs liegen bei Asphalt planar. Bei Gehweg und Bordstein laufen sie entlang der Kante.
- **Prüfungen im Layout** (Bericht im Manifest unter `report`). Alle Listen sind leer:
  - Kein Kreuzungsdeckel ragt aus der Fläche.
  - Kein Asphalt liegt auf Hofplatten.
  - Kein Hindernis liegt im Gehwegband.
  - Jede sichtbare Asphaltfläche hat Kollision.
  - Gehwege überlappen sich nicht.

  Eine Gehwegkürzung gibt es an der Hauptstraße (4,84 m). Drei Eckradien sind verkleinert: Nordstraße/Hintergasse auf 1,5 m, Zufahrt Handel/Südstraße und Lindenweg/Zufahrt Privat auf je 4,0 m.

## Erzeugen

```text
python assets/streets/tools/textures.py                    # Texturen (numpy, Pillow)
Blender: build_streets.py ausführen (siehe Kopf der Datei)  # Meshes, Vorschau, GLB, Manifest, Kollisions-JSON
python assets/streets/tools/export_collision_luau.py       # -> tools/studio/ma-02b-data.luau
```

Die Blender-Quelle ist [strassenraum-v1.blend](strassenraum-v1.blend). Sie enthält die Sammlungen `Strassenraum01` und `Strassenraum01_Preview` mit Platten, Hauskörpern und Boden für die Ansichten. Die Texturen sind relativ verknüpft.

## Studio

Der Builder ist [build-ma-02b-streets.luau](../../tools/studio/build-ma-02b-streets.luau) (`ServerStorage.ToolRun.MA02bStreets` mit `ToolRun.MA02bData`).

**Sichtbar.** Das hochgeladene Modell wird aus `ServerStorage.MA02bImport` geklont, auf 25/7 skaliert, um 180° zurückgedreht und auf den Stadtursprung gesetzt. Es hat weder Kollision noch Abfrage.

**Spielgeometrie.**

- Straßenstücke und Kreuzungsdeckel behalten ihre Kollision, werden aber unsichtbar (`HiddenGround`).
- Die alten Gehwege verlieren Kollision und Abfrage.
- Neu hinzu kommen 486 Gehwegplatten und 662 Keile, entlang des Blender-Layouts:
  - Gehwegnasen an den Ecken.
  - Asphalt außerhalb der alten Greybox an Eckradien und Knicken.

**Gelände.**

- Unter jeder harten Fläche liegt das Terrain 0,25 m tief und trägt kein Gras.
- Randzellen liegen 0,30 m unter der niedrigsten berührten Fläche.

## Upload

9.12.2026: `Strassenraum01.glb` wurde einmal hochgeladen. Es ist Asset `92769351920643`, die Moderation ist „Approved“. Das Protokoll steht in [import-log.json](import-log.json). Nicht erneut hochladen. Das Modell liegt als Paket in `ServerStorage.MA02bImport` und kam wie bei HQ an:

- 1 m = 1 Stud.
- Pivot am Blender-Ursprung, um 180° gedreht.
- Alle 27 Texturen sind vorhanden.

Der Builder setzt eine Kopie in den Workspace. Alle 35 Hüllen liegen dort höchstens 0,75 mm von ihrem Manifest-Platz entfernt. Gespeichert ist das als Place-Version 140.
