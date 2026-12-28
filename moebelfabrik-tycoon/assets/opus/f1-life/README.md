# F1 · Leben auf der Karte

Kleine Szenen an den fünf Fabriken, am Wasserturm und auf leeren Wiesen, versteckte Überraschungen und Baustellendetails auf dem leeren Hof. Eingebaut mit [F1](../../../docs/evidence/F1.md).

- `build.py` baut zwei Pakete: `F1_Life` (Welt) und `F1_LifePlot` (ein Hof, sechsmal verwendet). Die GLBs landen in `~/RobloxUploads`.
- Inhalt: `yards.py` Fabrikhöfe, `parks.py` Wasserturm und Wiesen, `plot.py` leerer Hof, `things.py` einzelne Gegenstände, `base.py` gemeinsame Hilfen.
- `check.py` prüft, `render.py` macht die Bilder in `views/`.
- Einbau: `life.luau` und `plot.luau` in [f1-install](../f1-install/README.md).

Der Einbau von F8 hat Teile davon versetzt oder entfernt ([f8-ground](../f8-ground/README.md), [f8-yard](../f8-yard/README.md)), zum Beispiel `LifeRim`.
