import json
import sys
import os
from pathlib import Path
import re

run_dir = Path(os.environ.get("TENDERPILOT_RUN_DIR", "documents"))

with open(run_dir / "source_pages.json", encoding="utf-8") as file:
    source_pages = json.load(file)

answer = sys.stdin.read().strip()
if not answer:
    raise SystemExit("No answer received.")

for quote, number in re.findall(r'"([^"]+?)\s*"?\s*\[Source (\d+)\]', answer):
    source = source_pages.get(number)
    if not isinstance(source, dict):
        continue

    filename = Path(source["source_file"]).with_suffix(".pages.json").name
    path = Path("documents") / filename
    pages = json.loads(path.read_text(encoding="utf-8"))
    page_text = next(
        (page["text"] for page in pages if page["page_number"] == source["page_number"]),
        "",
    )

    if " ".join(quote.split()) not in " ".join(page_text.split()):
        answer += f"\nCitation check: quote could not be verified on page {source['page_number']}."

for source_number, source in source_pages.items():
    label = f"[Source {source_number}]"
    if isinstance(source, dict):
        citation = (
            f"[Source {source_number}, page {source['page_number']}] "
            f"({source['source_file']})"
        )
    else:
        citation = f"[Source {source_number}, page {source}]"
    answer = answer.replace(label, citation)

print(answer)