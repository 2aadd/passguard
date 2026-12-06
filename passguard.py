import argparse
import getpass
import math
import re
import string
import sys
import unicodedata
import warnings
from pathlib import Path


COMMON_PASSWORDS_FILE = Path(__file__).with_name("common.txt")
MAX_SCORE = 8
PATTERN_PENALTY = 2
KEYBOARD_ROWS = ("1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm")
KEYBOARD_SEQUENCES = {
    row[index:index + 4]
    for keys in KEYBOARD_ROWS
    for row in (keys, keys[::-1])
    for index in range(len(row) - 3)
}
REPEATED_CHARACTER = re.compile(r"(.)\1{2,}", re.IGNORECASE | re.DOTALL)
YEAR = re.compile(r"(?<!\d)(?:19|20)[0-9]{2}(?!\d)")
ASCII_POOLS = (
    string.ascii_lowercase, string.ascii_uppercase, string.digits,
    string.punctuation, " ",
)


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


def estimate_entropy(pw):
    """Estimate bits under uniform random sampling from the observed pools."""
    characters = set(pw)
    pool_size = sum(len(pool) for pool in ASCII_POOLS if characters.intersection(pool))
    pool_size += sum(
        not character.isascii() or not character.isprintable()
        for character in characters
    )
    return len(pw) * math.log2(pool_size) if pool_size else 0.0


def pattern_tips(pw, common_passwords):
    normalized = pw.casefold()
    is_common = normalized.strip() in common_passwords
    tips = []

    if is_common or any(
        len(word) >= 4 and word.isalpha() and word in normalized
        for word in common_passwords
    ):
        tips.append("Avoid common words or passwords.")
    if any(
        normalized[index:index + 4] in KEYBOARD_SEQUENCES
        for index in range(len(normalized) - 3)
    ):
        tips.append("Avoid keyboard sequences.")
    if REPEATED_CHARACTER.search(pw):
        tips.append("Avoid repeating the same character three or more times.")
    if YEAR.search(pw):
        tips.append("Avoid four-digit years.")

    return is_common, tips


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

    is_common, matched_patterns = pattern_tips(pw, common_passwords)
    score = 0 if is_common else max(0, score - PATTERN_PENALTY * len(matched_patterns))
    tips = matched_patterns + tips

    if score == MAX_SCORE:
        return score, "Strong", tips
    if score >= 5:
        return score, "Medium", tips
    return score, "Weak", tips


def estimate_guess_time(entropy, guesses_per_second):
    """Describe the approximate halfway point in an exhaustive search."""
    log_seconds = entropy - 1 - math.log2(guesses_per_second)
    if log_seconds < 0:
        return "Less than a second"
    seconds_per_year = 365 * 24 * 60 * 60
    if log_seconds >= math.log2(seconds_per_year * 10**12):
        return "At least a trillion years"

    seconds = 2 ** log_seconds
    for unit, duration in (("year", seconds_per_year), ("day", 86400),
                           ("hour", 3600), ("minute", 60)):
        if seconds >= duration:
            break
    else:
        unit, duration = "second", 1
    count = round(seconds / duration)
    suffix = "" if count == 1 else "s"
    return f"About {count:,} {unit}{suffix}"


def positive_int(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check password strength offline.")
    parser.add_argument(
        "--guesses-per-second", type=positive_int, metavar="RATE",
        help="show an estimated brute-force guess time at this rate",
    )
    args = parser.parse_args(argv)

    if not sys.stdin.isatty():
        print("Open an interactive terminal to enter a password securely.", file=sys.stderr)
        return 1

    try:
        common_passwords = load_common_passwords()
    except (OSError, UnicodeError):
        print(f"Unable to read {COMMON_PASSWORDS_FILE.name}.", file=sys.stderr)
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
    entropy = estimate_entropy(password)
    print(f"\nStrength   {rating}")
    print(f"Score      {score}/{MAX_SCORE}")
    print(f"Entropy    {entropy:.1f} bits (estimated)")

    if args.guesses_per_second is not None:
        guess_time = estimate_guess_time(entropy, args.guesses_per_second)
        print(f"Guess time {guess_time} at {args.guesses_per_second:,} guesses/sec (random model)")

    if tips:
        print("\nHow to improve")
        for tip in tips:
            print(f"  - {tip}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
