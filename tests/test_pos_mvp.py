import unittest
from pathlib import Path
from src.pos_mvp import MiniPOS


class TestMiniPOSMVP(unittest.TestCase):
    def setUp(self):
        self.pos = MiniPOS(":memory:")
        schema_path = Path(__file__).resolve().parent.parent / "database" / "schema.sql"
        self.pos.init_schema(schema_path.read_text(encoding="utf-8"))
        self.pos.seed_defaults()

    def test_tc01_auth_and_roles(self):
        user = self.pos.login("cashier", "user123")
        self.assertEqual(user["role"], "User")
        with self.assertRaises(PermissionError):
            self.pos.login("cashier", "wrong")

    def test_tc02_browse_and_search(self):
        results = self.pos.search_items(keyword="Milk")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["name_item"], "Milk 1L")

    def test_tc03_create_invoice_and_block_overstock(self):
        user = self.pos.login("cashier", "user123")
        inv_id = self.pos.create_invoice(user["id_user"], [(1, 2)])
        self.assertIsNotNone(inv_id)
        milk = self.pos.search_items(keyword="Milk")[0]
        self.assertEqual(milk["qty_stock"], 10)
        with self.assertRaises(ValueError):
            self.pos.create_invoice(user["id_user"], [(1, 999)])

    def test_tc04_cancel_invoice_restores_stock(self):
        user = self.pos.login("cashier", "user123")
        inv_id = self.pos.create_invoice(user["id_user"], [(1, 3)])
        self.pos.cancel_invoice(inv_id)
        milk = self.pos.search_items(keyword="Milk")[0]
        self.assertEqual(milk["qty_stock"], 12)

    def test_tc05_admin_guard_and_reports(self):
        with self.assertRaises(PermissionError):
            self.pos.add_item_admin("User", "Tea", "Beverages", 2.0, 10)
        admin = self.pos.login("admin", "admin123")
        self.pos.add_item_admin(admin["role"], "Tea", "Beverages", 2.0, 10)
        low = self.pos.low_stock_report(5)
        self.assertTrue(any(i["name_item"] == "Bread" for i in low))
        summary = self.pos.sales_summary()
        self.assertIn("total_sales", summary)


if __name__ == "__main__":
    unittest.main()
