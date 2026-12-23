# Hockerrezept und Stationsübergaben

> Mess- und Entwurfsreferenz aus dem Prototyp. Für neue Aufgaben gilt die [aktuelle Fachplanung](FERTIGUNG.md).

Stand 18. November 2026. Entwurfsvertrag für **P01-01**, **P01-02** und **P01-06**, Rezept `Hocker01`, Version 1. Die Mengen, Zeiten und Kapazitäten sind vorläufige Prüfwerte. Das Rezept und die zwölf Stationsplätze sind seit P05-01 serverseitig hinterlegt und an der Greybox geprüft. Der aktive Produktionsablauf folgt in P05. [Beleg](../evidence/P05-01.md)

Umsetzung: `State.STATIONS` ist die einzige Quelle für Plätze, Stufen und Zeiten der vier Stationen. `Stations.start` belegt den Arbeitsbereich und reserviert den Ausgang im selben bestätigten Save. `Stations.finish` ersetzt die Reservierung genau einmal durch das Ergebnis. Säge und Montage sind seit [P05-04](../evidence/P05-04.md) und [P05-05](../evidence/P05-05.md) serverseitig geprüft.

**Entscheidung Oberfläche (18.11.2026, vom Nutzer an Claude delegiert):** Hocker01 v1 hat genau eine Finish-Oberfläche (warmer, ruhiger Holzton gemäß P03 HJ3). Eine Oberflächenwahl mit eigenem Preis gibt es in v1 nicht. Varianten kommen frühestens nach dem funktionierenden Grundkreislauf als neue Rezeptversion mit eigenem Chargenfeld und Wirtschaftswert (vgl. ECONOMY). Begonnene Chargen behalten dabei ihre gespeicherte Rezeptversion.

[Spielkern](CORE.md) · [Wirtschaft](ECONOMY.md) · [Zustandsregeln](../technical/STATE.md) · [Prüfbeleg](../evidence/P01-01-02.md)

[Waren und Maßblatt P01-03/P01-05](DIMENSIONS.md) · [Verladekette P01-04](LOGISTICS.md) · [Ergänzende Papierabnahme P01-03 bis P01-06](../evidence/P01-03-06.md)

## P01-01 · Rezept und Mengenbilanz

Eine Charge beginnt als **ein Holzpaket für einen Hocker**. Es enthält einen Sitzrohling, vier Beinrohlinge und vier Zargenrohlinge. Der Zuschnitt macht daraus einen vollständigen Bausatz mit **neun Holzbauteilen**: eine Sitzplatte, vier Beine und vier Zargen. Jedes Teil ist Bestandteil dieser Charge und kein zusätzlich entnehmbarer Inventarposten. Das Paket ist für dieses Rezept vollständig vorportioniert; separate Verschnittware gehört nicht zum ersten Prüfmodell.

Der offene Bausatzträger, Verbindungsmittel, Finishmittel und der Karton sind im Prototyp pauschal bereitgestellte Stationshilfsmittel. Sie benötigen keinen Einkauf und belegen keinen zusätzlichen Warenplatz. Es gibt keine verdeckte Lagerbedingung für diese Hilfsmittel. Nur das Holzpaket wird als Rohstoff gebucht; die Holzmenge bleibt über alle Zustände vollständig im Produkt. Eigenständige Verbrauchsgüter oder leere Trägerrückläufe würden später ein ausdrücklich erweitertes Rezept benötigen.

| Schritt / Station | Eingang pro Lauf | Ausgang pro Lauf | Bearbeitung | Eingangspuffer | Laufplätze | Ausgangspuffer |
| --- | --- | --- | --- | --- | --- | --- |
| Zuschnitt / Säge | 1 Holzpaket: 1 Sitzrohling + 4 Beinrohlinge + 4 Zargenrohlinge | 1 offener Bausatzträger: 1 Sitzplatte + 4 Beine + 4 Zargen | 6 s | 1 Holzpaket | 1 | 1 vollständiger Bausatz |
| Montage / Montagebank | 1 vollständiger Bausatz mit 9 Teilen | 1 montierter Rohhocker mit denselben 9 Teilen | 8 s | 1 Bausatz | 1 | 1 Rohhocker |
| Finish / Finishplatz | 1 Rohhocker | 1 fertiger Hocker | 6 s | 1 Rohhocker | 1 | 1 fertiger Hocker |
| Verpackung / Packtisch | 1 fertiger Hocker | 1 geschlossener Hockerkarton mit genau 1 Hocker | 4 s | 1 fertiger Hocker | 1 | 1 Hockerkarton |

Ein Lauf verarbeitet immer eine vollständige Charge. Teilpakete, lose Einzelbeine und Mischbausätze sind in diesem Rezept unzulässig. Alle Stationen derselben Werkstatt greifen auf den gemeinsamen serverseitigen Bestand zu; ein Zähler am Modell führt keinen zweiten Bestand.

Die Chargen-ID, der Eigentümer und die Rezeptversion bleiben vom Holzpaket bis zum Karton erhalten. Ein Warenposten mit Menge `1` wechselt seine Verarbeitungsstufe; die neun eingebetteten Holzteile werden nicht als neun weitere Warenposten gezählt. Start und Ende eines Laufs folgen den atomaren Umbuchungen aus STATE: Eingang → laufender Input → Ergebnis am Ausgang. Während des Laufs bleibt das Werkstück am Arbeitsbereich sichtbar, ohne dass bereits ein zweiter fertiger Output existiert.

**Bilanz einer Charge:** 1 Holzpaket → 1 Bausatz mit 9 Teilen → 1 Rohhocker → 1 fertiger Hocker → 1 Karton mit 1 Hocker. Die reine Stationszeit beträgt **24 s**; Tragen, Ablegen, Fahren und Warten kommen hinzu. Im isolierten Wirtschaftstest ist dies die Charge mit Einkauf 60 und Händlererlös 100 aus ECONOMY. Die Stationszeiten ändern keine Preise und lösen keine Auszahlung aus.

## Puffer und Start eines Laufs

Jede Station besitzt je einen markierten Eingangsplatz, einen Arbeitsbereich und einen Ausgangsplatz. Der Eingang darf bereits die nächste Charge aufnehmen, während eine andere verarbeitet wird. Die Laufkapazität bleibt eins.

Der Server startet selbstständig, sobald eine vollständige passende Charge im Eingang liegt, kein Lauf aktiv ist und der Ausgang weder belegt noch reserviert ist. Er reserviert den Ausgang **vor** dem Materialverbrauch und ordnet den Eingang im selben bestätigten Schritt dem Lauf zu. Die Dauer beginnt danach. Zum Laufende wird der reservierte Platz genau einmal mit dem Ergebnis belegt und die Reservierung ersetzt; eine Wiederholung erzeugt kein zweites Ergebnis.

| Stationssituation | Eingang belegt | Lauf aktiv | Ausgang belegt | Ausgang reserviert | Zulässige nächste Aktion |
| --- | --- | --- | --- | --- | --- |
| Leer | 0 | 0 | 0 | 0 | Passende Charge ablegen |
| Bearbeitung | 0 oder 1 | 1 | 0 | 1 | Nächsten Eingang füllen, falls frei; aktuellen Lauf beenden lassen |
| Ergebnis wartet | 0 oder 1 | 0 | 1 | 0 | Ergebnis abholen; ein vorhandener Eingang wartet unverbraucht |
| Ergebnis wird getragen | 0 oder 1 | 0 | 0 | 1 | Zielablage oder physische Rückgabe abwarten; kein neuer Lauf |
| Ausgang wieder frei | 1 | 0 | 0 | 0 | Nächster Lauf startet selbstständig |

Belegter und reservierter Ausgang teilen dieselbe Kapazität: `belegt + reserviert <= 1`. Die Reservierung ist kein zusätzliches Warenstück. Während eines Laufs darf niemand fremde Ware in dessen Ausgang stellen. Ein freier Eingang ist keine Erlaubnis, den laufenden Auftrag zu ersetzen.

Es ist kein Kundenauftrag und kein erneutes Startkommando pro Möbel nötig. Fortlaufende Produktion bedeutet Verarbeitung vorhandener Eingänge bis zum Rückstau. In der Handarbeitslinie muss der Spieler jede Strecke zwischen den Stationen und zum Lager selbst zurücklegen. Eine freie nachfolgende Station holt keine Ware automatisch von einem entfernten Ausgang.

## P01-02 · Vier Stationen

Für jede Station gelten dieselben drei örtlichen Bezeichnungen: `Input`, `Process`, `Output`. Aus Sicht des davorstehenden Bedieners liegt die Eingangsablage links, der Arbeitsbereich mittig und die Ausgangsablage rechts. Ein Pfeil zeigt die lokale Warenrichtung. Markierungen kombinieren Text und Form; Farbe unterstützt sie lediglich.

Ein Übergabepunkt ist der Auflagemittelpunkt eines eindeutig markierten Warenplatzes. Die Unterseitenmitte des Pakets, Trägers, Hockers oder Kartons ruht dort. Hand und später Personal setzen die Ware auf genau diesen Platz; ein Band übernimmt oder übergibt an demselben Platz und hält dafür die Kapazitätsprüfung ein. Es gibt keine zusätzliche versteckte Automationsablage. Die Handseite bleibt vom Bediengang erreichbar, die Warenrichtung bleibt für einen späteren Bandanschluss frei.

| Station | Eingang und Eingangsablage | Arbeitsbereich | Ausgang und Ausgangsablage | Sichtbare Rückmeldung |
| --- | --- | --- | --- | --- |
| **Säge** | `Saege.Input`: 1 Holzpaket auf flacher, als „Holzpaket“ markierter Auflage | `Saege.Process`: Paket auf der Zuschnittauflage; Bearbeitung nur im Arbeitsbereich | `Saege.Output`: 1 offener Träger mit sichtbar vollständigem Satz aus Sitz, 4 Beinen und 4 Zargen | „Holzpaket fehlt“, „Zuschnitt · 6 s“ mit Restzeit oder „Bausatz abholen“; Symbol zeigt Paket → Teile |
| **Montagebank** | `Montage.Input`: 1 vollständiger offener Bausatzträger auf als „Bausatz · 9 Teile“ markierter Fläche | `Montage.Process`: Teile werden sichtbar als Hocker zusammengefügt | `Montage.Output`: 1 standsicher abgelegter Rohhocker auf eigener Auflage | „Bausatz fehlt“, „Montage · 8 s“ mit Restzeit oder „Rohhocker abholen“; rohe Verbindungen bleiben erkennbar |
| **Finishplatz** | `Finish.Input`: 1 Rohhocker auf als „Rohhocker“ markierter Standfläche | `Finish.Process`: Hocker steht auf der Finishauflage | `Finish.Output`: 1 fertiger Hocker auf eigener Standfläche | „Rohhocker fehlt“, „Finish · 6 s“ mit Restzeit oder „Fertigen Hocker abholen“; sichtbare Oberfläche und Stufenschild unterscheiden roh/fertig |
| **Packtisch** | `Packen.Input`: 1 fertiger Hocker auf als „Fertiger Hocker“ markierter Fläche | `Packen.Process`: Hocker bleibt bis zum Schließen der Verpackung räumlich nachvollziehbar | `Packen.Output`: 1 geschlossener Karton auf flacher Auflage | „Fertiger Hocker fehlt“, „Verpacken · 4 s“ mit Restzeit oder „Hockerkarton abholen“; Karton trägt Hockersymbol und „1 Hocker“ |

Die Auflagen müssen die gesamte Grundfläche der jeweiligen Ware tragen; Ein- und Ausgang dürfen sich weder gegenseitig noch mit dem Arbeitsbereich überlagern. Außenmaße, Arbeitshöhe, Greifraum und lokale Koordinaten sind als Sollwerte im [Maßblatt P01-03/P01-05](DIMENSIONS.md) festgelegt und werden anschließend am Stationsmodell geprüft. Dieser Vertrag behauptet keine bereits eingebauten oder im Spiel vermessenen Anschlüsse.

## Gemeinsame Handgriffe und Rückmeldungen

Die zulässige Handfolge ist Rohstoffablage → Hand → `Saege.Input`, anschließend jeweils Stationsausgang → Hand → nächster Stationseingang und zuletzt `Packen.Output` → Hand → Fertiglager. Pro Handtransport wird genau eine vollständige Charge getragen. Das Rohstoff- und Fertiglager sind eigene Orte mit separat festzulegender Slotzahl; sie sind keine zusätzlichen Stationsausgänge. Die genaue Lager- und Verladekette folgt in P01-04.

**Auswahl der Auflage (P05-09-Befund):** Gegenüberliegende Stationsreihen teilen sich im Gang einen Bedienplatz. Montage-Ausgang und Finish-Eingang, Finish-Ausgang und Montage-Eingang, Packtisch-Eingang und Säge-Ausgang sowie Packtisch-Ausgang und Säge-Eingang sind dort jeweils 4,3 Studs entfernt. Eine Interaktion bietet deshalb nur Auflagen in Blickrichtung des Avatars an (horizontaler Winkel unter etwa 70°). Eine kleinere Reichweite allein hilft nicht, weil der Stationskörper den Avatar auf etwa 4 Studs Abstand hält. Die serverseitige Prüfung von Reichweite, Bedienseite und Sicht bleibt unverändert.

Mitarbeiter verwenden dieselbe Folge mit einem sichtbaren Träger. Der erste Mitarbeiter übernimmt die feste Strecke von `Saege.Output` nach `Montage.Input`. Der Spieler weist sie mit J am Sägeausgang zu. Im Prototyp liegen die beiden Bedienpunkte im selben Gang und einen Meter auseinander. Der Mitarbeiter wartet westlich der Arbeitsplätze. Ein Förderband verbindet einen bestehenden Ausgang mit dem nächsten Eingang über einen sichtbaren Bandabschnitt. Diese Transportarten ändern weder Rezept, akzeptierte Warenzustände noch Stationskapazität. Aufnahme und Ablage verwenden für alle Akteure die gemeinsamen Reservierungen und Umbuchungen aus STATE.

Das erste Band verbindet dieselben Transferpunkte in einer geraden, bündigen Strecke neben dem Bediengang. Installation mit B am Sägeausgang. Der markierte Puffer `Band.First` trägt genau einen Hocker01-Bausatz mit 0,60 × 0,18 × 0,50 m. Sein Mittelpunkt liegt näher am Sägeausgang, damit neben einem belegten Montageeingang Platz für diese Charge bleibt.

| Situation | Sichtbarer Zustand und Rückmeldung | Aufenthaltsort und Fortsetzung |
| --- | --- | --- |
| Passende Ware wird abgelegt | Eingangsplatz zeigt die bestätigte Charge; bei freiem Ausgang beginnt die Bearbeitung | Ware wechselt einmal vom Träger zum Eingang und anschließend zum Lauf |
| Falsche Stufe, falsches Rezept oder unvollständiger Bausatz | „Hier wird [erwartete Ware] benötigt“; keine Startanimation | Ware bleibt unverändert am bisherigen Ort, etwa sichtbar in der Hand |
| Eingang belegt oder reserviert | „Eingang belegt – Platz freimachen“ | Getragene Ware bleibt auf ihrem Träger; bestehender Eingang bleibt erhalten |
| Ausgang belegt | „Ausgang voll – [Ergebnis] abholen“ hat Vorrang vor einer Leerlaufmeldung | Nächster Eingang bleibt unverbraucht liegen; erst bestätigte Zielablage gibt den rückgabereservierten Ausgang für den nächsten Start frei |
| Kein passender Eingang und Ausgang frei | „[Eingangsware] fehlt“ | Kein Verbrauch, kein Lauf; Nachschub muss physisch zum Eingang gelangen |
| Zwei Akteure greifen auf dieselbe Charge oder denselben Platz zu | Nur eine Reservierung gewinnt; andere Aktion meldet „Ware oder Platz bereits reserviert“ | Es entsteht kein zweiter Träger und kein zusätzlicher Bestand |
| Übergabe wird wiederholt oder abgebrochen | Bestätigte Wiederholung liefert dasselbe Ergebnis; vor Aufnahme kann die vorläufige Reservierung gelöst werden | Nach Aufnahme bleibt Ware auf dem Träger und der Rückgabeplatz reserviert, bis Zielablage oder physische Rückgabe bestätigt ist |
| Fertiglager ist voll | „Fertiglager voll – Lagerplatz freimachen“ an der Ablage | Bei abgewiesener Ablage bleibt der Karton auf dem Träger; ein nicht abgeholter Packausgang erzeugt Rückstau |

Eine Charge behält das bei ihrem Start zugeordnete Rezept. Das erste Prüfmodell bietet nur `Hocker01`; das zweite Rezept `Beistelltisch01` ist in [TABLE](TABLE.md) festgelegt und noch nicht umgesetzt. Eine Änderung der Auswahl darf begonnene Ware nicht umdeuten. Die folgenden Regeln ergänzen die gemeinsamen Umbuchungen aus STATE. Spieltests, Konkurrenztests und Wiederherstellung sind durch diese Papierprüfung noch nicht bestanden.

## Rückgabeplatz während des Transports

Beim bestätigten Aufnehmen liegt die Charge ausschließlich auf dem sichtbaren Träger. Der bisherige Quellslot bleibt leer und als **Rückgabeplatz genau dieser Charge** reserviert, bis die Ablage an einem zulässigen Ziel oder die physische Rückgabe abgeschlossen ist. Es entsteht weder zusätzliche Ware noch ein zusätzlicher Slot. Ein solcher Stationsausgang sperrt den nächsten Lauf genauso wie ein belegter Ausgang.

Bei erfolgreicher Zielablage oder bestätigtem Verkauf wird die Rückgabereservierung im selben Änderungsschritt freigegeben. Bei Rückgabe wird sie durch die wieder abgelegte ursprüngliche Charge ersetzt. Diese Rückgabe darf keine neue Ware einschleusen und bleibt für dieselbe unveränderte Charge auch nach einem Rezeptwechsel zulässig. Eine normale neue Ablage in einen Stationsausgang bleibt unzulässig.

Vor Aufnahme dürfen vorläufige Reservierungen kontrolliert auslaufen. **Nach Aufnahme** darf weder Timeout noch Abbruch den Rückgabeplatz einfach freigeben. Der Spieler kann den bestätigten Transport fortsetzen oder zum Ursprung zurücklaufen. Bei Verlust des Trägers muss die Wiederherstellung die Charge am gespeicherten Träger oder genau einmal am reservierten Ursprung rekonstruieren und die Reservierung passend abschließen; die reguläre Fahrt zum Ziel bleibt erforderlich. Die Umsetzung wird später mit dem gespeicherten Bestand geprüft.

Diese konservative Regel gilt auch für Personal- und Bandträger. Sie begrenzt den Durchsatz, solange ein Transport seinen Ursprung blockiert, hält aber den Rückweg eindeutig. Handware kann so auch bei vollem Fertiglager und vollem Anhänger abgelegt werden: zum reservierten Ursprung zurücktragen und Hände freimachen. Kartons auf dem Fahrzeug werden ausgeliefert; Holzpakete werden auf die bereits beim Kauf garantierten Rohstoffplätze entladen. Danach kann Lagerware verladen und die Linie von hinten geräumt werden. Die [Verladekette](LOGISTICS.md) sperrt Einkäufe ohne solchen Entladeplatz. Es wird kein zusätzlicher Notlagerplatz vorausgesetzt.

## P01-06 · Stoppfälle und nächster Handgriff

| Fall | Stationszustand und eindeutiger Warenort | Rückmeldung | Nächster möglicher Handgriff |
| --- | --- | --- | --- |
| Ausgang voll | Kein neuer Lauf; Ergebnis auf `Output`, Folgecharge unverbraucht auf `Input` | „Ausgang voll – [Ergebnis] abholen“ | Ergebnis physisch zum nächsten freien Ziel tragen; nach Zielablage kann der nächste Lauf starten |
| Ausgang als Rückgabeplatz reserviert | Ergebnis ausschließlich auf Hand/Personal/Band, Ausgang leer reserviert | „Transport läuft – Ausgang reserviert“ | Zum Ziel bringen oder dieselbe Charge physisch zurücklegen |
| Lauf aktiv | Laufender Input auf `Process`, Ausgang für dessen Ergebnis reserviert; nächste Charge darf am Eingang warten | Bearbeitung und Restzeit; gegebenenfalls „Nächste Charge wartet“ | Freien Eingang füllen oder Lauf abwarten; reservierten Ergebnisplatz nicht belegen |
| Eingang voll oder reserviert | Vorhandene Eingangscharge beziehungsweise deren Rückgabeplatz bleibt erhalten; zusätzliche Ware bleibt auf ihrem Träger | „Eingang belegt – Platz freimachen“ | Verarbeiten lassen oder einen unbegonnenen Eingang mit freier Hand entnehmen und korrekt ablegen |
| Nachschub fehlt | Arbeitsbereich leer, kein Verbrauch; andere Ware bleibt an ihren bestätigten Orten | „[Eingangsware] fehlt“ | Passende Ware physisch nachliefern; kein automatisches Holen von entfernten Ausgängen |
| Falsche Ware | Keine Ablage, kein Lauf; falsche Stufe/Teilmenge/Rezeptzuordnung unverändert auf Träger oder Quelle | „Hier wird [Ware / Rezept] benötigt“ | Zur passenden Station bringen oder am reservierten Ursprung zurückgeben |
| Fertiglager voll | Getragener Karton bleibt auf Träger; übrige Kartons an Ausgang/Lager. Aktiver Packlauf darf auf reserviertem Ausgang enden | „Fertiglager voll – Lagerplatz freimachen“ | Handkarton gegebenenfalls zurückgeben; Lagerware verladen und ausliefern; Stau vom Packausgang rückwärts räumen |
| Unberechtigter oder konkurrierender Zugriff | Höchstens eine Reservierung gewinnt; Charge hat weiter genau einen Ort | „Keine Berechtigung“ / „Ware oder Platz reserviert“ | Berechtigten Zugriff oder Freigabe abwarten; keine Ersatzware erzeugen |
| Übergabe abgebrochen oder wiederholt | Vor Aufnahme Quelle; nach Aufnahme Träger plus leerer Rückgabeplatz; nach Ablage Ziel. Wiederholung liefert bestehenden Abschluss | „Übergabe abgebrochen“ beziehungsweise bestätigtes Ergebnis | Vom bestätigten Ort fortsetzen oder zurücktragen; kein erneutes Laufende erzeugen |

### Rezeptwechsel ohne Umdeuten alter Ware

Seit P10-02 gibt es zwei Rezepte (`Hocker01`, `Beistelltisch01`, siehe [TABLE](TABLE.md)). Die Auswahl der Linie steuert **nur, was der Lieferant als Nächstes verkauft**. Jede Charge behält das Rezept, mit dem sie gekauft wurde, und jede Station bearbeitet das Rezept ihrer Charge:

1. Begonnen ist eine Charge ab ihrem bestätigten ersten Säge-Start. Lauf, Zeiten, Rezeptversion und Ausgangsreservierung dieser Charge bleiben erhalten. Auch alte Bausätze und Rohhocker auf Trägern oder in nachgelagerten Stationseingängen werden nach ihrer gespeicherten Rezeptversion weiterbearbeitet.
2. Die Auswahl gilt für den nächsten Einkauf: Preis und Holzpaket des Lieferanten folgen ihr. Rohmaterial im Lager, in der Hand oder am Sägeeingang wird dadurch weder umgewandelt noch gelöscht. Ein bereits zugeordnetes Holzpaket behält seine Rezeptzuordnung bis zum Verkauf.
3. Ein Wechsel wird nie wegen vorhandener Ware abgewiesen. Gründe für eine Abweisung sind nur ein unklarer Speicherstand, ein fremder Besitzer, ein veralteter Stand, ein unbekanntes Rezept oder eine Werkstatt, deren Plätze das Rezept nicht aufnehmen. Die bisherige Auswahl bleibt dann aktiv.
4. Die Säge nimmt Holzpakete jedes Rezepts an und startet sie mit den Zeiten ihrer Charge, auch wenn die Auswahl inzwischen auf das andere Rezept zeigt. Spätere Stationen folgen ebenfalls dem Rezept der Charge. Entnahme und Rückgabe derselben Charge bleiben unabhängig von der Auswahl erreichbar.
5. Auswahl und Säge-Start ändern keine Charge gegenseitig, jede Reihenfolge ist daher zulässig: Startet die alte Charge zuerst, läuft sie unverändert weiter. Wird gewechselt, bevor sie startet, läuft sie danach ebenfalls als altes Rezept. Keine Reihenfolge vernichtet oder kopiert Ware oder lässt sie in einer unzulässigen Stufe liegen.

**Warum nicht die Säge sperren.** Der erste Entwurf ließ die Säge nur das gewählte Rezept annehmen und wies einen Wechsel ab, solange ein unbegonnenes Paket des anderen Rezepts am Sägeeingang lag. Das hätte Spieler festgesetzt: Gekauftes Tischholz wäre unter der Hocker-Auswahl nicht verarbeitbar gewesen, und der Wechsel dagegen wäre selbst blockiert gewesen, solange das Paket dort lag. Die Auswahl als reine Einkaufsentscheidung vermeidet das und braucht keine zusätzliche Sperre. Die Wirkung bleibt sichtbar: Das Rezeptschild über der Säge nennt die Auswahl und das nächste Holzpaket, der Kaufprompt zeigt Paket und Preis, und leere Stationen zeigen die Ware der Auswahl.

Studio-Prüfung am Test-Place: [Beleg P10-02](../evidence/P10.md#p10-02--rezeptwahl-der-linie).

## Betriebsübersicht, Bestätigungen und Touch-Bedienung (P10-03)

Die Übersicht lesen alle Spieler aus dem bestätigten Spielstand. [Overview](../../src/server/Overview.luau) rechnet sie, ohne Bestand, Geld oder Reservierungen zu ändern. [Hud](../../src/server/Hud.luau) zeigt sie an.

**Inhalt des Panels.** Eine Kopfzeile nennt immer den dringendsten Engpass mit Farbpunkt, ein Tipp klappt die Zeilen auf: Guthaben (mit offenem Vorschuss), gewähltes Rezept mit Einkaufs- und Händlerpreis, Holz und Kartons je Ort (Rohstofflager, Lieferant, Anhänger, Linie, Fertiglager, unterwegs), Ware in Arbeit, belegte Plätze im Fertiglager und auf dem Anhänger. Ein Platz zählt als belegt, solange er Ware hält oder per Rückgabe zugesagt ist. Ein Lager oder Fahrzeug, das die Werkstatt nicht gebunden hat, erscheint nicht.

**Engpässe in dieser Reihenfolge der Dringlichkeit.**

| Stufe | Fall | Meldung nennt |
| --- | --- | --- |
| Stopp | Ausgang einer Station belegt | Station und Ware, die abzuholen ist |
| Stopp | Kein Holz, nichts in Arbeit, keine Kartons, Geld reicht | Paket und Preis des gewählten Rezepts |
| Stopp | Kein Holz, nichts in Arbeit, keine Kartons, kein Geld | Materialvorschuss, bei bereits offenem Vorschuss „zuerst verkaufen“ |
| Hinweis | Kein Holz, aber Ware in Arbeit oder Kartons vorhanden | Nachkaufen oder zuerst verkaufen |
| Aufgabe | Offener Verkauf | Karton am Käuferplatz bestätigen oder zurücklegen |
| Einschränkung | Band wartet (Montageeingang belegt oder Band angehalten), Fertiglager voll, Anhänger voll | Ursache und Auflösung |
| Hinweis | Holz beim Lieferanten, auf dem Anhänger oder im Lager, Kartons im Lager oder auf dem Anhänger | nächster Handgriff für diesen Ort |
| Info | Langsamste Station des gewählten Rezepts | Takt in Sekunden |

Innerhalb einer Stufe bleibt die Reihenfolge, in der die Regeln den Fall finden. Kein Engpass heißt, dass nur die Taktzeile bleibt.

**Bestätigungen.** Kauf, Rezeptwahl und Verkauf melden ihr Ergebnis in einer Einblendung neben dem Panel (sechs Sekunden, grün bei Erfolg, bernstein bei Ablehnung). Der Kauf nennt Paket, Preis und neues Guthaben, der Verkauf Käufer, Ware, Erlös und Guthaben nach der bestätigten Speicherung, eine Ablehnung ihren Grund. Das Guthaben stammt immer aus dem bestätigten Stand, nie aus einer Annahme. Der Privaterlös erscheint wie bisher erst nach dem gespeicherten Abschluss.

**Rezeptwahl mit Vorschau.** Die Rezept-Taste öffnet eine Karte, die vor dem Wechsel Einkauf, Händlerwert und Montagezeit des Zielrezepts nennt und festhält, dass vorhandenes Holz und Ware ihr Rezept behalten. Erst „Wechseln“ ändert die Wahl. Die Wahl braucht keine Nähe zur Säge, weil sie die ganze Linie betrifft. Der Server nimmt nur das Rezept an, das die Karte gerade anbietet.

**Touch-Bedienung.** Jede Taste ist mindestens 44 px hoch, das Panel 250 px breit, die Karte 330 px. Rechts liegen die Tasten Rezept, Kaufen und Verkauf bestätigen (nur bei offenem Verkauf). Kaufen und Verkauf rufen denselben Servercode wie die Weltprompts auf, die Reichweitenprüfung bleibt dort. Die Oberfläche liegt unter den Touch-Steuerelementen von Roblox (`DisplayOrder = -1`) und unter dem Statusbanner. Zielprofil ist das schwächere Android-Phone mit 800 × 360 logischen Pixeln im Querformat.

Prüfung am Test-Place: [Beleg P10-03](../evidence/P10.md#p10-03--betriebsübersicht-bestätigungen-und-touch-tasten).

## Ausrüstung (P10-04)

Ausrüstung ist eine mit Spielgeld erwerbbare, dauerhafte Verbesserung einer Station. [Equipment](../../src/server/Equipment.luau) hält die Liste, den Kauf und die Wirkung. Die erste Ausrüstung ist die **Montagevorrichtung**.

1. **Wirkung.** Eine Ausrüstung ersetzt die Laufzeit ihrer Station für jedes Rezept durch eine kürzere. Montagevorrichtung: Montage Hocker 8 auf 6 s, Beistelltisch 14 auf 10 s. Alle Zeiten sind ganze Sekunden und kürzer als die Rezeptzeit, das Modul prüft das beim Laden.
2. **Ab dem nächsten Lauf.** Die Zeit wird beim Start eines Laufs festgelegt. Ein bereits laufender Lauf behält seine Endzeit (`finishAt`), auch wenn die Ausrüstung währenddessen gekauft wird.
3. **Ein bestätigter Kauf.** Preis, neues Guthaben, Revision und Besitz (`progress.equipment[id] = {revision, price}`) stehen in einer Speicherung. Wiederholte Anfragen für vorhandene Ausrüstung melden „besitzt du bereits“ und buchen nichts. Abgelehnt werden fehlendes Guthaben, veralteter Stand, fremder Besitzer, unbekannte Ausrüstung und ein unklarer Speicherstand. Der Besitz überlebt einen Wiederbeitritt, ein gespeicherter Eintrag mit unbekannter Kennung, nichtganzem Preis, unbekannten Feldern oder einer Revision aus der Zukunft lädt nicht.
4. **Preis und Nutzen vor dem Kauf.** Die Karte nennt Preis, Zeiten für beide Rezepte, den Takt des gewählten Rezepts vorher und nachher, das Restguthaben und, wenn es für ein Holzpaket nicht reicht, den Hinweis auf Verkauf oder Materialvorschuss. Ein Kauf bleibt erlaubt, auch wenn danach das Geld für Holz fehlt: Der leere Betrieb holt sich den einmaligen Materialvorschuss, der Verkauf dieser Charge verrechnet ihn.
5. **Sichtbar.** Die Vorrichtung steht als Greybox-Portal hinter der Montageauflage (zwei Pfosten, Querholm, Arm, orange Pressplatte) mit dem Schild „ASSEMBLY JIG“ beziehungsweise „MONTAGEVORRICHTUNG“, ohne Kollision. Die Übersicht zeigt sie in der Zeile „Ausrüstung“, und der Takt in der Übersicht folgt den neuen Zeiten (Hocker: Säge, Montage und Finish teilen sich 6 s, die Säge steht in der Reihenfolge vorn).

Prüfung am Test-Place: [Beleg P10-04](../evidence/P10.md#p10-04--erwerbbare-ausrüstung-montagevorrichtung).

## Rezeptvergleich (P10-05)

Die Entscheidung zwischen Hocker und Tisch steht als Zahlen im Spiel. [Compare](../../src/server/Compare.luau) rechnet sie rein lesend aus [Recipes](../../src/server/Recipes.luau) und [Equipment](../../src/server/Equipment.luau), damit Übersicht, Karte, Tests und [TABLE](TABLE.md#vergleich-mit-dem-hocker) dieselbe Quelle haben.

1. **Kennzahlen je Rezept.** Einkauf, Händlererlös, Privatspanne, Gewinn je Charge am Händler, Montagezeit mit der vorhandenen Ausrüstung, Gewinn je Montage-Sekunde, je Lager- oder Anhängerplatz und je eingesetztem Spielgeld. Eine Charge belegt in jedem Lager und auf dem Anhänger genau einen Platz, deshalb ist der Gewinn je Platz gleich dem Gewinn je Charge.
2. **Anzeige.** Die Übersicht hat je Rezept eine Zeile („Einkauf 60, Händler 100, Gewinn 40 · Montage 8 s = 5,00 je s“) und die Zeile „Vorn“, die für jede Kennzahl das führende Rezept nennt (bei Gleichstand „gleich“). Die Rezeptkarte ergänzt vor dem Wechsel, was sich je Charge, Platz und Montage-Sekunde ändert. Zahlen mit Dezimalkomma und zwei Stellen.
3. **Ausrüstung zählt mit.** Nach dem Kauf der Montagevorrichtung zeigen Zeilen und Karte 6 und 10 s und je Montage-Sekunde 6,67 und 6,00. Der Hocker bleibt je Sekunde vorn, der Tisch je Platz und je Spielgeld.
4. **Kein Rezept führt überall.** Beim Balancing muss jedes Rezept mindestens eine Kennzahl anführen, mit und ohne Ausrüstung. Die lokale Suite prüft das (`Compare.dominated`).
5. **Platz auf dem Bildschirm.** Beide Karten (Rezept und Ausrüstung) sind 330 × 176 px groß und beginnen bei y = 100. Im Zielprofil Galaxy A06 (705 × 338, oberer Rand 58 px) bleiben darunter 280 px, die Karten enden bei 276. Der Ausrüstungstext steht in 12 px, damit sieben Zeilen passen.

Prüfung am Test-Place: [Beleg P10-05](../evidence/P10.md#p10-05--rezeptvergleich-über-die-fahrzeugroute).
