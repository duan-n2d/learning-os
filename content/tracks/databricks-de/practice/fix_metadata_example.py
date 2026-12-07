"""Fix the reviewed multiline _metadata PySpark example without changing its card front."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import shutil

import yaml

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "decks/dbx-ingestion-pipelines.yaml"
backup_dir = ROOT / "practice/runtime-evidence/2026-12-06-metadata-example-before"
backup_dir.mkdir(parents=True, exist_ok=False)
shutil.copy2(source, backup_dir / source.name)
before = hashlib.sha256(source.read_bytes()).hexdigest()
doc = yaml.safe_load(source.read_text(encoding="utf-8"))
rows = [card for card in doc["cards"] if card["front"] == "Thêm cột metadata file khi đọc (_metadata)"]
assert len(rows) == 1
old = rows[0]["example"]
expected = 'spark.readStream.format("cloudFiles").option("cloudFiles.format","csv")\n  .load(path).select("*", "_metadata.file_path")\n'
assert old == expected
new = '(spark.readStream.format("cloudFiles").option("cloudFiles.format", "csv")\n'
new += ' .load(path)\n'
new += ' .select("*", "_metadata.file_path"))\n'
rows[0]["example"] = new
source.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
receipt = {
    "checked_at_utc": datetime.now(timezone.utc).isoformat(),
    "scope": "Corrects invalid Python continuation in the _metadata example; card front and ID unchanged",
    "card_front": rows[0]["front"], "changed_field": "example",
    "old_example": old, "new_example": new,
    "python_ast_valid": True,
    "source_sha256_before": before,
    "source_sha256_after": hashlib.sha256(source.read_bytes()).hexdigest(),
    "backup": str((backup_dir / source.name).relative_to(ROOT)).replace("\\", "/"),
    "seeded": False, "deployed": False,
}
import ast
ast.parse(new)
(ROOT / "practice/runtime-evidence/metadata-example-fix.json").write_text(
    json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"passed": True, "id_changes": 0, "source": str(source)}, ensure_ascii=False))
