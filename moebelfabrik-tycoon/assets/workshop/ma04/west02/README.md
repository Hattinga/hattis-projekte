# Werkstatt West · zweite Fassung

> **Stand 28.12.2026:** Letzte Halle des Prototyps, siehe [MA-04T](../../../../docs/evidence/MA04T.md). WM-02 schaltet dieses Spiel ab, die heutige Halle kommt aus [opus/plot](../../../opus/plot/README.md). Die Befehle unten gelten für Blender 5.1, mit 5.2 nicht geprüft.

[Roblox-Ansicht vom Hof](renders/West02Main.jpg) · [Produktionslinie im Playtest](renders/West02Top.jpg) · [Blender-Vorschau](renders/Morgenrot.png)

Die zweite Fassung ersetzt West01 als Startwerkstatt. Die zwei versetzten Dachflächen, die hohen Fenster und das Sonnenschild bilden den Endausbau. Der Spieler beginnt mit einem leeren Hof.

## Nachbau

Aus diesem Verzeichnis mit Blender 5.1.1 im Hintergrund starten.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe' -b -t 6 --factory-startup --python-exit-code 1 -P tools/build.py
```

[Generator](tools/build.py) und [Innenausbau](../west_fittings.py) erzeugen [Blender-Quelle](West02.blend), [Export](exports/West02.glb), [Messdaten](manifest.json) und Ansichten. Der Schalter `-- --upload-export` schreibt neue Upload-Ausgaben direkt nach `~/RobloxUploads`. Die vorhandene Revision nicht nochmals hochladen.

## Übergabe

Roblox-Asset `103489759885233`, Revision 1, Original in `ServerStorage.West02`. Die Maße verwenden Meter ab Unterseite der Bodenplatte, mittig, mit Y nach oben und +Z zum Hof. 18 × 10 m Bodenfläche, 4 × 4 m Tor, höchste Dachkante 9,93 m. Die sieben Meshes enthalten 12.156 Dreiecke. Die Rückimportprüfung ermittelte 0 mm Abweichung. GLB SHA-256 `E19C61D41C47A31FE34E79A54FC678541D43D58C593A512EADFA5D48706F8870`.

[Studio-Builder](../../../../tools/studio/build-ma-04-west02.luau) als `ServerStorage.ToolRun.MA04West02`. Er setzt das vorhandene Paket auf den Ursprung der Bodenplatte und dreht die Importachsen um 180°. Kein Mesh übernimmt Kollision, Berührung oder Abfrage. Der Schriftzug auf der Blender-Tafel bleibt ein Roblox-Text. Die alte Ansicht liegt in `ServerStorage.West01Archive`.

Stufen und Testbedingungen stehen im [Prüfbeleg](../../../../docs/evidence/MA04T.md).
