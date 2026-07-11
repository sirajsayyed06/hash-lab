#!/usr/bin/env python3
"""
hash_tool.py — Hash Lab command-line companion.

Two subcommands:
  generate   Compute one or more digests of text or a file.
  crack      Try to recover the input behind a hash, via a wordlist
             and/or brute force.

Educational tool: only use `crack` on hashes you own or are authorized
to test (e.g. your own password hash, a CTF challenge, a security course).

Examples
--------
  python hash_tool.py generate --text "hello world"
  python hash_tool.py generate --text "hello world" --algo sha256
  python hash_tool.py generate --file report.pdf --algo all

  python hash_tool.py crack --hash 5f4dcc3b5aa765d61d8327deb882cf99 --algo md5 \
      --wordlist common_passwords.txt

  python hash_tool.py crack --hash <sha256-of-4-digit-pin> --algo sha256 \
      --bruteforce --charset digits --min-len 4 --max-len 4
"""

import argparse
import hashlib
import itertools
import string
import sys
import time
from pathlib import Path

ALGOS = ["md5", "sha1", "sha256", "sha512", "sha3_256", "blake2b", "blake2s"]

CHARSET_MAP = {
    "lower": string.ascii_lowercase,
    "upper": string.ascii_uppercase,
    "digits": string.digits,
    "symbols": "!@#$%^&*_-+=",
}


def digest(algo: str, data: bytes) -> str:
    h = hashlib.new(algo, data)
    return h.hexdigest()


def cmd_generate(args):
    if args.text is not None:
        data = args.text.encode("utf-8")
        source_desc = f'text "{args.text}"'
    elif args.file is not None:
        path = Path(args.file)
        if not path.exists():
            sys.exit(f"error: file not found: {args.file}")
        data = path.read_bytes()
        source_desc = f"file {args.file} ({len(data):,} bytes)"
    else:
        sys.exit("error: provide --text or --file")

    algos = ALGOS if args.algo == "all" else [args.algo]
    print(f"Source: {source_desc}\n")
    width = max(len(a) for a in algos)
    for algo in algos:
        try:
            print(f"{algo.upper():<{width}} : {digest(algo, data)}")
        except ValueError as e:
            print(f"{algo.upper():<{width}} : (unsupported: {e})")


def estimate_combinations(charset_len: int, min_len: int, max_len: int) -> int:
    return sum(charset_len ** l for l in range(min_len, max_len + 1))


def cmd_crack(args):
    target = args.hash.strip().lower()
    algo = args.algo

    attempts = 0
    start = time.time()
    found = None

    def report(force=False):
        elapsed = time.time() - start
        if force or attempts % 50000 == 0:
            rate = attempts / elapsed if elapsed > 0 else 0
            print(f"\r  {attempts:,} attempts | {rate:,.0f}/s | {elapsed:.1f}s", end="", flush=True)

    # ---- Dictionary phase ----
    if args.wordlist:
        wl_path = Path(args.wordlist)
        if not wl_path.exists():
            sys.exit(f"error: wordlist not found: {args.wordlist}")
        print(f"[dictionary] trying words from {args.wordlist} ...")
        with wl_path.open("r", errors="ignore") as f:
            for line in f:
                word = line.rstrip("\n\r")
                if not word:
                    continue
                attempts += 1
                report()
                if digest(algo, word.encode("utf-8")) == target:
                    found = word
                    break
        report(force=True)
        print()
        if found is not None:
            print(f"\nMATCH: {found!r}")
            print(f"({attempts:,} attempts, {time.time()-start:.2f}s)")
            return

    # ---- Brute-force phase ----
    if args.bruteforce:
        charset = "".join(CHARSET_MAP[c] for c in args.charset)
        if not charset:
            sys.exit("error: brute force needs at least one --charset group")

        total = estimate_combinations(len(charset), args.min_len, args.max_len)
        print(f"[bruteforce] charset size {len(charset)}, "
              f"lengths {args.min_len}-{args.max_len} "
              f"(~{total:,} combinations)")

        if total > 200_000_000 and not args.force:
            sys.exit(
                f"error: search space is huge (~{total:,}); this could take a very "
                f"long time. Narrow --min-len/--max-len/--charset, or pass --force "
                f"to run anyway."
            )

        for length in range(args.min_len, args.max_len + 1):
            for combo in itertools.product(charset, repeat=length):
                candidate = "".join(combo)
                attempts += 1
                report()
                if digest(algo, candidate.encode("utf-8")) == target:
                    found = candidate
                    break
            if found is not None:
                break
        report(force=True)
        print()

    if found is not None:
        print(f"\nMATCH: {found!r}")
    else:
        print("\nNo match found in the space searched.")
    print(f"({attempts:,} attempts, {time.time()-start:.2f}s)")


def build_parser():
    p = argparse.ArgumentParser(
        description="Generate hash digests, or attempt to crack a hash via wordlist/brute force.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = p.add_subparsers(dest="command", required=True)

    g = sub.add_parser("generate", help="Compute digest(s) of text or a file.")
    src = g.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="Text to hash.")
    src.add_argument("--file", help="Path to a file to hash.")
    g.add_argument("--algo", choices=ALGOS + ["all"], default="all",
                   help="Algorithm to use (default: all).")
    g.set_defaults(func=cmd_generate)

    c = sub.add_parser("crack", help="Attempt to recover the input behind a hash.")
    c.add_argument("--hash", required=True, help="Target hex digest.")
    c.add_argument("--algo", choices=ALGOS, default="sha256", help="Hash algorithm (default: sha256).")
    c.add_argument("--wordlist", help="Path to a newline-separated wordlist file.")
    c.add_argument("--bruteforce", action="store_true", help="Also (or only) brute-force search.")
    c.add_argument("--charset", nargs="+", choices=CHARSET_MAP.keys(),
                   default=["lower", "digits"],
                   help="Character groups for brute force (default: lower digits).")
    c.add_argument("--min-len", type=int, default=1, help="Minimum brute-force length (default: 1).")
    c.add_argument("--max-len", type=int, default=4, help="Maximum brute-force length (default: 4).")
    c.add_argument("--force", action="store_true",
                   help="Run brute force even if the search space is very large.")
    c.set_defaults(func=cmd_crack)

    return p


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
