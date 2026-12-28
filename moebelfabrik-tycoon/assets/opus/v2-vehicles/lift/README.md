# Lift, zweite Fassung

> **Stand 28.12.2026:** Im Spiel seit [F7](../../../../docs/evidence/F7.md), dort angesehen. Auf einem echten Handy nicht geprüft.

`bash run.sh build.py`, `verify.py`, `render.py <vorn heck seite spieler palette mast masthinten vergleich vergleichheck detail icon>`. Ergebnis: `Lift.glb`, `Lift.blend`, `manifest.json`, `icon.png`, `views/`.

23 Meshes, 10.416 Dreiecke (alt 19 / 4.102). 1,09 × 3,18 × 2,62 m wie bisher. `wheels`, `anchors`, `mast`, `collision` und bis auf `travel` (jetzt 2,4 m) auch `fork` sind unverändert aus `../../r2vehicles/manifest-lift.json` übernommen.

**Einbau**
- `LiftFork_*` (4 Meshes) fährt mit vollem Hub, 0 bis 2,4 m. `LiftMast_*` (3 Meshes) muss mit halbem Hub mitfahren, 0 bis 1,2 m, oberste Kante dann 3,82 m. Die Kette ist eine geschlossene Schlaufe in `LiftMast`, die Enden stecken im Block an der unteren Querstrebe.
- Neu: `LiftBar_1D2126` ist das Lenkrad, `steering` nennt Drehpunkt und Achse. Darf fest bleiben.
- Lack ist wie bisher nur `Lift_FCB739`. Die gelben Streifen am Mast und Dach färben mit um.
- In `tools/studio/build-r201-models.luau` ändern sich `count`, `sumC`, `sumS` und der Mast braucht ein eigenes Gelenk.

**Geprüft:** Rückimport, Gabel und Mast bis 2,4 m, Paletten bei 0,3, 1,2 und 2,4 m in beiden Richtungen, Hinterräder bei 35 Grad und 5 cm Einfedern mit mindestens 18 mm Luft (gemessen 28), keine deckungsgleichen Flächen.
**Offen beim Bau:** nicht in Studio oder auf dem Handy geprüft, am Lkw nicht neu durchgespielt. Den Mast bewegt inzwischen `tools/studio/op01-motion.client.luau`.

**Quellen** (nur angesehen)
- [CGTrader, Low Poly Forklift 01](https://www.cgtrader.com/3d-models/vehicle/industrial-vehicle/low-poly-forklift-01): Mast mit freier Sicht, Kettenrollen, eckiges Dach
- [CGTrader, Stylized Forklift](https://www.cgtrader.com/3d-models/vehicle/industrial-vehicle/stylized-industrial-forklift-3d-model-3d-model): grobe Stollen, Lastschutzgitter mit schrägen Ecken
- [OSHA, Mast and Carriage](https://www.osha.gov/etools/powered-industrial-trucks/types-fundamentals/parts/mast-hydraulic-lift): Aufbau aus Mast, Kette, Zylinder und Gabelträger
