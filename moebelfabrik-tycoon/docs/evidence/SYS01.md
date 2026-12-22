# SYS-01 · Speicherstand, erster Teil

22.12.2026, privater Place 79033653140107. Gespeichert wird in einem eigenen Test-DataStore `Werkstueck_Test`, Bereich `Studio`. Alte Prototyp-Speicherstände werden nicht gelesen oder verändert.

[Speicherschleife](../../tools/studio/wm02-save.luau) auf Basis der Sitzungssperre aus P04. Gesichert werden Geld, Startpaket, Bauteile, Ware mit Ort und Zuschnitt. Nach einer Änderung spätestens nach etwa 7 s, außerdem beim Verlassen. Ein Absturz kann diese letzten Sekunden kosten. Ein unterbrochener Zuschnitt beginnt neu. Das Quad steht nach dem Beitritt wieder auf dem Hof. Lässt sich der Stand nicht sicher laden, wird der Spieler mit Hinweis getrennt und nichts überschrieben.

- [Fehlertest](../../tools/studio/wm02-test-save.luau) mit simuliertem Speicher: 16 Prüfungen bestanden. Lesefehler, verlorener und verspäteter Schreibvorgang, fremde Sitzung, Absturz, ungültige Baulisten, Profil ohne Baufortschritt.
- Echter DataStore, Bereich `QA_20261222_1`: vier Bauteile, 23 $ und laufender Zuschnitt nach Neustart erhalten. Kollisionen und sechs verbleibende Buttons passend.
- [Zwei Clients](../../tools/studio/wm02-test-multiplayer.luau), Bereich `QA_20261222_2`: PASS. Letzter Kauf nach dem Verlassen gespeichert und Sperre frei.

![Hof nach dem Wiedereinstieg](SYS01-Rejoin.jpg)

## T01 · Sprache und Wiedereinstieg

Der [Katalog](../../tools/studio/wm02-text.luau) enthält 91 Schlüssel für Deutsch, Englisch, Spanisch, Französisch, brasilianisches Portugiesisch, Italienisch und Polnisch. Die Erkennung verwendet zuerst die Roblox-Sprache, nach dem Laden die bestätigte Profilwahl. Nicht unterstützte Sprachen fallen auf Englisch zurück. Der [Profiltest](../../tools/studio/wm02-test-language.luau) prüft alte Profile ohne Sprachwahl, alle sieben Sprachcodes und die Ablehnung ungültiger Werte.

In Studio startete das isolierte Profil QA_LANG_2212B mit 100 Dollar und der deutschen Vorauswahl. Spanisch per Klick bestätigt, über den Sprachbutton wieder geöffnet, Polnisch gewählt. Nach erneutem Beitritt blieben Polnisch und 100 Dollar erhalten, der Dialog blieb geschlossen. Am Starterbutton waren Titel und Aktion in allen sieben Sprachen sichtbar. Ungültige Remote-Anfragen mit einem unbekannten Code und einer Tabelle änderten die Auswahl nicht.

![Sprachwahl mit deutscher Vorschau im polnischen Spiel](SYS01-Lang.jpg)

## T03 · Übergabe und Abbruch

Die [Serverlogik](../../tools/studio/wm02-game.server.luau) gleicht bei jeder Übergabe die vom HUD gesendete Revision mit dem zuletzt synchronisierten Bestand ab. Zwei normale Handpakete kosteten insgesamt 60 Dollar. Zwei Stow-Anfragen zur Revision 7 im Abstand von 620 ms verschoben ein Paket. Der nächste Klick im HUD verschob das zweite. Zwei Take-Anfragen mit Revision 9 holten nur eines zurück. Eine Anfrage fern vom Quad blieb wirkungslos.

Abbruch während des Zuschnitts und Wiedereinstieg mit 40 Dollar, Normal4 und Normal5. Nach Abschluss und Abholung waren vier Meshteile von Normal4 an der Figur und vier von Normal5 am Quad befestigt. Die 160 Wirtschaftsprüfungen einschließlich Kapazitätsgrenzen und die 16 Speicherprüfungen bestanden erneut.

[Zwei-Client-Test](../../tools/studio/wm02-test-multiplayer.luau) im Bereich QA_LANG_MP_2212C bestanden. Player1 konnte am fremden Quad kein Paket nehmen. Player2 entnahm das große Paket und lud es wieder auf. Die Prüfung verglich die Teile mit der Blender-Vorlage und kontrollierte die Befestigung an Figur bzw. Fahrgestell. Bucht und Profil wurden beim Verlassen freigegeben, 40 Dollar gespeichert. Die temporären Skripte wurden entfernt und der normale Speicherbereich wiederhergestellt. Ausgangsversion 194, anschließend privat gespeichert.

## T03 · Regalfach

22.12.2026, Version 209. Das Lagerregal ist der 22. Baukauf (12 $, nach dem Fundament). Modell aus AS-04, bereits früher hochgeladen, jetzt Teil von `ServerStorage.OP_Plot`. Acht Fächer mit je zwei Einheiten, also ein großes oder zwei normale Pakete je Fach. E lagert ein, solange die Hand etwas trägt, sonst nimmt E Ware heraus: Holz, bei belegter Werkbank Bretter. Liegt beides im Regal, bietet ein zweiter Knopf die andere Sorte an.

- [Wirtschaftstest](../../tools/studio/wm02-test-economy.luau): 220 Schritte bestanden, darunter volles Regal, gemischte Größen, fremder Besitzer und Bestandssumme.
- [Speichertest](../../tools/studio/wm02-test-save.luau) mit simulierten Ausfällen: 19 von 20 Prüfungen im Gesamtlauf bestanden. Die letzte scheiterte an veralteten Testdaten (Regalware ohne Regal, wird richtig abgelehnt). Testdaten korrigiert und diese Prüfung einzeln bestanden, Gesamtlauf danach nicht wiederholt. Profile ohne Regalfächer behalten alles und bekommen leere Fächer.
- Play-Test im Bereich `QA_T03_1797928771`, Testguthaben 1.000 $: zwei Anfragen mit derselben Revision im Abstand von 620 ms buchen einmal, beim Einlagern wie beim Herausnehmen. Anfrage vom Baumarkt aus und ungültige Werte wirkungslos. Bei 15 von 16 bleibt ein großes Paket in der Hand. Holz per Mausklick entnommen, während E Bretter anbot.
- Wiedereinstieg mit 14 Einheiten im Regal, 2 in der Hand, fertigem Zuschnitt und 463 $ unverändert, neun Pakete sichtbar. In der gebauten Halle berührt das Regal weder Wand noch Einrichtung.

![Volles Regal mit Auswahl](SYS01-Shelf.jpg)

Für den Test wurde die Figur versetzt, nicht gelaufen. Nicht geprüft: zwei Clients am Regal, Handy. Holz und Bretter sehen als Paket noch gleich aus. Liegen normale und große Holzpakete im Regal, bestimmt die Fachreihenfolge, welches zuerst kommt.

Offen bleiben reale Altprofilkopien, Sprachübernahme beim späteren Rebirth und Geräteprüfung. Die Tests verwendeten isolierte Testprofile und simulierte Altstände. Keine Veröffentlichung.

Neuer Spielstand zum Testen: Attribut `WMSaveScope` am Workspace auf einen neuen Namen setzen.
