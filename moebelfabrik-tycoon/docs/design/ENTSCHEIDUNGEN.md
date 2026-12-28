# Entscheidungsregister

Stand 17.12.2026. Grundlage ist Jonas’ Planungsgespräch nach dem Test von West02. Die Kurzbegründungen erklären Änderungen. Zahlen und Detailregeln stehen ausschließlich im verlinkten Fachkapitel. **Gültig** beschreibt den Auftrag. **Vorschlag** ist eine prüfbare Annahme. **Offen** verlangt bei der angegebenen Phase Klärung. Keine dieser Kategorien belegt eine Implementierung.

| ID | Status | Beschluss und Folge |
|---|---|---|
| D01 | Gültig | [Blender zuerst](../plan/AS-blender.md). Erst die gemeinsame Gestaltung anhand von Modellen festlegen. West02 ist eine Referenz. Die aktuelle Terrain-Karte wird vollständig ersetzt. |
| D02 | Gültig | [Start](CORE.md) ersetzt Fundamentpflicht, früheres Startgeld und späteren Quadkauf aus [West02](../evidence/MA04T.md). Die erste Fahrt muss sofort möglich sein. |
| D03 | Gültig | [Feste Produktlinien](FERTIGUNG.md) ersetzen den freien Rezeptwechsel des [Prototyps](../archive/history/CORE-PROTOTYP.md). Der Spieler investiert bewusst in das Sortiment. |
| D04 | Gültig | [Handel](HANDEL.md) erlaubt jeden Verarbeitungsstand beim Händler. Der eigene Markt verkauft nur fertige Möbel. So finanziert Zwischenverkauf den Aufbau. |
| D05 | Gültig | [Interner Transport](HANDEL.md) zwischen Lagern bleibt Personalaufgabe. Das separate automatische Transportsystem entfällt. Maschinenbänder und das Sammelband bleiben. |
| D06 | Gültig | [Rebirths](FORTSCHRITT.md) erweitern den kaufbaren Umfang. Firmenbesitz und permanente Vorteile getrennt speichern. |
| D07 | Gültig | [Spielwelt](WELT.md) mit gleichen Grundstücken und organischem Straßennetz. Eigene Übersetzungen für alle Spielertexte. |

## Ergänzungen vom 17.12.2026

- **D08 · Gültig.** [Variante B](ART.md) ist nach der Überarbeitung von Quad und Maschinen am 17.12.2026 für die Serie freigegeben (O01).
- **D09 · Gültig.** [Mitarbeiter](FERTIGUNG.md) verwenden Freundesavatare. Die Größenfigur bleibt eine reine Maßhilfe.
- **D10 · Gültig, 22.12.2026.** Halle 1 behält eine automatische Linie. Rückband und Laufwege lassen keinen zweiten Platz, er liegt in [Halle 2](R201.md).
- **D11 · Gültig, 28.12.2026.** Tester behalten ihren Spielstand. Das öffentliche Spiel speichert weiter in `Friends1`.
- **D12 · Gültig, 28.12.2026.** Hecken und Gartenzäune bleiben durchfahrbar, damit Fahrzeuge nicht hängen bleiben. Offene Frage aus [F4](../evidence/F4.md).
- **D13 · Gültig, 28.12.2026.** Zuerst für Spieler ab 16 öffnen, danach für alle, sobald die Bedingungen von Roblox erfüllt sind. Ablauf in [F10](../plan/F10-veroeffentlichung.md).

## Offene Entscheidungen nach spätestem Klärungstermin

| ID | Termin | Offener Punkt und Arbeitsvorschlag |
|---|---|---|
| O02 | WM-01 | Grundstückszahl aus AS-07 anhand von Fläche und Wegen wählen. In WM-02 mit Fahrzeiten bestätigen. |
| O03 | SYS-01 | Profilmigration und Verhalten bei fehlendem Freundesavatar klären. Vorschlag für die Figur ist ein neutrales Ersatzmodell. |
| O04 | R0-01 | Preise, Verbräuche, Zeit, Belohnungen und Schutz vor Zahlungsunfähigkeit testen. Ziel ist eine spielbare erste Fahrt auch bei übersprungenem Tutorial. |
| O05 | R1-01 | Restware bei Linienverkauf. Linien sind nicht einzeln verkäuflich, beim Neustart verfällt Ware nach Rückfrage, siehe [RB-01](RB01.md). Vorschlag für umbaubare Linienplätze bleibt ein Verkaufsstopp bis zur Räumung. |
| O06 | je Lauf | R0 in [RB-01](RB01.md), R1 in [R1-01](R101.md), R2 in [R2-01](R201.md). R3 in [R3-01](R301.md). R4 in [R4-01](R401.md). |
| O07 | erledigt | Kleiner Lkw entlädt und lädt mit eigener Ladebordwand, siehe [R1-01](R101.md) und [T08](../evidence/R101.md). Zweite Automatik ab Stufe 2 in Halle 2, siehe [R2-01](R201.md). |
| O08 | erledigt für R1 | Fertigware sammelt sich auf der Palette und im vorhandenen Regal, eine Logistikkraft ist noch nicht nötig. |

Bei Änderungen eine neue ID mit Datum, Anlass, Entscheidung und Folgen anlegen. Den Vorgänger als abgelöst kennzeichnen und verlinken. Fachregel und Tests im selben Schritt aktualisieren. Ein einzelner Antwortbuchstabe ohne zugehörige Frage ist kein Beleg.
