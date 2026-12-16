"""Builds the game's dictionary: one small file per letter pair.

  words/<first><last>.txt      e.g. words/ct.txt for C ... T

Line 1 holds the everyday words for that pair, most common first (the
only words ever shown under "Words you missed"). Line 2 holds every
other valid word, alphabetical. Both lines count as valid when typed.
The page downloads just the four files for the day's four pairs, a few
kilobytes each, instead of the whole 1.7 MB dictionary.

Sources, all in tools/src (one lowercase word per line, # for comments):
  enable1.txt   the ENABLE word list (public domain)
  extra.txt     common modern words ENABLE lacks (email, selfie, ...)
  blocked.txt   slurs: removed from the game entirely
  common.txt    everyday words, most common first (see make_common.py)

usage: python3 tools/build_words.py            build words/
       python3 tools/build_words.py --check    also check every pair in
                                               index.html's PUZZLES is playable
"""
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "words")
MIN_LEN, MAX_LEN = 3, 16      # must match MIN_LEN / MAX_LEN in index.html

# A pair is playable if it has at least this many everyday words, and
# at least one of 6+ letters to show as a missed word.
MIN_COMMON = 12


def words(name):
    with open(os.path.join(SRC, name), encoding="ascii") as f:
        return [w.strip() for w in f if w.strip() and not w.startswith("#")]


def main():
    blocked = set(words("blocked.txt"))
    valid = {w for w in set(words("enable1.txt")) | set(words("extra.txt"))
             if re.fullmatch(r"[a-z]+", w) and MIN_LEN <= len(w) <= MAX_LEN and w not in blocked}
    common = [w for w in words("common.txt") if w in valid]
    common_set = set(common)

    pairs = collections.defaultdict(lambda: ([], []))
    for w in common:
        pairs[w[0] + w[-1]][0].append(w)
    for w in sorted(valid - common_set):
        pairs[w[0] + w[-1]][1].append(w)

    os.makedirs(OUT, exist_ok=True)
    for name in os.listdir(OUT):
        if re.fullmatch(r"[a-z]{2}\.txt", name):
            os.remove(os.path.join(OUT, name))
    for pair, (com, rest) in sorted(pairs.items()):
        with open(os.path.join(OUT, pair + ".txt"), "w") as f:
            f.write(" ".join(com) + "\n" + " ".join(rest) + "\n")
    print(f"{len(valid)} valid words, {len(common)} everyday words, {len(pairs)} pair files")

    if "--check" in sys.argv:
        html = open(os.path.join(ROOT, "index.html"), encoding="utf8").read()
        block = re.search(r"const PUZZLES = \[(.*?)\n\];", html, re.S).group(1)
        days = re.findall(r"\[((?:\s*\"[A-Z]{2}\",?){4})\s*\]", block)
        problems = 0
        for n, day in enumerate(days, 1):
            day_pairs = re.findall(r"[A-Z]{2}", day)
            if len(set(day_pairs)) != 4:
                print(f"  day {n}: repeats a pair: {day_pairs}")
                problems += 1
            for p in day_pairs:
                com = pairs.get(p.lower(), ([], []))[0]
                if len(com) < MIN_COMMON or not any(len(w) >= 6 for w in com):
                    print(f"  day {n}: {p[0]}...{p[1]} has only {len(com)} everyday words")
                    problems += 1
        print(f"checked {len(days)} days: {problems} problem(s)")
        if problems:
            sys.exit(1)


if __name__ == "__main__":
    main()
