"""Utility functions"""

import numpy as np
import heapq
import re
import jellyfish
import unicodedata

# Fuzzy Matching
PUNC = ''' |,|\.|;|:|\||\(|\)|&|'|"'''

REMOVE = [
    "",
    "inc",
    "fund",
    "ltd",
    "plt",
    "corporation",
    "corp",
    "group",
    "holdings",
    "co",
    "sa",
    "cv",
    "llc",
    "de",
    "the",
    "holding",
    "na",
    "usa",
    "bv",
    "holdco",
    "lp",
    "plc",
    "etf",
    "ab",
    "and",
    "nv",
    ## Treasury Specific
    "limited",
    "ag",
    # K33 AB & K33 AB (PUBL)
    "publ",
    # linekong interactive & linekong interactive grp
    "grp",
    # intesa sanpaolo & intesa sanpaolo spa
    "spa",
    # norwegian block exchange & norwegian block exchange as
    "as",
]

REPLACE = {
    "bancorp": "bank",
    "banc": "bank",
    "biotechnologies": "biotech",
    "biotechnology": "biotech",
    "technologies": "tech",
    "technology": "tech",
    ## Treasury Specific
    "technologie": "tech",
    "international": "intl",
    "bitcoin": "btc",
    "pcl": "public company",
    # agile media netwrk -> agile media network
    "netwrk": "network",
}


def _remove_brackets(text: str) -> str:
    """Remove (...) and the content inside"""
    # London Bitcoin Company (formerly Vinanz)
    return re.sub(r"\(.*?\)", "", text).strip()


def _strip_accents(s: str) -> str:
    # NFKD splits accents; encode to ASCII to drop diacritics
    # Example: "é" -> "e"
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")


def clean_name(s):
    """Clean the company name string."""
    s = s.lower()
    s = _strip_accents(s)
    s = _remove_brackets(s)
    ws = re.split(PUNC, s)
    ws = [w for w in ws if w not in REMOVE]
    return " ".join([w if w not in REPLACE else REPLACE[w] for w in ws])


def match_top(s, candidates, n=1, method="lev"):
    """Match the top n candidates from the list."""
    heap = [(-np.inf, "") for _ in range(n)]
    heapq.heapify(heap)

    for t in candidates:
        l = len(t)
        if method == "lev":
            score = jellyfish.levenshtein_distance(s, t) / max(l, len(s)) - 1
        elif method == "dam_lev":
            score = jellyfish.damerau_levenshtein_distance(s, t) / max(l, len(s)) - 1
        elif method == "jaro":
            score = -jellyfish.jaro_distance(s, t)
        elif method == "jaro_win":
            score = -jellyfish.jaro_winkler_similarity(s, t)

        heapq.heappushpop(heap, (-score, t))

    heap.sort(reverse=True)
    return heap
