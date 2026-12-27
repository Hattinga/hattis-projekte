# R1-01 auto: Tischautomatik, Paletten, Hochband, Büro

`bash run.sh` baut, exportiert und importiert zurück. `run.sh check.py` prüft, `run.sh view.py -- <Ansicht>` und `run.sh icons.py -- <Name>` rendern. GLB: `~/RobloxUploads/OP_Auto.glb`, Rahmen `plot`, Maße nach `docs/design/R101.md`. Neu, ersetzt nichts.

- Zahlen: `manifest.json` (125 Meshes, 27.712 Dreiecke, größtes Mesh unter 10.000).
- Geprüft (`check.json`, 236 Prüfungen, 0 Fehler): Reimport, Flackern, Warentunnel 0,8 × 0,7 m, Halle, Gruppen untereinander, Drehteile in 12 Stellungen, Hocker- und Stuhlplätze (Schleifen bis Packen), Fahrgasse. Dazu `motion.py`: die Wege der bewegten Köpfe, ohne Berührung. In Studio angesehen, siehe [F15](../../../docs/evidence/F15.md).

Einbau
- `install.mjs` tauscht die Meshes in `ServerStorage.OP_Plot`. Die Köpfe der Maschinen sind eigene Meshes, `op01-machine.luau` fährt sie: sägen, schleifen, montieren, lackieren, packen.
- `collision` je Gruppe: `[x, y, Breite, Tiefe, Höhe, Unterkante]`. Die Maschinen sind volle Blöcke. Ware ohne Kollision bewegen.
- `spin` nennt Achse (Blender) und Mitte. Die Achse ist immer die längste Kante der Meshbox. Auch `TSaw1`, `TSand1`, `TAsm1`, `TPaint1`, `TPack1` haben Drehteile.
- `anchors`: Bandhöhe 0,90, Hochband 2,60, Paletten 1,20 × 1,00 × 0,144 m. Holzpalette liegt auf dem Hubtisch bei z 0,302.
- Lampen sind eigene Meshes (`…LampG_10B673`, `…LampY_FFBF50`, `…LampR_E5484D`), Material Neon.
- Die Wand bleibt geschlossen. Ware an den Luken zwischen x -7,4 und -6,8 ausblenden oder durchschieben.
- Füße stehen 5 mm im Boden (0,025 innen, 0,022 außen).

Abweichungen und offen
- Hochband 0,60 m breit statt 0,80, sonst stößt es an den Aufzug bei x -15,8. Kartons dort höchstens 0,50 m breit.
- Drittes Hubgerüst bei (-15,2 / 12,2) senkt die Kartons auf das Rückband. Plattformen der Aufzüge gehören zu `TLink0` und sind nicht einzeln beweglich.
- Wende mit eckigen Ecken bei x -34. Das Rückband sperrt den Weg zur Rückwand von x -34 bis zur rechten Wand.
- Die Fertigpalette ist nur ein Bodenrahmen, zwischen Bandende (-5,9) und Palette bleibt eine Lücke von 0,6 m.
