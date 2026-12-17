# Abnahmematrix · Zielspiel

Alle Fälle sind für den neuen Plan offen. Frühere Prototypbelege gelten nur für ihre genannte Version. Für AS gilt die [Blender-Prüfung](../plan/AS-blender.md). Ab IN auf einem wiederherstellbaren privaten Stand testen. Server- und Clientansicht getrennt kontrollieren, für Parallelzugriffe mehrere Clients verwenden. Siehe [Roblox-Testmodi](https://create.roblox.com/docs/studio/testing-modes).

| Fall | Ablauf und erwartetes Ergebnis | Fehlerfall |
|---|---|---|
| T01 | Frisches Profil gemäß [Start](../design/CORE.md), Sprache wechseln, erneut beitreten | Fehlender Text fällt auf Englisch zurück. Profil-Lesefehler erzeugt keinen überschreibenden Neustart |
| T02 | Je Hof Baumarkt und Händler mit Quad anfahren. Einzelzeiten, Gesamtdauer und Zufahrt bei Endausbau erfassen | Volle Bucht verweigert zweite Reservierung. Rettung erhält Ladung und bringt sie nicht zur Firma |
| T03 | Paket von Hand ins Fahrzeug und ins Fach legen. Genau ein sichtbares Modell und eine Buchung | Zweiter Client, doppelte Anfrage, volles Ziel oder Abbruch erzeugen weder Verlust noch Kopie |
| T04 | Holz kaufen, laden, heimfahren, sägen, verkaufen. Figur und Säge synchron, Erlös genau einmal | Fehlendes Holz oder belegte Ablage verhindert Start. Wiederbeitritt während Verarbeitung bleibt konsistent |
| T05 | Zwischenprodukte tatsächlich verkaufen, Boni prüfen, verpackten Hocker verkaufen | Warnung abbrechen, danach überspringen, neu beitreten. Keine nachträgliche oder doppelte Prämie |
| T06 | Zwei Linien, Mitarbeiter, Regal, Pickup und Van. Leeres Materialfach wird aufgefüllt | Zwei Abholer konkurrieren um letztes Paket. Volle Ausgänge blockieren und laufen nach Entnahme weiter |
| T07 | Alle Bedingungen erfüllen und Reset zweimal anfordern. Genau ein Übergang und eine Gem-Gutschrift. Dauerwerte bleiben | Je eine Voraussetzung weglassen. Übergang verweigert. Verbindungsabbruch beim Reset und erneuter Beitritt |
| T08 | Automatik versorgen, manuelle Linie anschließen, Palette in R1 nutzbar und Fahrzeug wieder frei | Langsamste Maschine verursacht Rückstau. Ihr Upgrade verändert Modell und messbar den Durchsatz |
| T09 | Zwei Hallen mit unterschiedlichen Rezepten beliefern. Fahrwege und Wartezeiten vor und nach Hubwagenupgrade messen | Materialmangel einer Halle blockiert die andere bei ausreichender eigener Versorgung nicht |
| T10 | Gemischte Palette schließen, wenn nächster Artikel nicht passt. Rest auf neuer Palette. Mehrere Tore nacheinander entladen | Keine Leerpalette oder geschützter Marktbestand. Kein Überspringen, Verlust oder doppelter Abgang |
| T11 | Marktverkauf von der Kasse bis zur Ausgabe, Muster bleibt. Baumarktlieferung und eigene Einkaufsfahrt vergleichen | Keine Zwischenprodukte im Markt, keine automatische Verkaufsfahrt, kein Doppelverkauf der letzten Ware |
| T12 | Nachbestellung unter Schwellwert, Vollausbau aller Hallen, Ranglisten und freiwillige Ziele prüfen | Offene Bestellung verhindert Doppelkauf. Volles Lager und fehlendes Geld erzeugen keine Phantomlieferung |

## Gesamtabnahme

Je Preisperiode alle Verarbeitungsstufen mit ihren Materialkosten vergleichen. R0 ohne Bonus durchspielen. Alle fünf Übergänge und ein volles R5-Grundstück prüfen. Unter Mehrspielerlast mit maximaler Hallenzahl, sichtbaren Lagerbeständen, Verkehr und NPCs Bildzeiten, Speicher, Serverlast und Warteschlangen protokollieren. Geräte und Grenzwerte vor Messung festlegen. Jede unterstützte Sprache mit schmalem Bildschirm und langen Texten prüfen. Fehlende reale Geräte als offen kennzeichnen.

[Belegformat](../workflow/WISSEN.md) verwenden. Fehlerbehebung erst nach Wiederholung des ursprünglichen Falls und eines benachbarten Ablaufs abnehmen.
