"""Rank EN question pairs by task text, options, keyed answer, and explanation.

This is a manual-review aid. For Reading, shared passage text is removed before
vectorization so repeated passages do not dominate the ranking. A score is not
a semantic duplicate verdict.
"""
from collections import Counter
from itertools import combinations
from math import log, sqrt
from pathlib import Path
import argparse
import json
import re
import sys

import yaml


STOP = set("""the a an and or but if then when while where what which who whom whose
why how is are was were be been being do does did have has had can could may
might must shall should will would this that these those it its they their them
he she his her we our you your i me my at in on by for from to with without
about of as than not no so very more most less same another any all each both
one two first second after before during because into onto over under between
across according following passage text read reading question answer choose
select complete best correct incorrect statement true false main idea author
says infer implies except bậc chọn câu đúng sai nào vì sao theo đoạn gốc đọc
thông báo phát biểu nhận định nghĩa là có thể không được không một những các và
hoặc của cho trong từ với sau trước này đó thành viên người đoạn văn mục tiêu
đúng nhất phần""".split())


def features(question: dict, domain: str) -> Counter:
    stem = question["stem"]
    task = stem
    if domain == "reading":
        if "\n\n" in stem:
            task = stem.rsplit("\n\n", 1)[-1]
        elif "”" in stem:
            # Many short source notices share one line with the task. Only strip
            # a quoted passage when the stem explicitly labels a reading source;
            # other questions may quote a word or rubric within the task.
            if "Đọc " not in stem and "Đọc đoạn" not in stem:
                task = stem
            else:
                task = stem.split("”", 1)[-1]
    options = question.get("options", [])
    answer = question.get("answer")
    if isinstance(answer, int) and isinstance(options, list) and answer < len(options):
        key = str(options[answer])
    elif isinstance(answer, list) and isinstance(options, list):
        key = " ".join(str(options[i]) for i in answer if isinstance(i, int) and i < len(options))
    elif answer is not None:
        key = " ".join(map(str, answer)) if isinstance(answer, list) else str(answer)
    else:
        key = ""
    text = " ".join((task, " ".join(map(str, options)), key, str(question.get("explanation", ""))))
    words = [
        word.casefold()
        for word in re.findall(r"[^\W\d_]+", text, flags=re.UNICODE)
        if word.casefold() not in STOP and len(word) > 2
    ]
    return Counter(words)


def scan(path: Path, threshold: float, limit: int) -> dict:
    document = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
    questions = document["questions"]
    rows = [features(question, document["domain"]) for question in questions]
    df = Counter(term for row in rows for term in row)
    vectors = []
    for row in rows:
        weighted = {
            term: count * log((1 + len(questions)) / (1 + df[term]))
            for term, count in row.items()
        }
        norm = sqrt(sum(value * value for value in weighted.values())) or 1
        vectors.append({term: value / norm for term, value in weighted.items()})

    pairs = []
    for left, right in combinations(range(len(questions)), 2):
        score = sum(value * vectors[right].get(term, 0) for term, value in vectors[left].items())
        if score >= threshold:
            pairs.append({"score": round(score, 6), "left_position": left + 1, "right_position": right + 1})
    pairs.sort(key=lambda row: (-row["score"], row["left_position"], row["right_position"]))
    return {
        "candidate_count": len(pairs),
        "top_candidates": [
            {
                **pair,
                "left_stem": questions[pair["left_position"] - 1]["stem"],
                "right_stem": questions[pair["right_position"] - 1]["stem"],
            }
            for pair in pairs[:limit]
        ],
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--track", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--threshold", type=float, default=0.2)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = {
        "method": "within-domain TF-IDF/cosine over task prompt, options, keyed answer, and explanation; reading passage removed",
        "threshold": args.threshold,
        "domains": {},
    }
    for path in sorted((args.track / "questions").glob("*.yaml")):
        document = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
        result["domains"][document["domain"]] = scan(path, args.threshold, args.limit)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
