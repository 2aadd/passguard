# PassGuard

A beginner-friendly Python command-line tool that scores a sample password, estimates its entropy in bits, and flags common patterns. It runs offline, hides input as you type, and never prints, saves, or sends what you enter.

## Run locally

Use Python 3 and open a terminal in the repository folder. No third-party packages are required.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe passguard.py
```

**macOS or Linux**

```bash
python3 -m venv .venv
.venv/bin/python passguard.py
```

Type a sample password at the hidden prompt and press Enter. Run the command again to try another. Use sample passwords for demos and screenshots.

| Sample input | Rating | Score |
| --- | --- | --- |
| `abc123` | Weak | 0/8 |
| `Cedar7!trail` | Medium | 6/8 |
| `Cedar!7-Maple?29-River` | Strong | 8/8 |
| `Password2024!` | Weak | 2/8 |
| `Vexa9!QwEr-%%%m2` | Weak | 4/8 |

## Scoring

- Length earns 0 points under 8 characters, 2 points from 8 to 14 characters, or 4 points at 15 characters or more.
- Lowercase, uppercase, digits, and symbols earn 1 point each. Spaces are allowed and count toward length.
- A full match in `common.txt` scores 0 regardless of case or surrounding whitespace.
- The score drops by 2 for each pattern type found, with a minimum score of 0. PassGuard checks for common words from `common.txt`, four consecutive keys on a QWERTY row in either direction, runs of three or more identical characters, and years from 1900 through 2099. Word, sequence, and repeat checks ignore case.
- Scores of 0–4 are **Weak**, 5–7 are **Medium**, and 8 is **Strong**.

## Entropy and guess time

PassGuard estimates entropy as `length × log2(pool size)`. The pool includes each ASCII character group used (lowercase, uppercase, digits, punctuation, or space) plus each distinct character outside those groups. The estimate assumes independent, uniformly random choices. Predictable patterns can make a password much easier to guess. [NIST IR 8040](https://nvlpubs.nist.gov/nistpubs/ir/2016/NIST.IR.8040.pdf#page=23)

To also show the estimated average time for exhaustive guessing at one million guesses per second, pass a rate when starting PassGuard.

```powershell
.\.venv\Scripts\python.exe passguard.py --guesses-per-second 1000000
```

Guess time uses the same random model as the entropy estimate.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -v
```

On macOS or Linux, use `.venv/bin/python` in both commands.

The score is a learning exercise. For real authentication systems, see the [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) for guidance on length and blocking common passwords.

## Ethics and authorization

Scan or security-test only systems you own or have explicit written permission to test, and stay within the agreed scope. Unauthorized scanning or attacks can violate the law. PassGuard runs locally on your own machine and evaluates only the sample text you enter.
