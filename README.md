# Hash Lab

**Generate cryptographic hashes and learn how they break — a browser app and a CLI, both in one repo.**

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)

> Replace `<your-username>` below with your GitHub username once this repo is pushed.

**Live demo:** `https://<your-username>.github.io/hash-lab/web/` *(enable GitHub Pages — see [Deploying the demo](#deploying-the-demo))*

---

## What it does

Hash Lab has two parts that share one idea: hashing is a one-way street, and password cracking is just guessing the input fast enough.

| | |
|---|---|
| 🧪 **`web/`** | A single-file, client-side app: type text and see MD5 / SHA-1 / SHA-256 / SHA-512 / SHA3-256 / RIPEMD160 digests update live, watch the **avalanche effect** (how much a hash changes when you flip one character), and try cracking a hash with a dictionary or brute-force search — right in the browser. Nothing is sent to a server. |
| ⌨️ **`cli/`** | A Python command-line tool for the same two jobs — `generate` and `crack` — for scripting, automation, or terminal use. Standard library only, no dependencies. |

### Why it's interesting

- **Avalanche visualizer** — a bit-grid diff showing that changing one character in the input flips roughly half the bits in a SHA-256 digest. This is the property that makes hashes useful for integrity checks and hard to reverse.
- **Two cracking strategies** — dictionary attack against a built-in list of common weak passwords (or your own wordlist), and a brute-force search over a configurable charset and length range, with a live estimate of how many combinations that means.
- **No black box** — every digest and every guess is computed in plain view (browser devtools or the terminal), which makes it a good teaching tool for how hashing and password strength actually work.

---

## Quick start

### Web app
No build step, no server. Just open the file:
```bash
open web/index.html        # macOS
xdg-open web/index.html    # Linux
start web/index.html       # Windows
```
Or double-click it in a file browser.

### CLI
Requires Python 3.8+. No dependencies to install.
```bash
# Generate every digest of a string
python cli/hash_tool.py generate --text "hello world"

# Generate a single algorithm for a file
python cli/hash_tool.py generate --file report.pdf --algo sha256

# Crack a hash using a wordlist
python cli/hash_tool.py crack --hash 5f4dcc3b5aa765d61d8327deb882cf99 \
    --algo md5 --wordlist common_passwords.txt

# Crack a short PIN by brute force
python cli/hash_tool.py crack --hash <sha256-of-a-4-digit-pin> \
    --algo sha256 --bruteforce --charset digits --min-len 4 --max-len 4
```

Run `python cli/hash_tool.py crack --help` for the full list of options (charset groups, length range, `--force` for large search spaces, etc.).

---

## Deploying the demo

GitHub Pages can serve `web/index.html` directly, no build step required:

1. Push this repo to GitHub.
2. Go to **Settings → Pages**.
3. Under **Build and deployment**, set **Source** to `Deploy from a branch`, branch `main`, folder `/web`.
4. Save — your demo will be live at `https://<your-username>.github.io/<repo-name>/` within a minute or two.

---

## Project structure

```
hash-lab/
├── web/
│   └── index.html      # Self-contained web app (HTML + CSS + JS, uses crypto-js via CDN)
├── cli/
│   └── hash_tool.py     # Command-line generate/crack tool (stdlib only)
├── LICENSE
└── README.md
```

---

## Scope & responsible use

This project is for learning how hash functions and password cracking work — not for accessing accounts or systems you don't own or have explicit permission to test. Only run the `crack` features against your own hashes, sample data, or authorized security exercises (e.g. a CTF or a course).

## License

MIT — see [LICENSE](LICENSE).
