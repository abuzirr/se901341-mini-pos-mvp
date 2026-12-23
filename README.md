# Mini Grocery Point-of-Sale & Inventory System (Mini POS) - MVP

Software Engineering (901341) | Al al-Bayt University | First Semester 2026-2027

## Overview
Individual MVP submission for Stages 3 & 4 (3-Tier architecture, SQLite schema, CRUD logic, and unit tests) within approved scope boundaries:
- **FR-1:** Authentication & role guards (`Admin` / `User`, 403 on unauthorized access).
- **FR-2:** Browse & search items by keyword/category with low-stock visibility.
- **FR-3:** Atomic invoice creation (`BEGIN IMMEDIATE` / rollback) and stock deduction.
- **FR-4:** Invoice cancellation with automatic stock restoration.
- **FR-5:** Admin item management, low-stock report (< 5 units), and sales summary.

## Repository Structure
- `database/schema.sql` - Relational schema (`Users`, `Items`, `Invoices`, `Invoice_Items`).
- `src/pos_mvp.py` - Core `MiniPOS` implementation (SQLite).
- `tests/test_pos_mvp.py` - Unit tests covering `TC-01` to `TC-05`.

## How to Run Tests
python -m unittest discover -s tests -v

## Individual Contribution Note
Submitted individually by محمد ابراهيم جبر ابو زر (Student ID: 2300902071, GitHub: `abuzirr`) due to lack of team response; pending instructor review and approval.
