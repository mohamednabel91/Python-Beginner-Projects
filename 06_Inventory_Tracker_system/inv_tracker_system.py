# =============================================================================
# Project     : Inventory Tracker System
# File        : inv_tracker_system.py
# Description : Excel-based inventory tracker class to manage stock, audit logs, and export reorder reports.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""
==================================================
Project 6: Inventory Tracker System (v4.1 - Excel Edition)
Author: Mohamed Nabel (@mohamednabel91)
Description: Object-Oriented procurement & warehouse control system featuring:
             - Full Excel (.xlsx) Database Persistence using openpyxl
             - Multi-sheet Architecture (Inventory & Transactions Bin Card)
             - Formula Injection Protection (text cells stored as plain strings)
             - Safe Saving (temp file + automatic backup, survives crashes)
             - Damaged-file & Bad-data Detection on startup (nothing is lost silently)
             - Protection against overwriting edits made in Excel meanwhile
             - Automated Reorder Report Export to Styled Excel (.xlsx)
             - Capacity Management & Financial Valuation (KWD)
==================================================
"""

import math
import os
import shutil
import sys
from datetime import datetime

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

DATE_FORMAT = "%Y-%m-%d %H:%M"
TRANSACTION_TYPES = ("OPENING", "IN", "OUT")
MAX_PROBLEMS_SHOWN = 10

INVENTORY_HEADERS = [
    "Material Code",
    "Material Name",
    "Category",
    "Current Stock",
    "Max Capacity",
    "Reorder Point",
    "Unit Price (KWD)",
    "Total Value (KWD)",
]
TRANSACTION_HEADERS = [
    "Date & Time",
    "Type",
    "Material Code",
    "Quantity",
    "New Balance",
]
REPORT_HEADERS = [
    "Material Code",
    "Material Name",
    "Category",
    "Current Stock",
    "Reorder Point",
    "Max Capacity",
    "Suggested Order Qty",
    "Unit Price (KWD)",
    "Estimated Cost (KWD)",
]


class InventoryFileError(Exception):
    """Raised when the master Excel file can't be used safely."""


# --- Cell Value Converters (used when reading the Excel file) ---
def cell_text(value):
    """Returns a cell as clean text; an empty cell becomes '' (not 'None')."""
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)  # Excel stores 1001 as 1001.0
    return str(value).strip()


def cell_whole_number(value, label):
    """Returns a cell as an int, or raises ValueError with a clear message."""
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            pass
    raise ValueError(f"{label} must be a whole number (found {value!r})")


def cell_price(value, label):
    """Returns a cell as a finite float, or raises ValueError with a clear message."""
    if isinstance(value, (int, float, str)) and not isinstance(value, bool):
        try:
            number = float(value)
        except ValueError:
            number = math.nan
        if math.isfinite(number):
            return number
    raise ValueError(f"{label} must be a number (found {value!r})")


def is_empty_row(row):
    return all(cell_text(value) == "" for value in row)


class InventoryTracker:
    """Manages warehouse inventory, stock movements, and reports using Excel."""

    def __init__(self, filename="inventory_master.xlsx"):
        self.filename = filename
        root, ext = os.path.splitext(filename)
        self.backup_filename = f"{root}_backup{ext}"
        self.temp_filename = f"{root}_saving{ext}"
        self.unsaved_changes = False  # True when the last save to Excel failed
        self._last_mtime = None  # File time when we last loaded/saved it
        self.data = self.load_invtracker()

    # --- Styling Helpers ---
    def _style_worksheet(self, ws, headers, header_color):
        """Adds the header row with clean formatting and freezes it."""
        header_fill = PatternFill(
            start_color=header_color, end_color=header_color, fill_type="solid"
        )
        header_font = Font(bold=True, color="FFFFFF", size=11)
        thin_side = Side(style="thin", color="D9D9D9")
        thin_border = Border(
            left=thin_side, right=thin_side, top=thin_side, bottom=thin_side
        )

        ws.append(headers)
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border

        ws.row_dimensions[1].height = 24
        ws.freeze_panes = "A2"

    def _force_text(self, ws, row, columns):
        """Stores the given cells as plain text so Excel never treats them as formulas.

        openpyxl turns any string that starts with '=' into a formula, so a
        material name like '=1+1' would show up as 2 and the original text
        would be lost (formula injection).
        """
        for col in columns:
            ws.cell(row=row, column=col).data_type = "s"

    def _auto_fit_columns(self, ws):
        """Adjusts column widths automatically based on cell content."""
        for col in ws.columns:
            max_length = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max_length + 5

    def _new_sheet(self, wb, title, headers, header_color):
        ws = wb.create_sheet(title=title)
        self._style_worksheet(ws, headers, header_color)
        return ws

    # --- Loading (with validation) ---
    def load_invtracker(self):
        """Loads inventory and transactions from the master Excel file.

        Raises InventoryFileError instead of loading bad data, because the
        next save would otherwise overwrite the file and lose rows silently.
        """
        if not os.path.exists(self.filename):
            self.data = {"inventory": {}, "transactions": []}
            self.save_invtracker()
            return self.data

        try:
            wb = openpyxl.load_workbook(self.filename)
        except Exception as error:  # Damaged zip, not an .xlsx, unreadable, ...
            message = (
                f"Can't open '{self.filename}': the file is damaged or is not "
                f"an Excel workbook ({type(error).__name__})."
            )
            if os.path.exists(self.backup_filename):
                message += (
                    f"\n   A copy of the last good save exists: '{self.backup_filename}'."
                    f"\n   Rename it to '{self.filename}' to restore it."
                )
            raise InventoryFileError(message) from error

        for sheet in ("Inventory", "Transactions"):
            if sheet not in wb.sheetnames:
                raise InventoryFileError(
                    f"'{self.filename}' has no '{sheet}' sheet. "
                    "Is it really the inventory file?"
                )

        problems = []
        inventory = self._read_inventory(wb["Inventory"], problems)
        transactions = self._read_transactions(wb["Transactions"], problems, inventory)

        if problems:
            shown = "\n".join(f"   - {p}" for p in problems[:MAX_PROBLEMS_SHOWN])
            more = len(problems) - MAX_PROBLEMS_SHOWN
            if more > 0:
                shown += f"\n   ... and {more} more."
            raise InventoryFileError(
                f"'{self.filename}' contains invalid data. "
                f"Please fix it in Excel, then run the program again:\n{shown}"
            )

        self._last_mtime = os.path.getmtime(self.filename)
        return {"inventory": inventory, "transactions": transactions}

    def _read_inventory(self, ws, problems):
        inventory = {}
        rows = ws.iter_rows(min_row=2, max_col=7, values_only=True)
        for row_number, row in enumerate(rows, start=2):
            if is_empty_row(row):
                continue
            try:
                code, item = self._parse_inventory_row(row)
            except ValueError as error:
                problems.append(f"Inventory row {row_number}: {error}")
                continue
            if code in inventory:
                problems.append(f"Inventory row {row_number}: duplicate code '{code}'")
                continue
            inventory[code] = item
        return inventory

    def _parse_inventory_row(self, row):
        code = cell_text(row[0]).upper()
        name = cell_text(row[1])
        category = cell_text(row[2])
        if not code:
            raise ValueError("Material Code is empty")
        if not name:
            raise ValueError("Material Name is empty")
        if not category:
            raise ValueError("Category is empty")

        stock = cell_whole_number(row[3], "Current Stock")
        max_capacity = cell_whole_number(row[4], "Max Capacity")
        reorder_point = cell_whole_number(row[5], "Reorder Point")
        unit_price = cell_price(row[6], "Unit Price")

        if stock < 0:
            raise ValueError(f"Current Stock can't be negative ({stock})")
        if max_capacity <= 0:
            raise ValueError(f"Max Capacity must be greater than 0 ({max_capacity})")
        if stock > max_capacity:
            raise ValueError(
                f"Current Stock ({stock}) is more than Max Capacity ({max_capacity})"
            )
        if not 0 <= reorder_point <= max_capacity:
            raise ValueError(
                f"Reorder Point ({reorder_point}) must be between 0 and Max Capacity"
            )
        if unit_price <= 0:
            raise ValueError(f"Unit Price must be greater than 0 ({unit_price})")

        return code, {
            "name": name,
            "category": category,
            "stock": stock,
            "max_capacity": max_capacity,
            "reorder_point": reorder_point,
            "unit_price": unit_price,
        }

    def _read_transactions(self, ws, problems, inventory):
        transactions = []
        balances = {}  # Last balance seen for each material code
        skip_balance = set()  # Codes with a bad row: their balances can't be trusted
        rows = ws.iter_rows(min_row=2, max_col=5, values_only=True)
        for row_number, row in enumerate(rows, start=2):
            if is_empty_row(row):
                continue
            try:
                tx = self._parse_transaction_row(row)
            except ValueError as error:
                problems.append(f"Transactions row {row_number}: {error}")
                skip_balance.add(cell_text(row[2]).upper())
                continue

            if tx["code"] not in inventory:
                problems.append(
                    f"Transactions row {row_number}: code '{tx['code']}' "
                    "is not in the Inventory sheet"
                )
                continue

            transactions.append(tx)
            if tx["code"] in skip_balance:
                continue

            previous = balances.get(tx["code"], 0)
            if tx["type"] == "OPENING":
                expected = tx["qty"]
            elif tx["type"] == "IN":
                expected = previous + tx["qty"]
            else:  # OUT
                expected = previous - tx["qty"]
            if tx["new_stock"] != expected:
                problems.append(
                    f"Transactions row {row_number}: New Balance is "
                    f"{tx['new_stock']}, expected {expected}"
                )
                skip_balance.add(tx["code"])
            balances[tx["code"]] = tx["new_stock"]

        for code, balance in balances.items():
            if code not in skip_balance and balance != inventory[code]["stock"]:
                problems.append(
                    f"Inventory: '{code}' has Stock {inventory[code]['stock']}, "
                    f"but its last transaction balance is {balance}"
                )
        return transactions

    def _parse_transaction_row(self, row):
        if isinstance(row[0], datetime):  # Excel turns a retyped date into a real date
            date = row[0].strftime(DATE_FORMAT)
        else:
            date = cell_text(row[0])
        tx_type = cell_text(row[1]).upper()
        code = cell_text(row[2]).upper()
        if not date:
            raise ValueError("Date is empty")
        try:
            datetime.strptime(date, DATE_FORMAT)
        except ValueError:
            raise ValueError(f"Date must look like 2026-12-07 17:30 ({date})") from None
        if tx_type not in TRANSACTION_TYPES:
            raise ValueError(f"Type must be one of {', '.join(TRANSACTION_TYPES)}")
        if not code:
            raise ValueError("Material Code is empty")

        qty = cell_whole_number(row[3], "Quantity")
        new_stock = cell_whole_number(row[4], "New Balance")
        if qty <= 0:
            raise ValueError(f"Quantity must be greater than 0 ({qty})")
        if new_stock < 0:
            raise ValueError(f"New Balance can't be negative ({new_stock})")

        return {
            "date": date,
            "type": tx_type,
            "code": code,
            "qty": qty,
            "new_stock": new_stock,
        }

    # --- Saving (safe) ---
    def _build_workbook(self):
        """Creates the formatted workbook from the data in memory."""
        wb = openpyxl.Workbook()
        if wb.active is not None:
            wb.remove(wb.active)  # Start without the default empty sheet

        # 1. Inventory sheet
        ws_inv = self._new_sheet(wb, "Inventory", INVENTORY_HEADERS, "1F4E78")
        alert_fill = PatternFill(
            start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"
        )
        for code, info in self.data["inventory"].items():
            ws_inv.append(
                [
                    code,
                    info["name"],
                    info["category"],
                    info["stock"],
                    info["max_capacity"],
                    info["reorder_point"],
                    info["unit_price"],
                    round(info["stock"] * info["unit_price"], 3),
                ]
            )
            row = ws_inv.max_row
            self._force_text(ws_inv, row, (1, 2, 3))  # Code, Name, Category
            ws_inv.cell(row=row, column=7).number_format = "0.000"
            ws_inv.cell(row=row, column=8).number_format = "0.000"

            if info["stock"] <= info["reorder_point"]:
                for col_idx in range(1, len(INVENTORY_HEADERS) + 1):
                    ws_inv.cell(row=row, column=col_idx).fill = alert_fill
        self._auto_fit_columns(ws_inv)

        # 2. Transactions sheet (Bin Card)
        ws_tx = self._new_sheet(wb, "Transactions", TRANSACTION_HEADERS, "2F5597")
        for tx in self.data["transactions"]:
            ws_tx.append(
                [tx["date"], tx["type"], tx["code"], tx["qty"], tx["new_stock"]]
            )
            self._force_text(ws_tx, ws_tx.max_row, (1, 2, 3))  # Date, Type, Code
        self._auto_fit_columns(ws_tx)

        return wb

    def _changed_outside(self):
        """True if someone saved the file (e.g. in Excel) after we loaded it."""
        if self._last_mtime is None or not os.path.exists(self.filename):
            return False
        return os.path.getmtime(self.filename) != self._last_mtime

    def save_invtracker(self):
        """Saves everything to Excel. Returns True if the file was written.

        The workbook is written to a temporary file first and only then put in
        place of the real file, so a crash or power cut during saving can't
        damage it. The previous version is kept as a backup.
        """
        if self._changed_outside():
            answer = (
                input(
                    f"⚠️ '{self.filename}' was changed outside this program "
                    "after it was loaded.\n   Saving will OVERWRITE those changes. "
                    "Overwrite? (y/n): "
                )
                .strip()
                .lower()
            )
            if answer != "y":
                print(
                    "   Not saved. When you exit, you can save your changes to a new file with 'c'."
                )
                self.unsaved_changes = True
                return False

        try:
            self._build_workbook().save(self.temp_filename)
            if os.path.exists(self.filename):
                shutil.copy2(self.filename, self.backup_filename)
            os.replace(self.temp_filename, self.filename)
        except OSError as error:
            self._remove_temp_file()
            if isinstance(error, PermissionError):
                print(
                    f"❌ ERROR: Please close '{self.filename}' in Excel "
                    "first so changes can be saved!"
                )
            else:
                print(f"❌ ERROR: Could not save '{self.filename}': {error}")
            self.unsaved_changes = True
            return False

        self._last_mtime = os.path.getmtime(self.filename)
        self.unsaved_changes = False
        return True

    def save_copy(self):
        """Saves the current data to a new, timestamped file. Returns True if it worked."""
        root, ext = os.path.splitext(self.filename)
        copy_name = f"{root}_unsaved_{datetime.now():%Y-%m-%d_%H%M%S}{ext}"
        try:
            self._build_workbook().save(copy_name)
        except OSError as error:
            print(f"❌ ERROR: Could not save a copy: {error}")
            return False
        print(f"✅ Your changes were saved to '{copy_name}'.")
        return True

    def _remove_temp_file(self):
        try:
            if os.path.exists(self.temp_filename):
                os.remove(self.temp_filename)
        except OSError:
            pass  # Leftover temp file is harmless; it is overwritten next time

    def _report_save(self, success_message):
        """Saves to Excel, then prints the success message only if the save worked."""
        if self.save_invtracker():
            print(success_message)
        else:
            print(
                "⚠️ Change recorded in memory but NOT saved yet. "
                "It will be saved with your next action or when you exit."
            )

    # --- Input Helpers ---
    def _ask_text(self, prompt, field_name):
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print(f"⚠️ {field_name} cannot be empty!")

    def _ask_int(self, prompt, min_value, max_value=None, range_error=""):
        while True:
            try:
                value = int(input(prompt))
            except ValueError:
                print("⚠️ Invalid number! Enter a valid integer.")
                continue
            if value < min_value or (max_value is not None and value > max_value):
                print(f"⚠️ {range_error}")
                continue
            return value

    def _ask_price(self, prompt):
        while True:
            try:
                value = float(input(prompt))
            except ValueError:
                print("⚠️ Invalid price! Enter a valid number.")
                continue
            if not math.isfinite(value) or value <= 0:
                print("⚠️ Price must be a number greater than 0!")
                continue
            return value

    def _ask_existing_code(self):
        """Asks for a material code; returns it, or None if it doesn't exist."""
        code = input("Enter Material Code: ").strip().upper()
        if code not in self.data["inventory"]:
            print(f"⚠️ '{code}' not found in inventory!")
            return None
        return code

    def _record_transaction(self, tx_type, code, qty, new_stock):
        self.data["transactions"].append(
            {
                "date": datetime.now().strftime(DATE_FORMAT),
                "type": tx_type,
                "code": code,
                "qty": qty,
                "new_stock": new_stock,
            }
        )

    # --- Core Inventory Operations ---
    def add_material(self):
        material_code = input("Please Enter Material Code: ").strip().upper()
        if not material_code:
            print("❌ Material code cannot be empty!")
            return
        if material_code in self.data["inventory"]:
            print(f"⚠️ Material '{material_code}' already exists!")
            return

        name = self._ask_text("Material Name: ", "Name").title()
        category = self._ask_text(
            "Category Name (e.g., PPE, Tools): ", "Category"
        ).upper()
        stock = self._ask_int(
            "Please enter Current Stock: ", 0, range_error="Stock can't be less than 0!"
        )
        max_capacity = self._ask_int(
            "Max Capacity for this item: ",
            max(stock, 1),
            range_error=f"Max Capacity must be > 0 and at least equal to Current Stock ({stock})!",
        )
        reorder_point = self._ask_int(
            "Enter Reorder Point: ",
            0,
            max_capacity,
            range_error=f"Reorder Point must be between 0 and Max Capacity ({max_capacity})!",
        )
        unit_price = self._ask_price("Unit Price (KWD): ")

        self.data["inventory"][material_code] = {
            "name": name,
            "category": category,
            "stock": stock,
            "max_capacity": max_capacity,
            "reorder_point": reorder_point,
            "unit_price": unit_price,
        }
        if stock > 0:
            self._record_transaction("OPENING", material_code, stock, stock)

        self._report_save(f"✅ '{material_code}' added and saved to '{self.filename}'!")

    def receive_stock(self):
        material_code = self._ask_existing_code()
        if material_code is None:
            return

        item = self.data["inventory"][material_code]
        available_space = item["max_capacity"] - item["stock"]
        if available_space == 0:
            print(
                f"⚠️ '{material_code}' is already at max capacity ({item['max_capacity']})!"
            )
            return

        qty = self._ask_int(
            f"Please enter Received Quantity (Space available: {available_space}): ",
            1,
            available_space,
            range_error=f"Quantity must be between 1 and {available_space} (max capacity {item['max_capacity']})!",
        )

        item["stock"] += qty
        self._record_transaction("IN", material_code, qty, item["stock"])
        self._report_save(
            f"✅ '{qty}' pcs added successfully! New balance: {item['stock']}"
        )

    def issue_stock(self):
        material_code = self._ask_existing_code()
        if material_code is None:
            return

        item = self.data["inventory"][material_code]
        if item["stock"] == 0:
            print(f"⚠️ '{material_code}' is out of stock!")
            return

        qty_issue = self._ask_int(
            f"Enter Quantity to issue (Available: {item['stock']}): ",
            1,
            item["stock"],
            range_error=f"Quantity must be between 1 and {item['stock']} (available stock)!",
        )

        item["stock"] -= qty_issue
        self._record_transaction("OUT", material_code, qty_issue, item["stock"])
        self._report_save(
            f"✅ '{qty_issue}' pcs of '{material_code}' issued successfully! "
            f"Remaining: {item['stock']}"
        )

        if item["stock"] <= item["reorder_point"]:
            print(
                f"🚨 LOW STOCK ALERT: '{material_code}' reached reorder point "
                f"({item['stock']} <= {item['reorder_point']})!"
            )

    # --- Reporting & Excel Export Methods ---
    def reorder_report(self):
        if not self.data["inventory"]:
            print("📭 Inventory is empty!")
            return

        print("\n🚨 REORDER ALERT REPORT")
        print("=" * 65)
        reorder_items = []

        for code, info in self.data["inventory"].items():
            if info["stock"] <= info["reorder_point"]:
                suggested_qty = info["max_capacity"] - info["stock"]
                est_cost = round(suggested_qty * info["unit_price"], 3)
                print(
                    f"⚠️ [{code}] {info['name']} | Stock: {info['stock']} "
                    f"(ROP: {info['reorder_point']}) | Suggested Order: {suggested_qty} pcs"
                )
                reorder_items.append((code, info, suggested_qty, est_cost))

        if not reorder_items:
            print("✅ All items are above reorder point!")
            print("=" * 65)
            return

        print("=" * 65)
        export_choice = (
            input("Export this Reorder Report to Excel (.xlsx)? (y/n): ")
            .strip()
            .lower()
        )
        if export_choice == "y":
            self.export_reorder_excel(reorder_items)

    def export_reorder_excel(self, reorder_items):
        """Exports low-stock items to a dated, management-ready Excel report."""
        report_filename = f"reorder_report_{datetime.now():%Y-%m-%d_%H%M%S}.xlsx"

        wb = openpyxl.Workbook()
        default_sheet = wb.active
        if default_sheet is not None:
            wb.remove(default_sheet)
        ws = self._new_sheet(wb, "Reorder Report", REPORT_HEADERS, "C00000")

        total_est_cost = 0
        for code, info, suggested_qty, est_cost in reorder_items:
            total_est_cost += est_cost
            ws.append(
                [
                    code,
                    info["name"],
                    info["category"],
                    info["stock"],
                    info["reorder_point"],
                    info["max_capacity"],
                    suggested_qty,
                    info["unit_price"],
                    est_cost,
                ]
            )
            row = ws.max_row
            self._force_text(ws, row, (1, 2, 3))  # Code, Name, Category
            ws.cell(row=row, column=8).number_format = "0.000"
            ws.cell(row=row, column=9).number_format = "0.000"

        # Total row at the bottom
        ws.append([""] * 7 + ["TOTAL ESTIMATED COST:", round(total_est_cost, 3)])
        total_row = ws.max_row
        ws.cell(row=total_row, column=8).font = Font(bold=True)
        ws.cell(row=total_row, column=9).font = Font(bold=True)
        ws.cell(row=total_row, column=9).number_format = "0.000"

        self._auto_fit_columns(ws)

        while True:
            try:
                wb.save(report_filename)
                print(
                    f"📊 Reorder report exported successfully to '{report_filename}'!"
                )
                return
            except PermissionError:
                answer = input(
                    f"❌ '{report_filename}' is open in Excel. Close it and press "
                    "Enter to retry (or type 'q' to cancel): "
                )
                if answer.strip().lower() == "q":
                    print("Report was not exported.")
                    return

    def view_inventory(self):
        if not self.data["inventory"]:
            print("📭 Inventory is empty!")
            return

        print("\n📦 CURRENT INVENTORY & VALUATION REPORT")
        print("=" * 75)
        total_value = 0

        for code, info in self.data["inventory"].items():
            item_value = info["stock"] * info["unit_price"]
            total_value += item_value
            occupancy = (
                info["stock"] / info["max_capacity"]
            ) * 100  # capacity > 0 is guaranteed
            print(
                f"🔹 [{code}] {info['name']} ({info['category']}) | "
                f"Stock: {info['stock']}/{info['max_capacity']} ({occupancy:.1f}%) | "
                f"Value: {item_value:.3f} KWD"
            )

        print("=" * 75)
        print(f"💰 TOTAL WAREHOUSE VALUATION: {total_value:.3f} KWD")
        print("=" * 75)

    def view_transactions(self):
        if not self.data["transactions"]:
            print("📭 No transactions recorded yet!")
            return

        print("\n📜 WAREHOUSE TRANSACTION HISTORY (BIN CARD)")
        print("=" * 70)
        for tx in self.data["transactions"]:
            print(
                f"🕒 {tx['date']} | [{tx['type']:<7}] | "
                f"Code: {tx['code']} | Qty: {tx['qty']} | Balance: {tx['new_stock']}"
            )
        print("=" * 70)

    # --- CLI Interface ---
    def show_menu(self):
        print("\n" + "=" * 50)
        print("   📦 INVENTORY TRACKER SYSTEM (v4.1 - Excel)")
        print("=" * 50)
        print("1. Add New Material")
        print("2. Receive Stock (IN)")
        print("3. Issue Stock (OUT)")
        print("4. View Inventory & Valuation Report")
        print("5. View & Export Reorder Alert Report")
        print("6. View Transaction History")
        print("7. Exit")
        print("=" * 50)

    def exit_safely(self):
        """Retries any failed save before exiting. Returns True if the program may exit."""
        while self.unsaved_changes:
            print(f"⚠️ You have changes that were not saved to '{self.filename}'.")
            answer = (
                input(
                    "Close the file in Excel, then press Enter to retry "
                    "(or type 'q' to quit WITHOUT saving or 'c' to save with new name): "
                )
                .strip()
                .lower()
            )
            if answer == "q":
                confirm = (
                    input("Are you sure? Unsaved changes will be LOST (y/n): ")
                    .strip()
                    .lower()
                )
                if confirm == "y":
                    print("👋 Goodbye! (unsaved changes were discarded)")
                    return True
                continue
            elif answer == "c":
                if self.save_copy():
                    print("👋 Goodbye! Your changes are in the new file.")
                    return True
                continue
            self.save_invtracker()
        print(f"👋 Goodbye! All data is saved safely in '{self.filename}'.")
        return True

    def main(self):
        actions = {
            "1": self.add_material,
            "2": self.receive_stock,
            "3": self.issue_stock,
            "4": self.view_inventory,
            "5": self.reorder_report,
            "6": self.view_transactions,
        }
        while True:
            self.show_menu()
            choice = input("Choose (1-7): ").strip()
            if choice in actions:
                actions[choice]()
            elif choice == "7":
                if self.exit_safely():
                    break
            else:
                print("❌ Invalid choice! Please enter a number from 1 to 7.")

    def run(self):
        """Runs the menu; Ctrl+C or closed input ends it with a clear message."""
        try:
            self.main()
        except (KeyboardInterrupt, EOFError):
            print("\n⛔ Program interrupted.")
            if self.unsaved_changes:
                print(f"⚠️ Your last changes were NOT saved to '{self.filename}'.")
            else:
                print(f"✅ All completed operations are saved in '{self.filename}'.")


if __name__ == "__main__":
    try:
        tracker = InventoryTracker()
    except InventoryFileError as error:
        print(f"❌ {error}")
        sys.exit(1)
    except (KeyboardInterrupt, EOFError):
        print("\n⛔ Program interrupted.")
        sys.exit(1)
    tracker.run()
