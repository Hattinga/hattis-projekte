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

Offen bleiben ein eigenständiges Regalfach über die Werkbank hinaus, reale Altprofilkopien, Sprachübernahme beim späteren Rebirth und Geräteprüfung. Die Tests verwendeten isolierte Testprofile und simulierte Altstände. Keine Veröffentlichung.

Neuer Spielstand zum Testen: Attribut `WMSaveScope` am Workspace auf einen neuen Namen setzen.
