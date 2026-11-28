# PassGuard

A beginner-friendly Python command-line tool that scores a sample password and gives a tip for each rule it misses. It runs offline on your own machine, hides input as you type, and never prints, saves, or sends what you enter.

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

## Scoring

- Length earns 0 points under 8 characters, 2 points from 8 to 14 characters, or 4 points at 15 characters or more.
- Lowercase, uppercase, digits, and symbols earn 1 point each. Spaces are allowed and count toward length.
- Scores of 0–4 are **Weak**, 5–7 are **Medium**, and 8 is **Strong**. A match in `common_passwords.txt` is always **Weak** with a score of 0, regardless of case or surrounding whitespace.

The score is a learning exercise. For real authentication systems, see the [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) for guidance on length and blocking common passwords.

## Ethics and authorization

Scan or security-test only systems you own or have explicit written permission to test, and stay within the agreed scope. Unauthorized scanning or attacks can violate the law. PassGuard runs locally on your own machine and evaluates only the sample text you enter.
