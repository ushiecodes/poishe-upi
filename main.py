"""
main.py
Entry point for Poishe UPI CLI application.
"""

import sys
from dotenv import load_dotenv
load_dotenv()

def main():
    try:
        from src.menu import main_menu
        main_menu()
    except KeyboardInterrupt:
        print("\n\n  Interrupted. Exiting.\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
