"""Rank likely within-domain question overlap using stem-only TF-IDF.

This is a review aid, not a duplicate detector. Passage reuse and shared test
formats create false positives; each candidate still needs human review.
"""
from collections import Counter
from itertools import combinations
from math import log, sqrt
from pathlib import Path
import argparse
import json
import re

import yaml


STOP = set("""the a an and or but if then when while where what which who whom whose
why how is are was were be been being do does did have has had can could may
might must shall should will would this that these those it its they their them
he she his her we our you your i me my at in on by for from to with without
about of as than not no so very more most less same another any all each both
one two first second after before during because into onto over under between
across according following passage text read reading question answer choose
select complete best correct incorrect statement true false main idea author
says infer implies except""".split())


def candidates(path: Path, threshold: float = 0.12):
    doc = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
    questions = doc["questions"]
    tokens = [
        Counter(
            word.casefold()
            for word in re.findall(r"[a-z]+", question["stem"])
            if word.casefold() not in STOP and len(word) > 2
        )
        for question in questions
    ]
    df = Counter(word for row in tokens for word in row)
    vectors = []
    for row in tokens:
        weighted = {
            word: count * log((1 + len(questions)) / (1 + df[word]))
            for word, count in row.items()
        }
        norm = sqrt(sum(value * value for value in weighted.values())) or 1
        vectors.append({word: value / norm for word, value in weighted.items()})

    ranked = []
    for left, right in combinations(range(len(questions)), 2):
        score = sum(
            value * vectors[right].get(word, 0)
            for word, value in vectors[left].items()
        )
        if score >= threshold:
            ranked.append(
                {
                    "score": round(score, 6),
                    "left_position": left + 1,
                    "right_position": right + 1,
                    "left_stem": questions[left]["stem"],
                    "right_stem": questions[right]["stem"],
                }
            )
    ranked.sort(key=lambda row: (-row["score"], row["left_position"], row["right_position"]))
    return doc["domain"], ranked


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--track", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--threshold", type=float, default=0.12)
    parser.add_argument("--limit", type=int, default=80, help="ranked candidates retained per domain")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = {}
    for path in sorted((args.track / "questions").glob("*.yaml")):
        domain, rows = candidates(path, args.threshold)
        result[domain] = {"candidate_count": len(rows), "top_candidates": rows[: args.limit]}
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
