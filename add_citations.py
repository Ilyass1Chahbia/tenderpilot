import json
import sys
import os
from pathlib import Path

run_dir = Path(os.environ.get("TENDERPILOT_RUN_DIR", "documents"))

with open(run_dir / "source_pages.json", encoding="utf-8") as file:
    source_pages = json.load(file)

answer = sys.stdin.read().strip()
if not answer:
    raise SystemExit("No answer received.")

for source_number, page_number in source_pages.items():
    label = f"[Source {source_number}]"
    citation = f"[Source {source_number}, page {page_number}]"
    answer = answer.replace(label, citation)

print(answer)