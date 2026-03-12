"""
src/menu.py
Main menu loop.
"""

from utils.display import print_banner, header, sep, error, info, prompt, C
from src.transaction import upi_transaction_entry
from src.crud import crud_menu


def main_menu() -> None:
    while True:
        print_banner()
        header(" Main Menu")
        print(f"  {C.WHITE}1.{C.RESET} Initiate UPI Transaction")
        print(f"  {C.WHITE}2.{C.RESET} CRUD Database")
        print(f"  {C.WHITE}Q.{C.RESET} Exit")
        sep()
        choice = prompt("Select").upper()

        if choice == "1":
            upi_transaction_entry()
        elif choice == "2":
            crud_menu()
        elif choice == "Q":
            info("Goodbye. Stay safe.")
            break
        else:
            error("Invalid option. Press 1, 2, or Q.")
