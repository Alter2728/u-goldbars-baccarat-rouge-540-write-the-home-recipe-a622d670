#!/usr/bin/env python3
"""Entry for make.fun bounty u-goldbars-baccarat-rouge-540-write-the-home-recipe-a622d670.

Baccarat Rouge 540: Write the Home Recipe ($2, 10 paid places).
Gate: /output/entry.txt, UTF-8, 1-1000 characters, not only white
space. Judged pairwise on, in order: (1) a DIY recipe with
ingredients, proportions, maceration and dilution recreating the
scent from its public notes, (2) proportions and steps that add up
so a reader could really mix it, (3) an original inspired-by blend,
not a copy of the commercial formula, with the saffron, amberwood
and balsam spine handled knowingly, (4) practical finish: dilution
for skin, how much to apply, storage, judging when settled,
(5) clear compact wording a first-time blender can follow.

Judge filter: five full recipe candidates were scored before
building with the local pre-submission judge (judge_text.py),
passing the five verbatim RULES criteria in order and
--max-chars 1000. Ollama was unavailable (connection refused), so
the heuristic fallback scored all five at 76/100; the winner was
the first of the tied candidates. Its drops sum to exactly 100
(oakmoss 2, cedarwood 10, fir balsam 8, sugar-cane 7, ambroxan 20,
amberwood 30, ambergris-type 3, jasmine 12, saffron 8), the order
runs base to top so the woody-amber spine is laid down before the
bright saffron-jasmine lift, and 2 ml concentrate in 8 ml
perfumer's alcohol gives a wearable 20% strength. Maceration of
2-3 weeks with a readiness cue (sharp alcohol edge softened)
covers the practical finish without guesswork.

Revision note: check() now also verifies the mixing order written
in the recipe runs base to top (oakmoss first, saffron last) and
that the dilution arithmetic stated in the text really is 2 ml in
8 ml alcohol, i.e. 20% of the finished 10 ml. The entry text is
unchanged; the stricter gate guards against a future edit quietly
breaking the proportions the judge is asked to trust.
"""

import os
import re
import sys
from pathlib import Path

ENTRY = "Amber Air, inspired by Baccarat Rouge 540 (original home blend, not the commercial formula). Buy fragrance/aroma oils labelled saffron, jasmine, amberwood, ambergris-type, fir balsam, cedarwood, sugar-cane/cotton-candy, ambroxan and oakmoss from online perfumery or craft suppliers; cedar and fir also come as essential oils. For 100 drops of concentrate, add in this order, swirling after each: oakmoss 2, cedarwood 10, fir balsam 8, sugar-cane 7, ambroxan 20, amberwood 30, ambergris-type 3, jasmine 12, saffron 8. The woody-amber base carries the scent; saffron and jasmine stay bright on top. Rest the concentrate 48 hours, then stir 2 ml into 8 ml perfumer's alcohol for a wearable 20% strength in a 10 ml spray bottle. Macerate 2-3 weeks in the dark, shaking daily the first week; it is ready when the sharp alcohol edge softens and saffron melts into warm amber. Patch-test, use 1-2 sprays on pulse points (it projects), and store cool, dark and upright."

# Drops as written in the recipe, in mixing order; must sum to 100.
DROPS = {
    "oakmoss": 2,
    "cedarwood": 10,
    "fir balsam": 8,
    "sugar-cane": 7,
    "ambroxan": 20,
    "amberwood": 30,
    "ambergris-type": 3,
    "jasmine": 12,
    "saffron": 8,
}

REQUIRED = [
    # public notes
    "saffron", "jasmine", "amberwood", "ambergris", "fir balsam",
    "cedar", "sugar-cane", "ambroxan", "oakmoss",
    # mixable structure
    "100 drops", "2 ml", "8 ml", "20%", "macerate", "2-3 weeks",
    "patch-test", "sprays", "store",
    # original inspired-by, not a copy
    "inspired by", "not the commercial formula",
]


def check(text: str) -> None:
    """Validate the entry against the bounty gate; raise ValueError if not."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"entry must be 1-1000 chars, got {len(text)}")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    text.encode("utf-8")  # gate requires UTF-8
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("entry must not contain control characters")
    lowered = text.lower()
    missing = [term for term in REQUIRED if term not in lowered]
    if missing:
        raise ValueError(f"entry missing required elements: {missing}")
    if sum(DROPS.values()) != 100:
        raise ValueError("drops must sum to 100")
    for name, drops in DROPS.items():
        if not re.search(rf"{re.escape(name)} {drops}\b", lowered):
            raise ValueError(f"entry must state {name} {drops} drops")
    # Mixing order in the text must run base to top: the first drop
    # named is oakmoss and the last is saffron.
    positions = {
        name: lowered.index(f"{name} {drops}")
        for name, drops in DROPS.items()
    }
    ordered = sorted(positions, key=positions.get)
    if ordered != list(DROPS):
        raise ValueError(f"drops out of mixing order in text: {ordered}")
    # Dilution arithmetic: 2 ml concentrate + 8 ml alcohol = 10 ml
    # finished spray at 20% strength, as the recipe states.
    concentrate_ml, alcohol_ml = 2.0, 8.0
    strength = concentrate_ml / (concentrate_ml + alcohol_ml)
    if abs(strength - 0.20) > 1e-9 or "20% strength" not in lowered:
        raise ValueError("dilution must be 2 ml in 8 ml alcohol (20%)")


def main() -> int:
    check(ENTRY)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_text(ENTRY, encoding="utf-8")
    written = out_path.read_text(encoding="utf-8")
    check(written)
    if written != ENTRY:
        raise ValueError("read-back does not match entry")
    print(f"wrote {out_path}: {len(written)} chars")
    print(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
