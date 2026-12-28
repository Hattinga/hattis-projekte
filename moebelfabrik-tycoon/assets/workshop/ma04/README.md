# MA-04 · Tischlerei West 01

Historische erste Fassung. Der spielbare Ausbau verwendet [West02](west02/README.md). Der Befehl unten gilt für Blender 5.1, mit 5.2 nicht geprüft.

15.12.2026 · Blender 5.1.1 · Roblox-Modell `136471114971487` im privaten Test-Place. Die frühere Vergleichswerkstatt im Elternordner bleibt separat.

![Hofansicht](renders/West.png)
![Innenraum](renders/Innen.png)

## Maße und Einbau

[Quelle](West01.blend) und [GLB](exports/West01.glb) verwenden Meter. Ursprung mittig unter der Bodenplatte, Blender Z oben, Front −Y. GLB und [Manifest](manifest.json) verwenden X/Y/Z mit Y oben, Front +Z. Min und Max stehen je Mesh in lokalen Metern. An der Mitte der vorhandenen Floor-Unterseite ausrichten, 0,28 m je Stud. Keine eigene Kollision, Abfrage, Berührung oder Interaktionsmarker. Greybox-Körper als unsichtbare Spielflächen beibehalten.

Der Boden misst 18 × 10 × 0,20 m. Wandachsen bei X ±9 und Z ±5 m, Stärke 0,25 m, Oberkante 5,70 m. Lichter Durchgang mittig 4 × 4 m ab Bodenoberkante. Dachneigung 40 %, Stehfalze, Firstkappe und Ortgang. Sparren liegen auf Keilen über dem Ringholz. Hülle einschließlich Dach 18,92 × 11,18 m, Firsthöhe 8,168 m. Die Anschlussdetails orientieren sich an P03-03, die Maße an der bespielbaren Halle aus P02-03R.

| Mesh | Dreiecke | Oberfläche |
|---|---:|---|
| Hall_Core | 4.168 | Putz, Stahl, Boden und lackierte Flächen über Farbpalette |
| Hall_Glass | 480 | Blau getönt, Deckkraft 46 % |
| Hall_Timber | 744 | HQ WoodBench, 512 px je 0,5 m |
| Roof_Shell | 2.460 | Gemeinsame Dachgruppe mit eigener Palettenzuordnung |

Bei Blick von oben blendet [MA04Roof](../../../tools/studio/ma-04-roof.client.luau) nur Roof_Shell für die lokale Kamera aus. Das vorhandene Schild bleibt an der Traufe. Schildmitte lokal (0 / 5,95 / 5,6125) m. Das GLB enthält weder Text noch Leuchten für die Vorschau. Die drei Flächenlichter und die Sonne dienen nur den Renderings.

## Nachbau und Prüfung

Aus diesem Ordner mit Blender 5.1 und dem benachbarten HQ-Textursatz ausführen.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe' -b -t 6 --factory-startup --python-exit-code 1 -P tools/build.py
```

Der Standardlauf erzeugt die lokale Prüfausgabe. Für einen neuen Upload-Export `-- --upload-export` an den Blender-Aufruf anhängen. Die GLB entsteht dann direkt in `~/RobloxUploads`. Eine dort vorhandene West01.glb bleibt geschützt. Der Generator lädt keine Dateien hoch.

Der Generator prüft die konvexen Rohkörper vor dem Fasen paarweise auf Volumenüberschneidung, den Torraum einschließlich einer absichtlich blockierten Gegenprobe und geschlossene, konsistent orientierte Kanten. Kontaktflächen zwischen bündig stoßenden Bauteilen bleiben innen erhalten. Gewichtete Normalen, je ein Mesh pro Material. Die einfarbigen Palettenfelder haben keine sichtbare Texturstruktur.

Rückimport in eine eigene Szene mit vier Meshes und unveränderter Dreieckszahl. Beidseitiger Abstand der jeweils nächsten Eckpunkte 0 m bei allen vier Meshes. Insgesamt 7.852 Dreiecke, mit der HQ-Schätzung rund 56.252 Dreiecke und 90 MeshParts. Die tatsächliche Spielsituation bleibt in Studio zu messen. [Spielansicht vom Hof](renders/WestStreet.jpg) · [Kameraprobe von oben](renders/WestInside.jpg)

## Studio

Das Original liegt in `ServerStorage.West01`. Der [Builder](../../../tools/studio/build-ma-04-workshop.luau) liegt als `ServerStorage.ToolRun.MA04Workshop` vor. Auf dem privaten Test-Place im Edit-Modus `require(game.ServerStorage.ToolRun.MA04Workshop:Clone())("measure")` aufrufen. Mit `"revert"` wird die alte Ansicht samt Schild wiederhergestellt. `"apply"` setzt das Modell erneut. Die 180°-Drehung gleicht den GLB-Import aus. Die Kollision bleibt auf den sieben vorhandenen Bauteilen. Die Bodenplatte behält mit `HiddenGround` die Bezugshöhe für Waren. Der Kamera-LocalScript gehört in `StarterPlayer.StarterPlayerScripts.MA04Roof`.

Die Spieltests und verbleibenden Grenzen stehen im [Prüfbeleg](../../../docs/evidence/MA.md#ma-04--werkhalle-west01-aus-blender).

[Seitenansicht](renders/Giebel.png) · [Traufe](renders/Traufe.png) · [Dach ausgeblendet](renders/Einblick.png)
