# F8_Yard · Straßen und Modelle des neuen Hofs
Reihenfolge: `bash run.sh build.py`, `drives.py`, `verify.py`, Bilder mit `views.py` und `views_drives.py -- Heide Sued:top`. Maße kommen aus `docs/plan/f8-hof/strassennetz.json`.

- `F8_Yard.glb`: Yard, Lines, Fence, Posts, Plants, KPath, Site_H2, Site_H3, Site_H4, Site_Z, Site_K, Extras, alles fertig an seinem Platz.
- `F8_Props.glb`: Auto, Silo, Filter, Container, Fahne, Holz, Baubüro, Haufen, Absperrung, Zaunfeld einzeln um den eigenen Ursprung.
- `F8_Drives.glb`: nur die weißen Linien der Zufahrten, 12 mm über dem Asphalt aus `f8-ground`. Ändert sich der Boden, `drives.py` neu starten.
- `manifest.json`: Gruppen mit Meshes und `solids`, dazu `props` und `drives`. z = 0 ist die Höhe des Hofs.

Hinweise zum Einbau
- Die Markierungen vor den Toren des Lagers gehören zu `Dock1` und `Dock2`.
- `Yard_505961`, `Yard_5A636B` und `Yard_464E57` brauchen das Material Asphalt samt Farbausgleich aus `f2-install/ground.luau`.
- Höhen: Asphalt 22 mm, Flicken, Bordstein und Gehweg 30, Fugen 38, Linien 40, Linien und Weg auf dem Gehweg 46. Unter den Hallen 17,5, unter Lager und Möbelmarkt 30, damit deren Böden darüber liegen. Der Spielcode legt mit `Yard` einen unsichtbaren Boden auf 22 mm (`V.ASPHALT`), damit Füße und Reifen auf dem Asphalt stehen.
- Torpfosten und Schildwand gehören jetzt zu `Fence`, nicht mehr zu `Yard`.
- `Site_*` verschwindet mit dem Kauf der passenden `*Base`. `Extras_Guest` passt erst zum Möbelmarkt.
- `_3855FA` und `_185ACE` nehmen die Firmenfarbe an.

Eingebaut am 26.12.2026, Reihenfolge im Bearbeitungsmodus
1. `../f8-ground/install.luau` mit `PLOT_GROUND=false`, IDs dort im README.
2. `plot-base.luau` nimmt altes Gras und Ränder weg, `move-plots.luau` rückt die sechs Höfe, `plot-earth.luau` zieht die Baustellenerde auf die neue Größe und legt sie in `OPEarth`.
3. `node install.mjs <ID>` und `node install-drives.mjs <ID>` geben den Einbau aus. IDs: F8_Yard 102328781968026, F8_Drives 78957222255155.
4. `node install.mjs solids` schreibt `wm02-yard-solids.luau`.
5. `../f8-ground/check-place.luau` tastet Höfe und Zufahrten ab.

Offen
- Flimmern aus der Ferne und Bildrate auf einem echten Galaxy A06.
