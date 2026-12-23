CREATE TABLE IF NOT EXISTS Users (
    id_user INTEGER PRIMARY KEY AUTOINCREMENT,
    name_full TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('Admin', 'User'))
);

CREATE TABLE IF NOT EXISTS Items (
    id_item INTEGER PRIMARY KEY AUTOINCREMENT,
    name_item TEXT NOT NULL,
    category TEXT NOT NULL,
    price_unit REAL NOT NULL CHECK (price_unit >= 0),
    qty_stock INTEGER NOT NULL CHECK (qty_stock >= 0)
);

CREATE TABLE IF NOT EXISTS Invoices (
    id_invoice INTEGER PRIMARY KEY AUTOINCREMENT,
    id_user INTEGER NOT NULL,
    date_invoice TEXT NOT NULL,
    amount_total REAL NOT NULL CHECK (amount_total >= 0),
    status TEXT NOT NULL CHECK (status IN ('Completed', 'Cancelled', 'Modified')),
    FOREIGN KEY (id_user) REFERENCES Users(id_user)
);

CREATE TABLE IF NOT EXISTS Invoice_Items (
    id_detail INTEGER PRIMARY KEY AUTOINCREMENT,
    id_invoice INTEGER NOT NULL,
    id_item INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    subtotal REAL NOT NULL CHECK (subtotal >= 0),
    FOREIGN KEY (id_invoice) REFERENCES Invoices(id_invoice),
    FOREIGN KEY (id_item) REFERENCES Items(id_item)
);
