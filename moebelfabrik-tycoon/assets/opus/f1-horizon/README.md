# F1 · Horizont (D1, D2)

> **Stand 28.12.2026:** Eingebaut mit [F1](../../../docs/evidence/F1.md) (Version 366), auf einem echten Handy nicht geprüft. Wiesen und Hügel haben seit [f7-ground](../f7-ground/README.md) neue Meshes.

Weiche Hügel und Wälder statt der steilen Kegel, im Norden die Großstadt mit drei gesperrten Straßen. `F1_HorizonNear.glb` und `F1_HorizonFar.glb` in `~/RobloxUploads`, Weltmeter wie WM-01.

| | entfällt | neu |
|---|---:|---:|
| Meshes | 354 | 362 (Near 172, Far 190) |
| Dreiecke | 151.891 | 176.283 (davon 44456 alte Pflanzen, neu abgelegt) |

**Grenze:** Unverändert bleibt der Boden für x −392 bis 392, y −288 bis 272, dazu x −8 bis 64 bis y 312 (Villa Heide). Der Holzzaun mit unsichtbarer Wand steht 2 m weiter innen.

**Straßen:** A nördlich der Wendeschleife (75, 224), B östlich von (377, 49), C westlich von (−355, 99). Navigation und Verkehr kennen sie nicht, dort ist nichts zu ändern.

## Einbau

1. `remove.luau` in Edit: zählt nur, mit `APPLY=true` entfernt es (354 Meshes, 151 Stammkörper, 1 Stamm, 2.054 Bodenkeile).
2. Beide GLBs einlesen und wie bisher mit `op01-install.luau` setzen. Keine Kollision, kein Schatten.
3. Far als eigenes `Model` mit `ModelStreamingMode = Persistent` (Zielradius ist 1024 Studs, Skyline und Bergketten liegen 1.300 bis 4.000 Studs entfernt). Near bleibt Default.
4. 47 Quader aus `collision` im Manifest, unsichtbar, `CanCollide` an, `CanQuery` aus.
5. `Land` und `Edge` tragen Vertexfarben, `FFA126` ist Neon.

`build.py` baut, `land.py` enthält Maße und Höhen, `check.py` prüft, `render.py` macht die Ansichten. `remove.luau` und `manifest.json` entstehen beim Bauen.

Offen: Import, Leistung und Dunst in Studio. Der Fluss endet bei x ±560 am Hang, aus dem Ort nicht zu sehen.
