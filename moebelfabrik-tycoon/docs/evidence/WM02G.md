# WM-02G · Hofrechte und Navigation

Privater Test-Place 79033653140107, Version 187. Keine Veröffentlichung.

## Zwei lokale Studio-Clients

Der [Mehrspielertest](../../tools/studio/wm02-test-multiplayer.luau) startete zwei Clients über StudioTestService. Beide Avatare und HUDs waren bereit. Die erste Fassung wartete nur auf das HUD und konnte vor dem Avatar starten. Der korrigierte Durchlauf endete mit PASS. Der Test positionierte Figuren und Quads und nutzte den Aktionskanal der Bildschirmtaste. Das Testskript wurde wieder entfernt.

- Player1 bekam West, Player2 Heide. Beide konnten das Starterpaket holen.
- Auf West blieb der fremde Kaufbutton für Player2 gesperrt. Auch eine direkte Anfrage änderte keinen Kontostand. Nur Player1 zahlte für das Fundament einmalig 15 von 100 Dollar.
- Bei zwei Quads in derselben Marktbucht bekam nur das erste eine Reservierung. Der zweite Einkauf wurde abgewiesen. Nach dem Freimachen übernahm Player2 die Bucht.
- Zwei Anfragen mit demselben Kassenticket führten zu einer Abbuchung von 60 Dollar. Restbetrag 40 Dollar, beide Ladeplätze belegt.
- Beim Verlassen wurden Grundstück, Betrieb und Reservierung freigegeben.

Ein separater Desktop-Klick auf die Aktionstaste löste den Starterkauf aus. Ein echtes Mobilgerät steht noch aus.

## Straßenführung

[Generator](../../tools/studio/wm02-roads.py) und [Navigation](../../tools/studio/wm02-navigation.luau) verwenden das WM-01-Straßennetz mit 527 Knoten und acht Zielen. Der Pfeil zeigt den nächsten Wegabschnitt zur freien Bucht, die Anzeige die verbleibende Wegstrecke. Nach dem Einfahren auf das Zielgelände führt der Pfeil direkt zum Ziel. Zuvor zeigte er zurück zum Tor.

Der [Streckentest](../../tools/studio/wm02-test-navigation.luau) bestand alle 24 Richtungen in Zwei-Meter-Schritten zwischen sechs Höfen und beiden Zielen. Er prüft die Wegweisung rechnerisch. Bei einer zusätzlichen Fahrt mit Avatar und automatischer Lenkung allein anhand des HUD-Pfeils erreichte das Quad von West die Bucht Market2 nach 37,5 Sekunden mit der bisherigen Abstimmung. Die Anzeige verschwand bei der Reservierung.

![Wegführung auf der Straße](WM02-GuideRoad.jpg)
