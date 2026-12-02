"""Run: python3 -I tests/test_prices_bonus.py  (no Home Assistant needed). All data below is made up."""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "model", Path(__file__).parent.parent / "custom_components/ha_appie/model.py"
)
m = importlib.util.module_from_spec(spec)
sys.modules["model"] = m
spec.loader.exec_module(m)

# ---- shopping list prices (product search v2 by ids)
prices = m.parse_list_prices([
    {"webshopId": 111, "title": "Melk", "currentPrice": 0.99, "priceBeforeBonus": 1.29, "isBonus": True,
     "bonusMechanism": "25% korting", "unitPriceDescription": "prijs per liter 0.99",
     "images": [{"url": "https://example.invalid/s.jpg", "width": 200}]},
    {"webshopId": "222", "title": "Brood", "priceBeforeBonus": 2.49},  # no bonus: only priceBeforeBonus
    {"webshopId": 333, "currentPrice": 1.5, "priceBeforeBonus": 1.5, "isBonus": False},
    {"webshopId": 444, "currentPrice": 3.0, "priceBeforeBonus": 4.0, "isBonus": True,
     "discountLabels": [{"defaultDescription": "1 + 1 gratis"}]},
    {"title": "geen id"}, "junk", {"webshopId": "x"},
])
assert set(prices) == {111, 222, 333, 444}
assert prices[111].price == 0.99 and prices[111].was == 1.29 and prices[111].discount == "25% korting"
assert prices[111].unit_price == "prijs per liter 0.99" and prices[111].image == "https://example.invalid/s.jpg"
assert prices[222].price == 2.49 and prices[222].was is None and prices[222].discount is None
assert prices[333].price == 1.5 and prices[333].was is None and prices[333].discount is None
assert prices[444].discount == "1 + 1 gratis" and prices[444].was == 4.0
assert prices[111].as_dict()["price"] == 0.99
assert m.parse_list_prices(None) == {} and m.parse_list_prices({"x": 1}) == {}

# ---- bonus offers with product ids, period and type
offers = m.parse_bonus_offers({"bonusGroupOrProducts": [
    {"bonusGroup": {"id": "385568", "segmentDescription": "Alle AH kaas", "category": "Kaas",
                    "discountDescription": "2e halve prijs", "exampleFromPrice": 4.0, "exampleForPrice": 3.0,
                    "bonusStartDate": "2026-11-30", "bonusEndDate": "2026-12-06",
                    "products": [{"webshopId": 1}, {"webshopId": "2"}, {"webshopId": 1}, {"x": 1}, "junk"]}},
    {"bonusGroup": {"id": 7, "category": "Fruit", "products": [{"webshopId": 9}]}},
    {"product": {"webshopId": 5, "title": "Koffie", "currentPrice": 5.0, "priceBeforeBonus": 6.5,
                 "bonusMechanism": "VOOR 5.00", "bonusStartDate": "2026-11-30", "bonusEndDate": "2026-12-06",
                 "activationStatus": "ACTIVATED", "bonusSegmentId": 4242}},
    {"product": {"title": "zonder id", "activationStatus": "ACTIVATABLE"}},
    "junk",
]}, "PREVIOUSLY_BOUGHT")
g, g1, p, p2 = offers
assert g.title == "Alle AH kaas" and g.discount == "2e halve prijs" and g.price == 3.0 and g.was == 4.0
assert g.product_ids == (1, 2) and g.product_id is None and g.offer_id == "385568"
assert g.start == "2026-11-30" and g.end == "2026-12-06" and g.bonus_type == "PREVIOUSLY_BOUGHT"
assert g1.product_ids == (9,) and g1.product_id == 9 and g1.offer_id == "7"
assert p.product_ids == (5,) and p.product_id == 5 and p.activated is True and p.offer_id == "4242"
assert p2.product_ids == () and p2.product_id is None and p2.activated is False
d = g.as_dict()
assert d["product_ids"] == [1, 2] and d["start"] == "2026-11-30" and d["bonus_type"] == "PREVIOUSLY_BOUGHT"
# default type stays None (the v1 personal call)
assert m.parse_bonus_offers({"bonusGroupOrProducts": [{"product": {"webshopId": 1}}]})[0].bonus_type is None

# ---- recipe with products, prices and packs
recipe = {"id": 1, "title": "Pasta", "persons": 4,
          "ingredients": ["500 g gehakt", "2 uien", "1 el olijfolie", "Ingrediënten:", "peper"]}
sugg = {"500 g gehakt": (10, "AH Rundergehakt", "300 g"), "2 uien": (20, "AH Uien", "1 kg"),
        "1 el olijfolie": (30, "AH Olijfolie", "500 ml")}
pr = {10: m.ListPrice(3.5, 4.0, "25% korting", None, "img10"), 20: m.ListPrice(1.0, None, None, None, None)}
rows = m.recipe_shopping_lines(recipe, sugg, pr, 6)
assert [r["text"] for r in rows] == ["500 g gehakt", "2 uien", "1 el olijfolie", "peper"]  # heading skipped
g, u, o, pep = rows
assert g["product_id"] == 10 and g["amount"] == 750 and g["unit"] == "g" and g["packs"] == 3  # 750 g / 300 g
assert g["price"] == 3.5 and g["was"] == 4.0 and g["discount"] == "25% korting" and g["image"] == "img10"
assert u["packs"] == 1 and u["price"] == 1.0  # 3 onions vs '1 kg': not comparable, 1 pack
assert o["product_id"] == 30 and o["price"] is None and o["packs"] == 1  # no price known
assert pep["product_id"] is None and pep["packs"] == 0 and pep["title"] is None
# default persons = the recipe's
assert m.recipe_shopping_lines(recipe, sugg, pr)[0]["packs"] == 2  # 500 g / 300 g
assert m.recipe_shopping_lines({"ingredients": []}, {}, {}) == []

# ---- invoices of online orders (orderFulfillments CLOSED with costOverview)
from datetime import date
inv = m.parse_invoices({"orderFulfillments": {"result": [
    {"orderId": 1, "delivery": {"status": "DELIVERED", "slot": {"date": "2026-11-25"}},
     "totalPrice": {"totalPrice": {"amount": 220.0}},
     "costOverview": {"invoiceId": "3018325-00006", "aggregatedTotalPriceAfterDelivery": {"amount": 223.38},
                      "payments": {"toBePaid": [{"amount": {"amount": 0}}]}}},
    {"orderId": 2, "delivery": {"status": "DELIVERED", "slot": {"date": "2026-12-02"}},
     "totalPrice": {"totalPrice": {"amount": 150.5}}, "costOverview": {"invoiceId": None, "payments": {"toBePaid": {"amount": 150.5}}}},
    {"orderId": 3, "delivery": {"status": "CANCELLED", "slot": {"date": "2026-12-01"}}},
    {"orderId": "x", "delivery": {"status": "DELIVERED", "slot": {"date": "2026-12-01"}}}, "junk",
]}})
assert [i.order_id for i in inv] == [2, 1]  # newest first, cancelled and garbage skipped
assert inv[1].invoice_id == "3018325-00006" and inv[1].amount == 223.38 and inv[1].to_pay == 0.0
assert inv[0].invoice_id is None and inv[0].amount == 150.5 and inv[0].to_pay == 150.5
assert m.invoices_in_month(inv, 2026, 11) == 223.38 and m.invoices_in_month(inv, 2026, 12) == 150.5
assert inv[1].as_dict()["date"] == "2026-11-25" and m.parse_invoices(None) == []

# ---- pack estimates (examples from "Vegetarische wraps van de BBQ" for 13 persons)
pe = m.pack_estimate
assert pe(6.5, None, "per bosje", "AH Bosuitjes") == (1, True, "6,5 stuks; aantal stuks per verpakking (per bosje) niet bekend")
assert pe(13, None, "740 g", "AH Tortilla wraps large 12 stuks")[:2] == (2, False)
n, est, basis = pe(26, "el", "230 g", "AH Red Mexican salsa")
assert (n, est) == (2, True) and "390 ml" in basis and "1 g" in basis
assert pe(1300, "g", "200 g", "AH Kidneybonen")[:2] == (7, False)
assert pe(487.5, "g", "150 g", "AH Cheddar")[:2] == (4, False)
assert pe(2, "blikken", None, "x")[0] in (1, 2)  # unknown word stays safe
assert pe(2, "blik", "400 g", "AH Tomaten")[:2] == (1, True)  # blik vs grams: not comparable
assert pe(2, "blik", "per stuk", "AH Tomaten")[:2] == (2, False)
assert pe(3, None, "per stuk", "AH Avocado")[:2] == (3, False)
assert pe(5, None, "4-pack", "AH Eieren")[:2] == (2, False)  # '4-pack' read from the size
assert pe(2, "tl", "14 g", "Verstegen Tijm")[:2] == (1, True)
assert pe(1, "snufje", "100 g", "zout")[:2] == (1, True)
assert pe(None, None, "100 g", "x")[:2] == (1, True)
rows = m.recipe_shopping_lines({"persons": 4, "ingredients": ["2 el salsa", "peper"]},
                               {"2 el salsa": (5, "Salsa", "230 g")}, {}, 4)
assert rows[0]["packs_estimated"] is True and rows[0]["pack_basis"] and rows[1]["packs_estimated"] is False

print("prijzen, bonus, recept, pakken en facturen: tests geslaagd")
