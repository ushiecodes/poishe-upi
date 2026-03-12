"""
src/transaction.py
Handles the full UPI transaction flow including balance check and transfer.
"""

from __future__ import annotations
from decimal import Decimal

from auth.security import verify_pin
from db import queries
from utils.display import (
    header, success, error, info, prompt, prompt_secret, sep, C
)
from utils.rfid_reader import read_rfid_input
from utils.validators import is_valid_amount


def operations_menu(upi_id: str) -> None:
    """Post-login operations menu for a verified user."""
    user = queries.fetch_user(upi_id)
    while True:
        header(f" Operations  [{upi_id}]  {user['full_name']}")
        print(f"  {C.WHITE}1.{C.RESET} Check Balance")
        print(f"  {C.WHITE}2.{C.RESET} Initiate Transaction")
        print(f"  {C.WHITE}Q.{C.RESET} Back to Main Menu")
        sep()
        choice = prompt("Select").upper()

        if choice == "1":
            _show_balance(upi_id)
        elif choice == "2":
            _initiate_transaction(upi_id)
        elif choice == "Q":
            break
        else:
            error("Invalid option.")


def _show_balance(upi_id: str) -> None:
    balance = queries.fetch_balance(upi_id)
    if balance is None:
        error("Could not fetch balance.")
        return
    sep()
    print(f"\n  {C.BOLD}{C.GREEN}  Available Balance:  ₹{balance:,.2f}{C.RESET}\n")
    sep()
    input(f"  {C.DIM}Press Enter to continue...{C.RESET}")


def _initiate_transaction(sender_upi: str) -> None:
    header(" Initiate UPI Transaction")

    # Step 1 — Receiver UPI via RFID
    info("Step 1/3 — Scan receiver's UPI tag")
    try:
        receiver_upi = read_rfid_input("Scan receiver UPI tag")
    except KeyboardInterrupt:
        info("Transaction cancelled.")
        return

    if receiver_upi == sender_upi:
        error("Cannot transfer to yourself.")
        return

    receiver = queries.fetch_user(receiver_upi)
    if not receiver:
        error(f"Receiver UPI '{receiver_upi}' not found in system.")
        return
    info(f"Receiver: {receiver['full_name']}  [{receiver_upi}]")

    # Step 2 — Amount
    info("Step 2/3 — Enter amount")
    while True:
        raw = prompt("Amount (₹)")
        if raw.upper() == "Q":
            info("Transaction cancelled.")
            return
        ok, amount = is_valid_amount(raw)
        if ok:
            break
        error("Enter a valid positive number.")

    # Step 3 — PIN verification
    info("Step 3/3 — Enter your UPI PIN")
    for attempt in range(3):
        pin_input = prompt_secret("Your UPI PIN")
        sender = queries.fetch_user(sender_upi)
        if verify_pin(pin_input, sender["upi_pin"]):
            break
        remaining = 2 - attempt
        if remaining > 0:
            error(f"Wrong PIN. {remaining} attempt(s) left.")
        else:
            error("PIN verification failed. Transaction aborted.")
            return

    # Execute
    result = queries.execute_transfer(sender_upi, receiver_upi, Decimal(str(amount)))

    sep()
    if result["status"] == "SUCCESS":
        success("Transaction Successful!")
        print()
        print(f"  {C.RED}  {sender_upi} ({sender['full_name']})  debited   -₹{amount:,.2f}{C.RESET}")
        print(f"  {C.GREEN}  {receiver_upi} ({receiver['full_name']})  credited  +₹{amount:,.2f}{C.RESET}")
        print()
        print(f"  {C.DIM}Your new balance: ₹{result['sender_balance_after']:,.2f}{C.RESET}")
    else:
        error(f"Transaction Failed: {result['msg']}")
    sep()
    input(f"  {C.DIM}Press Enter to continue...{C.RESET}")


def upi_transaction_entry() -> None:
    """Entry point from main menu — scans sender UPI and routes to operations."""
    header(" Initiate UPI Transaction")
    info("Scan your UPI tag to authenticate")

    try:
        upi_id = read_rfid_input("Scan your UPI tag")
    except KeyboardInterrupt:
        info("Returning to main menu.")
        return

    user = queries.fetch_user(upi_id)
    if not user:
        error(f"UPI ID '{upi_id}' not found in the system.")
        info("Go to  CRUD Database  to register a new user.")
        input(f"\n  {C.DIM}Press Enter to return...{C.RESET}")
        return

    success(f"Welcome, {user['full_name']}!")
    operations_menu(upi_id)
