# Quad, zweite Fassung

> **Stand 28.12.2026:** Im Spiel seit [F7](../../../../docs/evidence/F7.md), dort angesehen. Auf einem echten Handy nicht geprüft.

`bash run.sh build.py`, `verify.py`, `render.py <front rear side player ride game steer old backface backrear icon> [Ordner]`. Maße, Anschlusspunkte und Dreiecke stehen im Manifest.

- 25 Meshes, 12.108 Dreiecke (altes Quad: 21 und 23.934). 2,22 m lang, 1,248 m breit, 1,18 m hoch, Bodenfreiheit 0,24 m.
- Nabe 0,30. Alle Anschlusspunkte liegen 5 cm tiefer als im alten Modell: Sitz 0,77, Träger 0,786, Lenkerdrehpunkt 0,69, Griffe 0,985, Kupplung 0,42.
- Lack `Quad_CDB78E`, umfärbbar `Quad_3855FA`. Der Lenker `QuadBar_*` ist bis 46 Grad frei, das Vorderrad dreht um eine Hochachse 5 cm innerhalb der Radmitte. Freier Federweg über alle Rollstellungen: vorn 12,5 cm, bei 32 und 34 Grad Einschlag 11,5 cm, hinten 12,5 cm (`verify.py`).

**Quellen** (nur angesehen, nichts übernommen)
- [Geländequad, Low Poly](https://www.cgtrader.com/3d-models/vehicle/motorcycle/low-poly-offroad-quad-bike-asset-pack): wenige große Facetten, grobe Räder, starker Farbkontrast.
- [Quad mit verstärktem Bügel](https://www.cgtrader.com/3d-models/vehicle/motorcycle/offroad-quad-bike-with-reinforced-bumpers-model-pack): Bügel umrahmt die Lampen, Träger liegen frei.
- Produktfotos von Schlammreifen: schräge Stollen, die über die Schulter greifen.

**Offen**: nur in Blender geprüft. Federbeine bewegen sich nicht mit und sind von vorn kaum zu sehen.
