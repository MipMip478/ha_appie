# Changelog

Nieuwste bovenaan. Bij elke nieuwe versie: regel toevoegen, `version` in `manifest.json` ophogen en de README bijwerken zodat die alleen beschrijft wat er nú in zit.
Newest first. For every release: add an entry, bump `version` in `manifest.json` and update the README so it only describes what is in the integration now.

## 0.5.1.6 (fork MipMip478)
- `recipe_products`: betere `packs` plus nieuwe velden `packs_estimated` (true = schatting) en `pack_basis` (uitleg). Eetlepel/theelepel als 15/5 ml (1 g ≈ 1 ml tegen een verpakking in gram), aantal stuks uit de titel of maat (`12 stuks`, `4-pack`), `per stuk`, en blik/pak/zak/fles/pot/bosje als hele verpakkingen. Niet te vergelijken (bv. stuks tegen `per bosje`): 1 pak met `packs_estimated: true`.

## 0.5.1.5 (fork MipMip478)
- Laatste factuur: `toBePaid { amount { amount } }` (AH: CostOverviewPaymentItem.amount is een object).

## 0.5.1.4 (fork MipMip478)
- Laatste factuur: probeert na elkaar `costOverview`, `totalPrice` en per bestelling `order(id) { price }` voor het bedrag; ontbrekende factuurnummers uit de bestelgegevens. Een HTTP-fout van AH's GraphQL toont nu ook AH's eigen foutmelding.

## 0.5.1.3 (fork MipMip478)
- Nieuwe sensor **Laatste factuur** (bij *Bezorgdetails*): datum van de nieuwste bezorgde online bestelling; attributen `invoice_number`, `amount` (incl. btw), `to_pay`, `order_id`, `month_total`, `invoices` (laatste 10), `source`, `error`. Bedragen uit `orderFulfillments` → `costOverview`; kent AH die velden niet, dan alleen factuurnummers via de bestelgegevens (`source: order_details`, met de fout in `error`). Elk uur ververst.

## 0.5.1.2 (fork MipMip478)
- Nieuwe actie `ha_appie.recipe_products` (`recipe_id`, optioneel `persons`): een Allerhande-recept met per ingrediënt `text`, `name`, `amount`/`unit` (omgerekend), het AH-voorstel (`product_id`, `title`, `sales_unit_size`), `packs` (pakken voor dat aantal personen), `price`, `was`, `discount`, `unit_price`, `image`; plus `total`. Zonder AH-voorstel: `product_id` null en `packs` 0. Drie AH-opvragen per aanroep.

## 0.5.1.1 (fork MipMip478, op basis van PR #1 / 0.5.1)
- Nieuwe sensor **Boodschappenlijst**: per item naam, aantal, prijs, normale prijs, bonustekst, prijs per eenheid, foto en product_id (`items`), plus `total`, `bonus_saving` en `without_price`. Prijzen komen uit één product-zoekopdracht (per 50 producten).
- Bonus *Persoonlijk* en *Eerder gekocht*: `details` per aanbieding met kortingstekst, prijs, normale prijs, geldigheid (`start`/`end`), `product_ids` (alle producten van de aanbieding), `offer_id` en `bonus_type`. Attribuut `bonus_types` toont welke bonussecties AH deze week aanbiedt.
- Nieuwe sensor **Bonus Box**: uit een Bonus Box-sectie als AH die noemt, anders de te activeren aanbiedingen van de persoonlijke bonus (`source`), met `activated` en `to_activate`.

## 0.5.1
- Productinformatie: bestand tegen lijsten waar AH één object stuurt (gaf een fout). Acties geven bij een onverwacht AH-antwoord een duidelijke melding.

## 0.5.0
- Kassabon in detail: regels met productfoto's, kortingen en betaling van de laatste bon, eerdere bonnen, bespaard deze maand, uitgaven per maand; bon als PDF (bekijken of opslaan in een map).
- Bezorging: verwachte aankomst (track & trace), *wijzigen tot*, minimumbedrag, factuur als PDF; optioneel vrije bezorgmomenten voor een zelf ingevuld adres.
- Persoonlijke Bonus met prijzen en activatiestatus (`bonuspage/v1/personal`, valt terug op de oude bron).
- Favoriete winkel met openingstijden en *Laatste kans*; favorietenlijsten; bonuskaart als barcode (opt-in).
- Acties: productinformatie en barcode opzoeken, producten zoeken en toevoegen, Allerhande-recepten zoeken, bekijken en overnemen, PDF's opslaan, aan favorieten toevoegen.
- Opties: elk nieuw onderdeel is uit te zetten. Optionele AH-verzoeken die falen maken alleen die entiteit onbeschikbaar (debuglog), nooit de setup of een nieuwe login.
- Tokenvernieuwing kan niet meer twee keer tegelijk lopen (refresh-tokens zijn eenmalig).
- Ingebouwde dashboardkaart `custom:ha-appie-card` in AH-stijl met visuele editor (NL/EN, licht/donker, mobiel), zelf geregistreerd als Lovelace-resource.
- Integratie-icoon (`brand/`).
- README: 2FA-workaround en ander account koppelen zonder `_2`.

## Onbeperkt / unreleased (documentatie)
- README: bezorgmeldingen getest met een echte bezorging; voorbeeld-automation meldt `tijd_bekend` pas om 07:30 en met neutrale tekst. De exacte aankomsttijd is niet via de API beschikbaar.

## 0.4.0
- Recepten: opslaan (formulier of actie), kiezen in een dropdown, aantal personen, op de AH-lijst met verpakkingen naar boven afgerond, ingrediënten bewerken, product vastzetten per ingrediënt, vertaallijst.
- Producten zoeken met prijs, bonus en prijs per kg/liter.
- Productkeuze op beste overeenkomst, tolerant voor typefouten.
- Hernoemd naar HA Appie (domein `ha_appie`).

## 0.3.0
- Weeklijstje met vaste producten (aantal per product, één knop) en slim toevoegen aan de to-do.

## 0.2.0
- Boodschappenlijst als to-do, winkelmand, bestelinhoud, kassabonnen en Bonus-aanbiedingen.

## 0.1.0
- Bezorgstatus, bezorgslot en event.
