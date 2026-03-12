"""
src/crud.py
Full CRUD for users + top-up operations.
"""

from __future__ import annotations

from auth.security import hash_pin
from db import queries
from utils.display import (
    header, success, error, info, prompt, prompt_secret, sep, C
)
from utils.rfid_reader import read_rfid_input
from utils.validators import is_valid_upi_id, is_valid_amount, is_valid_pin


def crud_menu() -> None:
    while True:
        header(" CRUD Database")
        print(f"  {C.WHITE}1.{C.RESET} Create New User")
        print(f"  {C.WHITE}2.{C.RESET} Update User Credentials")
        print(f"  {C.WHITE}3.{C.RESET} Delete User")
        print(f"  {C.WHITE}4.{C.RESET} Add Money to Account")
        print(f"  {C.WHITE}5.{C.RESET} List All Users")
        print(f"  {C.WHITE}Q.{C.RESET} Back to Main Menu")
        sep()
        choice = prompt("Select").upper()

        if choice == "1":
            _create_user()
        elif choice == "2":
            _update_user()
        elif choice == "3":
            _delete_user()
        elif choice == "4":
            _top_up()
        elif choice == "5":
            _list_users()
        elif choice == "Q":
            break
        else:
            error("Invalid option.")


# ─── Create ────────────────────────────────────────────────────────────────────

def _create_user() -> None:
    header(" Create New User")
    info("Scan new user's RFID tag for UPI ID")

    try:
        upi_id = read_rfid_input("Scan UPI tag")
    except KeyboardInterrupt:
        info("Cancelled.")
        return

    if queries.fetch_user(upi_id):
        error(f"UPI ID '{upi_id}' already exists.")
        return

    full_name = prompt("Full Name")
    if not full_name:
        error("Full name cannot be empty.")
        return

    phone = prompt("Phone Number (optional, press Enter to skip)")

    while True:
        pin = prompt_secret("Set UPI PIN (4–6 digits)")
        if not is_valid_pin(pin):
            error("PIN must be 4–6 numeric digits.")
            continue
        confirm = prompt_secret("Confirm UPI PIN")
        if pin != confirm:
            error("PINs do not match.")
            continue
        break

    hashed = hash_pin(pin)
    user_id = queries.insert_user(upi_id, full_name, phone or None, hashed)
    sep()
    success(f"User created!  ID: {user_id}  UPI: {upi_id}  Name: {full_name}")
    sep()
    input(f"  {C.DIM}Press Enter to continue...{C.RESET}")


# ─── Update ─────────────────────────────────────────────────────────────────────

def _update_user() -> None:
    header(" Update User")
    info("Scan RFID tag for the user to update")

    try:
        upi_id = read_rfid_input("Scan UPI tag")
    except KeyboardInterrupt:
        info("Cancelled.")
        return

    user = queries.fetch_user(upi_id)
    if not user:
        error(f"No user found for UPI '{upi_id}'.")
        return

    info(f"Editing: {user['full_name']}  [{upi_id}]")
    info("Leave blank to keep current value.")

    full_name = prompt(f"Full Name [{user['full_name']}]") or None
    phone     = prompt(f"Phone [{user.get('phone', '—')}]") or None

    new_pin = None
    change_pin = prompt("Change UPI PIN? (y/n)").lower()
    if change_pin == "y":
        while True:
            p = prompt_secret("New UPI PIN")
            if not is_valid_pin(p):
                error("PIN must be 4–6 digits.")
                continue
            c = prompt_secret("Confirm PIN")
            if p != c:
                error("PINs do not match.")
                continue
            new_pin = hash_pin(p)
            break

    updated = queries.update_user(upi_id, full_name, phone, new_pin)
    sep()
    if updated:
        success("User updated successfully.")
    else:
        info("No changes were made.")
    sep()
    input(f"  {C.DIM}Press Enter to continue...{C.RESET}")


# ─── Delete ─────────────────────────────────────────────────────────────────────

def _delete_user() -> None:
    header(" Delete User")
    info("Scan RFID tag of the user to delete")

    try:
        upi_id = read_rfid_input("Scan UPI tag")
    except KeyboardInterrupt:
        info("Cancelled.")
        return

    user = queries.fetch_user(upi_id)
    if not user:
        error(f"No user found for UPI '{upi_id}'.")
        return

    info(f"You are about to permanently delete: {user['full_name']}  [{upi_id}]")
    confirm = prompt("Type DELETE to confirm (or Q to cancel)").upper()
    if confirm != "DELETE":
        info("Deletion cancelled.")
        return

    deleted = queries.delete_user(upi_id)
    sep()
    if deleted:
        success(f"User '{user['full_name']}' deleted.")
    else:
        error("Deletion failed.")
    sep()
    input(f"  {C.DIM}Press Enter to continue...{C.RESET}")


# ─── Top-up ─────────────────────────────────────────────────────────────────────

def _top_up() -> None:
    header(" Add Money to Account")
    info("Scan RFID tag to identify the account")

    try:
        upi_id = read_rfid_input("Scan UPI tag")
    except KeyboardInterrupt:
        info("Cancelled.")
        return

    user = queries.fetch_user(upi_id)
    if not user:
        error(f"UPI '{upi_id}' not found.")
        return

    current = queries.fetch_balance(upi_id)
    info(f"Account: {user['full_name']}  |  Current balance: ₹{current:,.2f}")

    while True:
        raw = prompt("Amount to add (₹)")
        if raw.upper() == "Q":
            info("Cancelled.")
            return
        ok, amount = is_valid_amount(raw)
        if ok:
            break
        error("Enter a valid positive amount.")

    done = queries.top_up_balance(upi_id, amount)
    sep()
    if done:
        new_bal = queries.fetch_balance(upi_id)
        success(f"Added ₹{amount:,.2f} to {user['full_name']}'s account.")
        print(f"  {C.DIM}New balance: ₹{new_bal:,.2f}{C.RESET}")
    else:
        error("Top-up failed.")
    sep()
    input(f"  {C.DIM}Press Enter to continue...{C.RESET}")


# ─── List ────────────────────────────────────────────────────────────────────────

def _list_users() -> None:
    header(" All Registered Users")
    users = queries.list_all_users()
    if not users:
        info("No users registered yet.")
    else:
        print(f"  {'UPI ID':<13}  {'Name':<20}  {'Phone':<14}  {'Balance':>12}  {'Created'}")
        sep(char="·")
        for u in users:
            print(
                f"  {C.CYAN}{u['upi_id']:<13}{C.RESET}  "
                f"{u['full_name']:<20}  "
                f"{(u.get('phone') or '—'):<14}  "
                f"{C.GREEN}₹{float(u['balance']):>11,.2f}{C.RESET}  "
                f"{C.DIM}{str(u['created_at'])[:16]}{C.RESET}"
            )
    sep()
    input(f"  {C.DIM}Press Enter to continue...{C.RESET}")
