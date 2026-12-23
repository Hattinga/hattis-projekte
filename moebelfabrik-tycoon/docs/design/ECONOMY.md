# Wirtschaft

> Mess- und Entwurfsreferenz aus dem Prototyp. Für neue Aufgaben gilt die [aktuelle Fachplanung](HANDEL.md).

Der Betrieb verdient Spielgeld mit gelagerten Möbeln, die der Spieler an Käufer ausliefert. Der [Spielkern](CORE.md) beschreibt den Warenfluss und die Entwicklung von Handarbeit zu Personal und Förderbändern.

## Einkauf und Lagerproduktion

- Der Lieferant zeigt Materialtyp, Menge und Preis. Gekaufte Ware steht dort zum Verladen bereit. Das Fahrzeug bringt sie in das Rohstofflager der Fabrik.
- Der Spieler wählt das aktive Möbelrezept. Eingänge, Stationskapazität und Platz am Ausgang bestimmen, wann die Linie produziert. Fertige Möbel stehen bis zum Verkauf im Fertigwarenlager. Der Produktionsstart ist unabhängig von Käufern.
- Rohstoffe, Zwischenprodukte, Fertigwaren und Fahrzeugladung haben erkennbare Bestände. Ein voller Ausgang hält die Linie an. Entnahme oder Verkauf schafft Platz für den nächsten Durchlauf. Ein Modellwechsel erhält bereits begonnene Werkstücke und zeigt, welche Zutaten die neue Produktion benötigt.

**Zweites Rezept.** Der Beistelltisch kostet im Prüfmodell 80 Spielgeld je Holzpaket und bringt dem Händler 140 (Privatspanne 112 bis 168). Der Hocker liegt je Montage-Sekunde vorn, der Tisch je Ladeplatz und je eingesetztem Spielgeld. Der Materialvorschuss bleibt auf das Hocker-Holzpaket begrenzt. Vergleich, Zeiten und Maße stehen in [TABLE](TABLE.md).

**Ausrüstung.** Die Montagevorrichtung kostet im Prüfmodell 150 Spielgeld (Mitarbeiter 120, Band 200). Sie kürzt die Montage ab dem nächsten Lauf: Hocker 8 auf 6 s, Beistelltisch 14 auf 10 s. Beim Hocker wird die Linie damit nicht mehr von der Montage begrenzt, Säge, Montage und Finish laufen dann je 6 s. Ein Kauf mit zu wenig Restguthaben für Holz ist erlaubt, die Vorschau nennt es aber vorher. Danach greift die Wiederanlaufregel unten: Ist der Betrieb leer, bringt der Materialvorschuss das nächste Holzpaket. Preis und Zeiten sind Balancing-Prüfwerte. Regeln: [PRODUCTION](PRODUCTION.md#ausrüstung-p10-04).

## Verkauf nach der Fahrt

Die Verkaufsmenge wird beim Verladen sichtbar. Der Spieler fährt zum Verkaufsort und übergibt die Fracht dort. Die bestätigte physische Übergabe ist die Voraussetzung für Warenabgang und Gutschrift.

| Verkaufsweg | Entwurf für den Test |
| --- | --- |
| Möbelhändler | Bekannter Preis je Modell. Vor der Bestätigung zeigt die Übergabeansicht Menge und Gesamterlös. |
| Privatkäufer | Käufer vorläufig als NPC. Die Ansicht zeigt Händlervergleich und mögliche Auszahlungsspanne für die gewählte Menge. Der Spieler wählt den Privatverkauf vor der Preisenthüllung verbindlich. |

Bei bestätigter Übergabe an den Privatkäufer wird der Betrag einmal pro Verkaufs-ID ermittelt. Er kann über oder unter dem Händlererlös liegen. Warenabgang, festgelegter Betrag und Gutschrift gehören zur selben Abrechnung. Nach einer Wiederverbindung wird der bestätigte Verkauf mit demselben Betrag abgeschlossen. Ein Abbruch vor der Bestätigung lässt die Ware verfügbar und zeigt keinen ausgelosten Preis.

**Reines Testbeispiel.** Eine Materialcharge kostet 60 Spielgeld. Der Händler zahlt 100 für das fertige Möbel. Die Privatspanne beträgt im Test 80 bis 120. Für die Abnahme werden 80 und 120 gezielt ausgelöst. Diese Zahlen sind Prüfwerte. Preisspannen und Verteilung bleiben Balancing-Entscheidungen.

## Liquidität und Wiederanlauf

- Der Händlererlös des Einstiegsrezepts deckt in der Testwirtschaft die Rohstoffkosten. Verkaufsvorschau und Materialpreis helfen dem Spieler, Geld für den nächsten Einkauf einzuplanen.
- Wenn der Betrieb weniger als 60 Spielgeld und weder Ware noch einen offenen Verkauf hat, stellt der Lieferant einmalig für diesen Stillstand ein Holzpaket am Abholplatz bereit. Die Hilfe zahlt kein Geld aus. Solange der Vorschuss offen ist, kann der Betrieb keinen weiteren beanspruchen.
- Beim Verkauf dieser Charge wird bis zum Materialwert so viel verrechnet, dass genug für den nächsten regulären Einkauf bleibt. Der Verkauf schließt den Vorschuss ab. Bei 0 Guthaben und einem Privatverkauf für 80 werden 20 verrechnet und 60 gutgeschrieben. Der nächste Einkauf kostet im Test 60.

## Shop

Der erspielbare Ausrüstungskauf umfasst zuerst eine Verbesserung mit nachvollziehbarer Wirkung auf Kapazität oder Durchsatz. Der Lieferant verkauft Rohstoffe, Käufer nehmen fertige Möbel ab. Ein begehbarer Showroom und Angebote gegen Robux sind eigenständige, offene Entscheidungen.

### Erster Mitarbeiter

Die erste Anstellung kostet im Prototyp einmalig 120 Spielgeld. Im Test entsprechen drei Verkäufe beim Händler mit regulärem Holzeinkauf zusammen 120 Gewinn. Die Freischaltung gehört dauerhaft zur Werkstatt. Die Anstellung und der Spielgeldabzug werden gemeinsam bestätigt.

Das erste feste Förderband kostet im Prototyp einmalig 200 Spielgeld. Das entspricht fünf regulären Händlerzyklen mit 40 Gewinn je Charge. Der Kauf bindet die Verbindung von der Säge zur Montagebank dauerhaft an die Werkstatt.

Nach dem Bandkauf empfiehlt die Demo einen Betriebsschritt aus dem bestätigten Bestand. Verkaufsfertige Kartons gehen zum Möbelhändler, bestelltes Holz wird abgeholt und Zwischenware weiterverarbeitet. Bei leerer Werkstatt zeigt sie abhängig vom Guthaben den Holzkauf oder den Materialvorschuss. [Playtest](../evidence/P09.md#p09-08--nächster-betriebsschritt-nach-dem-bandkauf)

Die Prüfungen für Bestände, Verkäufe, Wiederanlauf und Bedienbarkeit stehen in der [Testübersicht](../qa/TESTS.md).
