"""
utils/display.py
Terminal colours, banners, separators.
"""

import os
import sys
from utils.config import APP_VERSION, AUTHOR, GITHUB


class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    CYAN   = "\033[96m"
    WHITE  = "\033[97m"
    DIM    = "\033[2m"
    MAGENTA = "\033[95m"


def _hyperlink(url: str, text: str) -> str:
    """OSC 8 hyperlink — clickable in Windows Terminal, iTerm2, most modern terminals."""
    return f"\033]8;;{url}\033\\{text}\033]8;;\033\\"


BANNER = r"""
  ____       _      _          _   _  ____   ___ 
 |  _ \  ___(_)___ | |__   ___| | | ||  _ \ |_ _|
 | |_) |/ _ \ / __|| '_ \ / _ \ | | || |_) | | | 
 |  __/| (_) | (__ | | | ||  __/ |_| ||  __/ | | 
 |_|    \___/ \___||_| |_| \___|\___/ |_|   |___|
"""

TAGLINE = "  A terminal-based UPI payment simulator with RFID tag support\n  via Arduino Nano and MySQL. Built with Python 3.12, runs on CLI."


def clear() -> None:
    os.system("cls" if sys.platform == "win32" else "clear")


def print_banner() -> None:
    clear()
    print(C.CYAN + C.BOLD + BANNER + C.RESET)
    print(C.DIM + "  " + "─" * 50 + C.RESET)
    print(C.WHITE + TAGLINE + C.RESET)
    print(C.DIM + "  " + "─" * 50 + C.RESET)
    print()
    print(f"  {C.DIM}version  {C.RESET}{C.GREEN}{APP_VERSION}{C.RESET}   "
          f"{C.DIM}author  {C.RESET}{C.WHITE}{AUTHOR}{C.RESET}")
    print(f"  {C.DIM}github   {C.RESET}{C.MAGENTA}{_hyperlink(GITHUB, GITHUB)}{C.RESET}")
    print()


def sep(char: str = "─", width: int = 52, color: str = C.DIM) -> None:
    print(color + char * width + C.RESET)


def header(title: str) -> None:
    sep()
    print(f"  {C.BOLD}{C.CYAN}{title}{C.RESET}")
    sep()


def success(msg: str) -> None:
    print(f"  {C.GREEN}✔  {msg}{C.RESET}")


def error(msg: str) -> None:
    print(f"  {C.RED}✘  {msg}{C.RESET}")


def info(msg: str) -> None:
    print(f"  {C.YELLOW}→  {msg}{C.RESET}")


def prompt(msg: str) -> str:
    return input(f"  {C.CYAN}»  {C.RESET}{msg}: ").strip()


def prompt_secret(msg: str) -> str:
    import getpass
    return getpass.getpass(f"  {C.CYAN}»  {C.RESET}{msg}: ").strip()
