# F7 · Weiche Wiesen und Hügel

Dieselbe Oberfläche wie vorher, aber mit weichen Normalen, damit Dreiecke im Licht nicht mehr auffallen. Die Höhen bleiben gleich. Im Spiel seit [F7](../../../docs/evidence/F7.md). Rund um die Höfe gilt seit F8 der Boden aus [f8-ground](../f8-ground/README.md).

- `bash run.sh build.py` baut, `verify.py` vergleicht mit dem Boden davor (`check.json`), `views.py` macht die Bilder.
- `source.py` liest den alten Boden aus `wm01` und `f1-horizon`.
- `install.luau` tauscht nur die Meshes, alle Eigenschaften der Teile bleiben.
- `old-meshes.json` ist eine Eingabe für `build.py`. `old-ids.txt` hält die Mesh-Nummern vor dem Tausch fest, um ihn zurücknehmen zu können.

`Ground.blend` ist eine Eingabe für `f8-ground`.
