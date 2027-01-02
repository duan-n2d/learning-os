"""Export all learning-os data and upload it to a private Hugging Face dataset.

Env: APP_URL, APP_TOKEN, HF_TOKEN, HF_DATASET (owner/name).
Each run writes backups/YYYY-MM-DD.json and refreshes latest.json.
Restore: POST the file's JSON to /api/import on an app with an empty, migrated database.
"""

import datetime as dt
import json
import os
import sys
import urllib.request

from huggingface_hub import HfApi


def main() -> int:
    url = os.environ["APP_URL"].rstrip("/") + "/api/export"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {os.environ['APP_TOKEN']}",
        "User-Agent": "learning-os-backup",  # Cloudflare rejects the default Python-urllib agent (error 1010).
    })
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.load(r)

    counts = {k: len(v) for k, v in data["tables"].items()}
    print("exported", counts)
    payload = json.dumps(data, ensure_ascii=False).encode("utf-8")

    api = HfApi(token=os.environ["HF_TOKEN"])
    repo = os.environ["HF_DATASET"]
    api.create_repo(repo, repo_type="dataset", private=True, exist_ok=True)
    if not api.repo_info(repo, repo_type="dataset").private:
        print(f"Refusing to upload: dataset {repo} is public.", file=sys.stderr)
        return 1

    day = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    for path in (f"backups/{day}.json", "latest.json"):
        api.upload_file(
            path_or_fileobj=payload,
            path_in_repo=path,
            repo_id=repo,
            repo_type="dataset",
            commit_message=f"backup {day}",
        )
    print(f"uploaded to {repo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
