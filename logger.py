# logger.py
from colorama import init, Fore, Back, Style

init(autoreset=True)

def info(message):
    print(f"{Back.BLUE}{Fore.WHITE}[INFO] {message}{Style.RESET_ALL}")

def success(message):
    print(f"{Back.GREEN}{Fore.BLACK}[SUCCESS] {message}{Style.RESET_ALL}")

def warning(message):
    print(f"{Back.YELLOW}{Fore.BLACK}[WARNING] {message}{Style.RESET_ALL}")

def error(message):
    print(f"{Back.RED}{Fore.WHITE}[ERROR] {message}{Style.RESET_ALL}")