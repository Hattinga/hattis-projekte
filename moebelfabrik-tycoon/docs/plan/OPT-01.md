# OPT-01 · Optimierung nach QA-01

Der Lead sichert den geprüften Endausbau und legt Zielgeräte und Leistungsbudgets vor der ersten Änderung fest. Studio und Gameplay bearbeiten jeweils den größten gemessenen Engpass. QA wiederholt dieselben Szenarien auf PC und einem echten schwächeren Mobilgerät.

1. Je fünf Kalt- und Warmstarts mit und ohne Überspringen messen. Zeit bis zum sichtbaren Hof, bis zur ersten wirksamen Eingabe und bis zum vollständigen lokalen Aufbau getrennt erfassen. Den langsamsten Fall dokumentieren.
2. Leeren Hof, volle Fabrik, Stadtfahrt und sechs belegte Höfe unter Produktionslast vergleichen. Median und 95. Perzentil der Framezeit, Spitzen beim Nachladen, Speicher, Netzwerkverkehr und Server-Physikzeit erfassen.
3. Anhand der Messung Streaming, Sichtweiten, Mesh- und Texturkosten, Schatten, Kollisionskörper, Förderbänder, Mitarbeiterpfade und HUD-Aktualisierungen optimieren. Jede Änderung einzeln vergleichen und bei Verschlechterung zurücknehmen.
4. Eine längere Sitzung mit wiederholtem Beitritt, Hofwechsel und Fahrzeugbergung auf Speicherwachstum und verwaiste Verbindungen prüfen. QA wiederholt T01–T12, besonders Warenbestand, Fahrbarkeit und Ladebildschirm.

Abnahme erst mit Vorher-/Nachher-Tabelle je Gerät, erreichten Budgets, dokumentierten Abweichungen und bestandenem Regressionstest. Der Ladebildschirm selbst zählt nicht als Beschleunigung.
