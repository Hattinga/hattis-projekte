# Modellvergleich Astra und Opus 5.6

> **Stand 28.12.2026:** Nur ein Vergleich, nicht im Spiel. `kit.py` wird von mehreren Paketen in [opus](../opus/README.md) geladen und muss bleiben.

22.12.2026. Werkbank mit Ausgabetisch, Industriesäge und Quad, gleiche Motive wie in der [Blender-Studie](../art-study/README.md). Beide Fassungen in derselben Szene mit gleicher Kamera, gleichem Licht und gleichen Rendereinstellungen.

[Werkbank](Vergleich-Bench.jpg) · [Industriesäge](Vergleich-Saw.jpg) · [Quad](Vergleich-Quad.jpg)

| Modell | Dreiecke Astra | Dreiecke Opus | Meshes Astra | Meshes Opus |
|---|---:|---:|---:|---:|
| Werkbank | 6.660 | 11.712 | 20 | 37 |
| Industriesäge | 27.372 | 20.118 | 29 | 34 |
| Quad | 27.720 | 37.442 | 34 | 26 |

Bei Astras Säge zählt der verschmolzene Ausgabetisch mit, im Bild ist er ausgeblendet. Quellen: kit.py, bench.py, saw.py, quad.py. Je Modell eine .blend- und .glb-Datei. Räder, Sägeblatt, Schlitten, Tür und Ausgabefächer sind eigene Teile. Nur in Blender geprüft, kein Studio-Import. Die Bauteilnamen sind noch nicht an das Spiel angepasst.
