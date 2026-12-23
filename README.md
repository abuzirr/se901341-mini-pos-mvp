# Mini Grocery Point-of-Sale & Inventory System (Mini POS) - MVP

Software Engineering (901341) | Al al-Bayt University | First Semester 2026-2027

## Overview
Final Stage 4 MVP release (no defense) within approved scope boundaries (4 tables, 3-Tier separation, FR-1 to FR-5, and NFRs):
- **FR-1:** Authentication & role guards (`Admin` / `User`, 403 on unauthorized access).
- **FR-2:** Browse & search items by keyword/category with low-stock visibility.
- **FR-3:** Atomic invoice creation (`BEGIN IMMEDIATE` / rollback) and stock deduction.
- **FR-4:** Invoice cancellation with automatic stock restoration.
- **FR-5:** Admin item management, low-stock report (< 5 units), and sales summary.

## Repository Structure
- `database/schema.sql` - Relational schema (`Users`, `Items`, `Invoices`, `Invoice_Items`).
- `src/pos_mvp.py` - Core `MiniPOS` implementation (SQLite).
- `tests/test_pos_mvp.py` - Unit tests covering `TC-01` to `TC-05`.

## How to Run & Test
python -m unittest discover -s tests -v

## Quick User Guide
- **Sign In:** Use `admin` / `admin123` (Admin) or `cashier` / `user123` (User); invalid credentials return `403`.
- **Search & Create Invoice:** Search items (e.g., `Milk`), verify stock, and confirm invoice to auto-deduct stock; over-stock requests are rejected.
- **Cancel Invoice:** Cancel by invoice ID to mark `Cancelled` and restore `Items.qty_stock`.
- **Admin & Reports:** Add/manage items as `Admin`, review low-stock alerts (< 5 units), and check sales summary.

## Individual Contribution Note
Submitted individually by محمد ابراهيم جبر ابو زر (Student ID: 2300902071, GitHub: `abuzirr`) due to lack of team response; Stage 3 notes addressed and pending instructor review.
