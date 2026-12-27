# F9 · Produkte zum Anlegen

Stand 27.12.2026. **Noch nichts angelegt.** Das passiert erst nach dem Ja von Jonas zu dieser Liste. Preise aus dem [Konzept](F9-robux-shop.md), Startwerte zum Testen.

| Icon | Name in Roblox | Art | Robux | Schlüssel im Code | Nummer |
|---|---|---|---|---|---|
| <img src="../../assets/marketing/produkte/double.png" width="64"> | Double Sales | Game Pass | 299 | `Double` | offen |
| <img src="../../assets/marketing/produkte/order.png" width="64"> | Big Order (15 min) | Produkt | 29 | `BigOrder` | offen |
| <img src="../../assets/marketing/produkte/small.png" width="64"> | Small Money Pack | Produkt | 25 | `MoneySmall` | offen |
| <img src="../../assets/marketing/produkte/medium.png" width="64"> | Medium Money Pack | Produkt | 75 | `MoneyMedium` | offen |
| <img src="../../assets/marketing/produkte/large.png" width="64"> | Large Money Pack | Produkt | 179 | `MoneyLarge` | offen |

## Texte

| Produkt | Beschreibung in Roblox (Englisch) | Auf Deutsch |
|---|---|---|
| Double Sales | Every furniture sale pays double, forever. Stays after a restart. | Jeder Möbelverkauf bringt das Doppelte, für immer. Bleibt nach einem Neustart. |
| Big Order | Every sale pays its normal price once more for 15 minutes of play. The time only runs while you play. Buying again adds 15 minutes. | Jeder Verkauf bringt 15 Minuten lang den normalen Preis noch einmal dazu. Die Zeit läuft nur im Spiel. Ein weiterer Kauf hängt 15 Minuten an. |
| Small Money Pack | Factory money for your current run. The amount grows with your progress and is shown in the game. Money is lost when you restart. | Geld für deinen aktuellen Lauf. Der Betrag wächst mit deinem Fortschritt und steht im Spiel. Beim Neustart verfällt Geld. |
| Medium Money Pack | 3.5 times the small pack. The amount grows with your progress and is shown in the game. Money is lost when you restart. | Das 3,5-Fache vom kleinen Paket, sonst gleich. |
| Large Money Pack | 10 times the small pack. The amount grows with your progress and is shown in the game. Money is lost when you restart. | Das Zehnfache vom kleinen Paket, sonst gleich. |

Im Spiel stehen eigene Texte in allen sieben Sprachen, der Preis kommt live von Roblox.

**So viel Geld ist in den Paketen:** im ersten Lauf 250, 875 oder 2.500 $, im fünften 150.000, 525.000 oder 1.500.000 $.

**Pass und Großauftrag zusammen** bringen das Dreifache.

## Einstellungen beim Anlegen

- **Außerhalb des Spiels verkaufen („Listed“): vorerst aus.** Dort sieht man weder den Geldbetrag noch die Warnung vor dem Neustart. Nach einem echten Testkauf neu entscheiden.
- **Regionale Preise:** Bei Pässen sind sie von Haus aus an und dürfen so bleiben.
- **Icons:** 512 × 512, das Wichtige liegt im Kreis.

## Ablauf nach dem Ja

1. Die fünf Produkte im Creator Dashboard anlegen, Icons hochladen.
2. Nummern in `tools/studio/wm02-premium.luau` eintragen. Ab dann ist der Shop-Knopf sichtbar.
3. Für die Tester veröffentlichen und alle alten Server beenden.
4. Jonas macht einen echten Testkauf, am besten das kleine Geldpaket. Prüfen, dass das Geld genau einmal kommt und nach dem Neubeitritt noch da ist.
