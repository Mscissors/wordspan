"""Builds tools/src/common.txt: the everyday words WordSpan may show a
player under "Words you missed", most common first.

It takes a word-frequency list (one "word<TAB>count" per line, most
frequent first; Peter Norvig's count_1w.txt from norvig.com/ngrams is
what was used), keeps the first DEPTH entries that are real game words
(in enable1.txt or extra.txt), and drops anything rude or grim and any
name (src/names.txt), so none of those is ever put in front of a
player. Such words can still be typed and scored if they are in the
dictionary; only slurs are removed from the game outright (see
src/blocked.txt and build_words.py).

usage: python3 tools/make_common.py /path/to/count_1w.txt
Then run tools/build_words.py.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
DEPTH = 30000          # how far down the frequency list to look
MIN_LEN, MAX_LEN = 4, 16

# Never suggested. CONTAINS matches anywhere in the word, WHOLE matches
# the word itself and its plural. Same lists as the leaderboard name
# filter in index.html, plus a few that only matter for suggestions.
CONTAINS = ["fuck", "shit", "cunt", "nigg", "fagot", "faggot", "bitch", "whore",
            "slut", "skank", "asshole", "arsehole", "bastard", "dildo", "porn",
            "penis", "vagina", "pussy", "jizz", "rapist", "retard", "molest",
            "pedophil", "incest", "hitler", "wetback", "tranny", "cocksuck",
            "dumbass", "jackass", "scrotum", "orgasm", "erotic", "nude", "naked",
            "sexual", "genital", "masturbat", "ejaculat", "prostitut", "suicid",
            "murder", "heroin", "cocaine", "marijuana", "viagra", "cialis",
            "bestial", "holocaust", "harass", "hijack", "hardcore", "assault",
            "genocid", "massacre", "terroris", "kidnap", "abduct", "tortur",
            "overdos", "addict", "homicid", "slaughter", "lynch", "carcinoma",
            "melanoma", "malaria", "leukemia", "tumor", "herpes", "syphilis",
            "diarrh", "vomit", "urine", "urinar", "feces", "fecal", "abortion", "lubrica", "obscen", "pervert",
            "fondl", "grope", "strangl", "corpse", "cadaver", "autops"]
WHOLE = ["ass", "arse", "anal", "anus", "cock", "dick", "cum", "sex", "sexy", "sexes",
         "rape", "raped", "rapes", "raping", "tit", "boob", "booby", "clit", "prick",
         "piss", "pissed", "twat", "wank", "wanker", "spic", "chink", "kike", "gook",
         "coon", "negro", "dyke", "fag", "homo", "nazi", "heil", "horny", "hoe", "slag",
         "semen", "sperm", "orgy", "knob", "tosser", "boner", "breast", "nipple",
         "busty", "damn", "damned", "hell", "crap", "crappy", "butt", "fart", "poop",
         "pimp", "thong", "bondage", "fetish", "escort", "lesbian", "gays", "queer",
         "drug", "drugs", "kill", "killed", "killer", "killing", "kills", "dead",
         "death", "deaths", "died", "dies", "dying", "gun", "guns", "bomb", "bombs",
         "abuse", "abused", "abuses", "abusing", "slave", "slaves", "hate", "hated",
         "hates", "hating", "nazis", "terror", "terrorist", "terrorism", "cancer",
         "vibrator", "vibrators", "lingerie", "stripper", "strippers", "hooker",
         "hookers", "virgin", "virgins", "panties", "pantyhose", "bikini", "bikinis",
         "rectum", "rectal", "condom", "tampon", "stab", "stabbed", "stabbing"]


def words(name):
    with open(os.path.join(SRC, name), encoding="ascii") as f:
        return [w.strip() for w in f if w.strip() and not w.startswith("#")]


def rude(w):
    if any(c in w for c in CONTAINS):
        return True
    return any(w == x or w == x + "s" or w == x + "es" for x in WHOLE)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    valid = set(words("enable1.txt")) | set(words("extra.txt"))
    blocked = set(words("blocked.txt")) | set(words("names.txt"))
    out, seen = [], set()
    with open(sys.argv[1], encoding="ascii", errors="ignore") as f:
        for rank, line in enumerate(f):
            if rank >= DEPTH:
                break
            w = line.split("\t")[0].strip().lower()
            if (re.fullmatch(r"[a-z]+", w) and MIN_LEN <= len(w) <= MAX_LEN and
                    w in valid and w not in blocked and w not in seen and not rude(w)):
                seen.add(w)
                out.append(w)
    with open(os.path.join(SRC, "common.txt"), "w") as f:
        f.write("\n".join(out) + "\n")
    print(f"common.txt: {len(out)} words")


if __name__ == "__main__":
    main()
