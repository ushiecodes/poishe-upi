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


BANNER = r"""
  ____       _      _          _   _  ____    ___ 
 |  _ \  ___(_)___ | |__   ___| | | ||  _ \  |_ _|
 | |_) |/ _ \ / __|| '_ \ / _ \ | | || |_) |  | | 
 |  __/| (_) | (__ | | | ||  __/ |_| ||  __/   | | 
 |_|    \___/ \___||_| |_| \___|\___/ |_|      |___|
"""


def clear() -> None:
    os.system("cls" if sys.platform == "win32" else "clear")


def print_banner() -> None:
    clear()
    print(C.CYAN + C.BOLD + BANNER + C.RESET)
    print(f"  {C.DIM}Version  : {C.RESET}{C.WHITE}{APP_VERSION}{C.RESET}")
    print(f"  {C.DIM}Author   : {C.RESET}{C.WHITE}{AUTHOR}{C.RESET}")
    print(f"  {C.DIM}GitHub   : {C.RESET}{C.WHITE}{GITHUB}{C.RESET}")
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
