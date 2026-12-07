"""Reapply the reviewed no-ID corrections against original YAML while preserving its formatting."""
from __future__ import annotations

from pathlib import Path
import ast
import hashlib
import json
import re

import yaml

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "practice/runtime-evidence"
BACKUP = EVIDENCE / "2026-12-06-professional-no-id-proposals-before"
REGISTRY = json.loads((ROOT / "practice/runtime-evidence/effective-question-proposals.json").read_text(encoding="utf-8"))


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def yaml_scalar(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def apply_row(raw: str, row: dict) -> str:
    stem = '    stem: ' + yaml_scalar(row['old']['stem'])
    if raw.count(stem) != 1:
        raise ValueError(f"Expected one exact stem for {row['old_id']}")
    stem_pos = raw.index(stem)
    start = raw.rfind('  - type:', 0, stem_pos)
    end = raw.find('\n  - type:', stem_pos)
    if end < 0:
        end = len(raw)
    block = raw[start:end]
    for field in row['changed_fields']:
        if field == 'explanation':
            old_line = '    explanation: ' + yaml_scalar(row['old']['explanation'])
            new_line = '    explanation: ' + yaml_scalar(row['proposed']['explanation'])
            if block.count(old_line) != 1:
                raise ValueError(f"Expected exact old explanation for {row['old_id']}")
            block = block.replace(old_line, new_line, 1)
        elif field == 'options':
            for old, new in zip(row['old']['options'], row['proposed']['options'], strict=True):
                if old == new:
                    continue
                old_line = '      - ' + yaml_scalar(old)
                new_line = '      - ' + yaml_scalar(new)
                if block.count(old_line) != 1:
                    raise ValueError(f"Expected exact old option for {row['old_id']}")
                block = block.replace(old_line, new_line, 1)
        else:
            raise ValueError(f"Unexpected field {field}")
    return raw[:start] + block + raw[end:]


def main() -> None:
    selected = [r for r in REGISTRY['rows'] if r.get('applied') and 'stem' not in r['changed_fields']]
    source_paths = sorted({ROOT / 'questions' / f"{r['file']}.yaml" for r in selected})
    before_hashes, after_hashes = {}, {}
    for source in source_paths:
        original = (BACKUP / source.name).read_bytes()
        before_hashes[str(source.relative_to(ROOT)).replace('\\', '/')] = sha(original)
        text = original.decode('utf-8')
        for row in selected:
            if row['file'] == source.stem:
                text = apply_row(text, row)
        original_doc = yaml.safe_load(original)
        parsed = yaml.safe_load(text)
        assert len(parsed['questions']) == len(original_doc['questions'])
        assert [q['stem'] for q in parsed['questions']] == [q['stem'] for q in original_doc['questions']]
        source.write_bytes(text.encode('utf-8'))
        after_hashes[str(source.relative_to(ROOT)).replace('\\', '/')] = sha(source.read_bytes())

    card_path = ROOT / 'decks/dbx-ingestion-pipelines.yaml'
    card_backup = EVIDENCE / '2026-12-06-metadata-example-before/dbx-ingestion-pipelines.yaml'
    original = card_backup.read_bytes()
    card_text = original.decode('utf-8')
    marker = '  - front: Thêm cột metadata file khi đọc (_metadata)\n'
    if card_text.count(marker) != 1:
        raise ValueError('Expected exactly one metadata card')
    start = card_text.index(marker)
    end = card_text.find('\n  - front:', start + len(marker))
    if end < 0:
        end = len(card_text)
    block = card_text[start:end]
    begin = block.index('    example: |\n')
    finish = block.index('    tags:', begin)
    corrected = ('    example: |\n'
                 '      (\n'
                 '          spark.readStream.format("cloudFiles").option("cloudFiles.format", "csv")\n'
                 '          .load(path)\n'
                 '          .select("*", "_metadata.file_path")\n'
                 '      )\n')
    block = block[:begin] + corrected + block[finish:]
    card_text = card_text[:start] + block + card_text[end:]
    doc = yaml.safe_load(card_text)
    example = next(c['example'] for c in doc['cards'] if c['front'] == 'Thêm cột metadata file khi đọc (_metadata)')
    ast.parse(example)
    card_path.write_bytes(card_text.encode('utf-8'))

    receipt_path = EVIDENCE / 'professional-no-id-proposal-application.json'
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    receipt['source_sha256_before'] = before_hashes
    receipt['source_sha256_after'] = after_hashes
    receipt['format_preserved_rebuild'] = True
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    card_receipt = json.loads((EVIDENCE / 'metadata-example-fix.json').read_text(encoding='utf-8'))
    card_receipt.update(source_sha256_before=sha(original), source_sha256_after=sha(card_path.read_bytes()),
                        new_example=example, format_preserved_rebuild=True)
    (EVIDENCE / 'metadata-example-fix.json').write_text(json.dumps(card_receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'passed': True, 'question_edits': len(selected), 'question_files': len(source_paths),
                      'question_id_changes': 0, 'card_id_changes': 0,
                      'question_hashes_after': after_hashes}, ensure_ascii=False))


if __name__ == '__main__':
    main()
