# F8_Ground · Weltboden für die größeren Höfe
Boden, Böschung, Zufahrten, Bepflanzung und versteckte Körper rund um die sechs Höfe (100 × 112 m).

## Koordinaten
- Alles hier ist Welt, in Blender-Metern: x nach Osten, y nach Norden, z nach oben.
- Studio (Studs) = `(4600 + x/0.28, z/0.28, -y/0.28)`.
- Hofpunkt (u, v) zu Welt: `Ursprung + (u·cos a − v·sin a, u·sin a + v·cos a)`. Der Hof reicht von u −50 bis 50 und v −55 bis 57, der Ursprung ist also nicht die Mitte. Ursprung, Höhe und Drehung a: `plan.py`.

## Reihenfolge
1. Bauen: `bash run.sh ground.py`, dann `export.py`, `objects.py`, `geo.py`, danach `node make_install.mjs`. Prüfen: `verify.py` und `verify_fence.py`, Bilder: `views.py -- West Heide …`.
2. `F8_Ground.glb` und `F8_Objects.glb` hochladen, IDs oben in `install.luau` eintragen.
3. `install.luau` im Bearbeitungsmodus mit `DRY=true` starten, dann mit `DRY=false`. Es prüft zuerst alles und nimmt einen gescheiterten Umbau zurück. Ein zweiter Lauf bricht ab.
4. Die Hofmodelle verschiebt das Skript nicht.
5. Danach in `f8-yard` `drives.py` neu starten, der Boden in Sued ist neuer als `F8_Drives.glb`.

## Dateien
- `ground.json`, `objects.json`: jedes Mesh mit alter und neuer Lage, dazu Pflanzen, Stämme, Körper und Kartenzaun.
- `collision.json`: neue Fahrfläche als Dreiecke in Metern, wie in `wm02-ground.luau`. `install.luau` baut daraus die Keile unter `WMGround.F8`.
- `check.json`: letztes Prüfergebnis. `install.template.luau` ist die Vorlage, nur dort ändern.

## Was sich ändert
- Boden: 71 Meshes neu, 2 entfallen (`Ground_04_04_Yard_BBBDB7`, `Ground_05_06_Yard_BBBDB7`). Umgebung: 132 neu, 2 entfallen.
- Sued: Häuser 30 und 82 samt Einfahrten weg, Einmündung 12 m breit. Heide: Kartenzaun nach Norden ausgebeult.
- Fahrfläche: 3.962 Keile raus, 9.028 rein.
- Hofmodelle, alte Bodenteile raus: `Grass_5F8A3C`, `Ground_C6C9C3`, `LifeGround_*`, `LifeTrack_*`, `LifeRim`, `WestEdge` und `Site_*` mit ihren Körpern (`Pallet`, `SiteFence`, `SiteBoard`, ein `Heap`). Abschalten mit `PLOT_GROUND=false`.

## Gut zu wissen
- Die Fahrfläche ist gröber als das sichtbare Netz, wie bisher. Der Hof passt genau, die Zufahrt auf rund 1 cm, auf der Böschung sind es meist unter 5 cm, an einzelnen Stellen bis 44 cm.
- Heide: Zwischen Hofzaun und Gehweg ist nur rund 1 m Platz, dort steht eine bis 72° steile Grasböschung (u −50 bis −24). Sie liegt hinter dem Zaun.
- Ohne `LifeGround` liegt auf dem leeren Hof nur noch die glatte Betonfläche, bis `Yard` gekauft ist. `LifeSite_*` und `Survey_*` bleiben.

## Eingebaut am 26.12.2026
- F8_Ground 123050817733254, F8_Objects 90116166702256, mit `PLOT_GROUND=false`. Alte Bodenteile der Hofmodelle räumt `f8-yard/plot-base.luau` weg.
- `check-place.luau` findet auf allen sechs Höfen und Zufahrten keine Löcher und keine Hindernisse. Bei Muehle trifft ein Strahl genau auf der Naht x 28 zwischen zwei Dreiecken daneben, 2 cm daneben ist alles geschlossen.

## Offen
- Fahrgefühl und Bildrate auf einem echten Galaxy A06 mit 5.066 zusätzlichen Keilen.
