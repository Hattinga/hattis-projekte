# Technischer Entwurf · vor SYS-01 gegen den Code prüfen

Die folgenden Zuständigkeiten sind ein Vorschlag. Vor Änderungen vorhandene Module in `src/` und die Zuordnung zum privaten Place prüfen. Wiederverwendbare Teile pro Anforderung zuordnen. Kein bestehender Speicherstand darf bei der Analyse überschrieben werden.

## Vertrauensgrenzen

Der Client sendet eine Absicht mit Ziel und Vorgangskennung. Der Server prüft Besitz, Entfernung, freigeschaltete Stufe, Menge, Geld, freien Platz und aktuelle Version. Autoritative Änderungen erfolgen serverseitig. Gemeinsam sichtbar sind Darstellungsdaten, übersetzbare Schlüssel und erlaubte Ansichten. Serverlogik und private Vorlagen getrennt halten, entsprechend dem [Roblox-Datenmodell](https://create.roblox.com/docs/projects/data-model).

## Ein Warenweg

1. Jede Einheit oder Charge besitzt stabile ID, Eigentümer, Typ, Bearbeitungsstufe, Restmenge und genau einen Ort. Hand, Quadplatz, Regalfach, Maschinenfach, Ablage, Palettenplatz und Markt sind Orte. Eine Palette besitzt eigene ID und Inhalt. Visualisierung und Summen leiten sich daraus ab.
2. Quelle und Ziel gemeinsam reservieren. Gleichzeitige Abholung durch zwei Mitarbeiter darf nur einmal gelingen. Freie Kapazität nach Größe und Reservierungen prüfen.
3. Bei erfolgreicher Aktion in einem serverseitigen Schritt umbuchen. Für Fertigung Eingänge verbrauchen und Ausgang erzeugen. Bei Verkauf Ware abbuchen und Geld gutschreiben. Wiederholte Anfragen für denselben Vorgang dürfen keine zweite Wirkung haben.
4. Bei Abbruch vor Abschluss Reservierung lösen, Figur freigeben, Ware am Ausgangsort erhalten. Bei Verbindungsverlust nach Abschluss den gespeicherten Stand wiedergeben. Keine Gutschrift aus einem Animationsereignis des Clients.
5. Regelmäßig je Eigentümer abgleichen, dass Eingang plus erzeugte Mengen abzüglich Verbrauch und Abgang dem vorhandenen Bestand entsprechen. Paletteninhalt nicht zweimal summieren.

## Speicherung und Konfiguration

- Profilversion, dauerhafte Daten und aktuellen Durchlauf trennen. Tutorialprämien, Transaktionen und Rebirth-Übergänge gegen Wiederholung sichern. Vor Reset Ziele und Lauf-ID gemeinsam prüfen. Unterbrochenen Übergang eindeutig wiederaufnehmen.
- Bei Lesefehler kein leeres Profil über alte Daten speichern. Migrationen zuerst an Profilkopien prüfen. Unbekannte Versionen geschützt lassen.
- Rezepte, Freischaltungen, Modellkennung, Kapazitäten, Preise und Textschlüssel in versionierten Katalogen führen. Fehlende Modellvarianten, Übersetzungen und unerreichbare Kaufbedingungen beim Prüfen melden.
- Für AS und IN pro Modell Quelle, Variante, Maße, Ursprung, bewegliche Gruppen, Anschlüsse und Exportversion erfassen. Spätere Uploads über einen gemeinsamen Ordner gemäß [ART](../design/ART.md). [Roblox-Modellspezifikationen](https://create.roblox.com/docs/art/modeling/specifications) vor Import neu prüfen. Geräteleistung mit vollständiger Szene separat messen.
