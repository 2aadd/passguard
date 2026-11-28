import getpass
import sys
import unicodedata
import warnings
from pathlib import Path


COMMON_PASSWORDS_FILE = Path(__file__).with_name("common_passwords.txt")
MAX_SCORE = 8


def check_length(pw):
    if len(pw) >= 15:
        return 4
    if len(pw) >= 8:
        return 2
    return 0


def check_lowercase(pw):
    return any(character.islower() for character in pw)


def check_uppercase(pw):
    return any(character.isupper() for character in pw)


def check_digits(pw):
    return any(character.isdigit() for character in pw)


def check_symbols(pw):
    return any(unicodedata.category(character)[0] in "PS" for character in pw)


def load_common_passwords():
    return {
        line.strip().casefold()
        for line in COMMON_PASSWORDS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }


def assess_password(pw, common_passwords):
    score = check_length(pw)
    tips = []

    if score < 4:
        tips.append("Use at least 15 characters.")

    checks = (
        (check_lowercase, "Add at least one lowercase letter."),
        (check_uppercase, "Add at least one uppercase letter."),
        (check_digits, "Add at least one digit."),
        (check_symbols, "Add at least one symbol."),
    )

    for check, tip in checks:
        if check(pw):
            score += 1
        else:
            tips.append(tip)

    if pw.strip().casefold() in common_passwords:
        tips.insert(0, "Choose a different password. This one is commonly used.")
        return 0, "Weak", tips

    if score == MAX_SCORE:
        return score, "Strong", tips
    if score >= 5:
        return score, "Medium", tips
    return score, "Weak", tips


def main():
    if not sys.stdin.isatty():
        print("Open an interactive terminal to enter a password securely.", file=sys.stderr)
        return 1

    try:
        common_passwords = load_common_passwords()
    except (OSError, UnicodeError):
        print("Unable to read common_passwords.txt.", file=sys.stderr)
        return 1

    print("PassGuard | Password strength checker")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            password = getpass.getpass("Enter a password (hidden): ")
    except getpass.GetPassWarning:
        print("Open an interactive terminal to enter a password securely.", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nPassword check cancelled.", file=sys.stderr)
        return 1

    score, rating, tips = assess_password(password, common_passwords)
    print(f"\nStrength   {rating}")
    print(f"Score      {score}/{MAX_SCORE}")

    if tips:
        print("\nHow to improve")
        for tip in tips:
            print(f"  - {tip}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
