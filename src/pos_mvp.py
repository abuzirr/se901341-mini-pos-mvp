import sqlite3
from datetime import datetime


class MiniPOS:
    def __init__(self, db_path: str = ":memory:"):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")

    def init_schema(self, schema_sql: str):
        self.conn.executescript(schema_sql)
        self.conn.commit()

    def seed_defaults(self):
        users = [
            ("Admin User", "admin", "admin123", "Admin"),
            ("Cashier One", "cashier", "user123", "User"),
        ]
        self.conn.executemany(
            "INSERT OR IGNORE INTO Users (name_full, username, password, role) VALUES (?, ?, ?, ?)",
            users,
        )
        items = [
            ("Milk 1L", "Dairy", 1.50, 12),
            ("Bread", "Bakery", 0.50, 4),
            ("Rice 5kg", "Grains", 7.00, 8),
        ]
        for name, cat, price, qty in items:
            exists = self.conn.execute(
                "SELECT 1 FROM Items WHERE name_item = ?", (name,)
            ).fetchone()
            if not exists:
                self.conn.execute(
                    "INSERT INTO Items (name_item, category, price_unit, qty_stock) VALUES (?, ?, ?, ?)",
                    (name, cat, price, qty),
                )
        self.conn.commit()

    # FR-1: Authentication & Roles
    def login(self, username: str, password: str):
        row = self.conn.execute(
            "SELECT id_user, name_full, username, role FROM Users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()
        if not row:
            raise PermissionError("403: Invalid credentials or unauthorized access.")
        return dict(row)

    # FR-2: Browse & Search
    def search_items(self, keyword: str = "", category: str = ""):
        sql = "SELECT id_item, name_item, category, price_unit, qty_stock FROM Items WHERE 1=1"
        params = []
        if keyword:
            sql += " AND name_item LIKE ?"
            params.append(f"%{keyword}%")
        if category:
            sql += " AND category = ?"
            params.append(category)
        rows = self.conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    # FR-3: Create Invoice (Atomic ACID)
    def create_invoice(self, user_id: int, lines: list[tuple[int, int]]):
        try:
            self.conn.execute("BEGIN IMMEDIATE;")
            total = 0.0
            prepared = []
            for item_id, qty in lines:
                if qty <= 0:
                    raise ValueError("Quantity must be greater than zero.")
                item = self.conn.execute(
                    "SELECT id_item, price_unit, qty_stock FROM Items WHERE id_item = ?",
                    (item_id,),
                ).fetchone()
                if not item:
                    raise ValueError(f"Item {item_id} not found.")
                if item["qty_stock"] < qty:
                    raise ValueError(f"Insufficient stock for item {item_id}.")
                subtotal = round(item["price_unit"] * qty, 2)
                total += subtotal
                prepared.append((item_id, qty, subtotal))

            now = datetime.now().isoformat(timespec="seconds")
            cur = self.conn.execute(
                "INSERT INTO Invoices (id_user, date_invoice, amount_total, status) VALUES (?, ?, ?, 'Completed')",
                (user_id, now, round(total, 2)),
            )
            invoice_id = cur.lastrowid

            for item_id, qty, subtotal in prepared:
                self.conn.execute(
                    "INSERT INTO Invoice_Items (id_invoice, id_item, quantity, subtotal) VALUES (?, ?, ?, ?)",
                    (invoice_id, item_id, qty, subtotal),
                )
                self.conn.execute(
                    "UPDATE Items SET qty_stock = qty_stock - ? WHERE id_item = ?",
                    (qty, item_id),
                )
            self.conn.commit()
            return invoice_id
        except Exception:
            self.conn.rollback()
            raise

    # FR-4: Cancel Invoice & Restore Stock
    def cancel_invoice(self, invoice_id: int):
        try:
            self.conn.execute("BEGIN IMMEDIATE;")
            inv = self.conn.execute(
                "SELECT id_invoice, status FROM Invoices WHERE id_invoice = ?",
                (invoice_id,),
            ).fetchone()
            if not inv:
                raise ValueError("Invoice not found.")
            if inv["status"] == "Cancelled":
                raise ValueError("Invoice is already cancelled.")

            details = self.conn.execute(
                "SELECT id_item, quantity FROM Invoice_Items WHERE id_invoice = ?",
                (invoice_id,),
            ).fetchall()
            for d in details:
                self.conn.execute(
                    "UPDATE Items SET qty_stock = qty_stock + ? WHERE id_item = ?",
                    (d["quantity"], d["id_item"]),
                )
            self.conn.execute(
                "UPDATE Invoices SET status = 'Cancelled' WHERE id_invoice = ?",
                (invoice_id,),
            )
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    # FR-5: Admin Manage & Reports
    def add_item_admin(self, role: str, name_item: str, category: str, price_unit: float, qty_stock: int):
        if role != "Admin":
            raise PermissionError("403: Admin role required.")
        cur = self.conn.execute(
            "INSERT INTO Items (name_item, category, price_unit, qty_stock) VALUES (?, ?, ?, ?)",
            (name_item, category, price_unit, qty_stock),
        )
        self.conn.commit()
        return cur.lastrowid

    def low_stock_report(self, threshold: int = 5):
        rows = self.conn.execute(
            "SELECT id_item, name_item, qty_stock FROM Items WHERE qty_stock < ?",
            (threshold,),
        ).fetchall()
        return [dict(r) for r in rows]

    def sales_summary(self):
        row = self.conn.execute(
            "SELECT COUNT(*) AS invoice_count, COALESCE(SUM(amount_total), 0) AS total_sales "
            "FROM Invoices WHERE status != 'Cancelled'"
        ).fetchone()
        return dict(row)
