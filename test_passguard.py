import math

import pytest

from passguard import (
    assess_password,
    estimate_entropy,
    estimate_guess_time,
    load_common_passwords,
    main,
)


@pytest.fixture(scope="module")
def common_passwords():
    return load_common_passwords()


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("abc123", (0, "Weak")),
        ("Cedar7!trail", (6, "Medium")),
        ("Cedar!7-Maple?29-River", (8, "Strong")),
    ],
)
def test_week_one_scores(password, expected, common_passwords):
    assert assess_password(password, common_passwords)[:2] == expected


def test_exact_common_password_ignores_case_and_outer_whitespace(common_passwords):
    score, rating, tips = assess_password("   AdMiN123\t", common_passwords)
    assert (score, rating) == (0, "Weak")
    assert "Avoid common words or passwords." in tips


def test_common_word_and_year_both_reduce_score(common_passwords):
    score, rating, tips = assess_password("Password2024!", common_passwords)
    assert (score, rating) == (2, "Weak")
    assert "Avoid common words or passwords." in tips
    assert "Avoid four-digit years." in tips


@pytest.mark.parametrize("sequence", ["1234", "QwEr", "4321", "TrEw"])
def test_keyboard_sequence_lowers_long_password_rating(sequence, common_passwords):
    score, rating, tips = assess_password(f"Vexa9!{sequence}-Lm8Zs2", common_passwords)
    assert (score, rating) == (6, "Medium")
    assert "Avoid keyboard sequences." in tips


def test_repeated_characters_lower_score(common_passwords):
    score, rating, tips = assess_password("Vexa9!pPp-Lm8Zs2", common_passwords)
    assert (score, rating) == (6, "Medium")
    assert "Avoid repeating the same character three or more times." in tips


@pytest.mark.parametrize("year", ["1998", "2004", "2099"])
def test_standalone_years_lower_score(year, common_passwords):
    score, rating, tips = assess_password(f"Vexa9!{year}-Lm8Zs2", common_passwords)
    assert (score, rating) == (6, "Medium")
    assert "Avoid four-digit years." in tips


def test_overlapping_patterns_each_apply(common_passwords):
    score, rating, tips = assess_password("Vexa9!1999-Lm8Zs2", common_passwords)
    assert (score, rating) == (4, "Weak")
    assert "Avoid repeating the same character three or more times." in tips
    assert "Avoid four-digit years." in tips


def test_year_inside_longer_number_is_ignored(common_passwords):
    score, rating, tips = assess_password("Vexa9!920047-Lm8Zs2", common_passwords)
    assert (score, rating) == (8, "Strong")
    assert not tips


@pytest.mark.parametrize(
    ("password", "pool_size"),
    [("mza", 26), ("Aa7!", 94), ("A a7!", 95), ("ağ€", 28), ("98", 10)],
)
def test_entropy_uses_character_pool(password, pool_size):
    assert estimate_entropy(password) == pytest.approx(len(password) * math.log2(pool_size))


def test_empty_password_has_zero_entropy():
    assert estimate_entropy("") == 0.0


@pytest.mark.parametrize(
    ("entropy", "rate", "expected"),
    [
        (10, 1024, "Less than a second"),
        (11, 128, "About 8 seconds"),
        (10000, 1, "At least a trillion years"),
    ],
)
def test_guess_time(entropy, rate, expected):
    assert estimate_guess_time(entropy, rate) == expected


def test_cli_prints_entropy_and_pattern_tips(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin.isatty", lambda: True)
    monkeypatch.setattr("getpass.getpass", lambda prompt: "Password2024!")
    assert main(["--guesses-per-second", "1000000"]) == 0
    output = capsys.readouterr().out
    assert "2/8" in output
    assert "85.2 bits (estimated)" in output
    assert "Avoid common words or passwords." in output
    assert "Avoid four-digit years." in output
    assert "at 1,000,000 guesses/sec" in output
    assert "Password2024!" not in output


def test_cli_rejects_zero_guess_rate(capsys):
    with pytest.raises(SystemExit) as error:
        main(["--guesses-per-second", "0"])
    assert error.value.code == 2
    assert "expected a positive integer" in capsys.readouterr().err
