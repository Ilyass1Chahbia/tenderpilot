import json
import requests
import os
from pathlib import Path
from settings import EMBEDDING_URL
import re

run_dir = Path(os.environ.get("TENDERPILOT_RUN_DIR", "documents"))

def similarity(first, second):
    if len(first) != len(second):
        raise ValueError("Embeddings must have the same length.")

    score = 0

    for position in range(len(first)):
        score += first[position] * second[position]

    return score


def get_score(result):
    return result["score"]

with open("documents/semantic_index.json", "r", encoding="utf-8") as file:
    index_data = json.load(file)

question = input("Question: ").strip()

if not question:
    raise SystemExit("Please enter a question.")

search_question = re.sub(
    r"\b(?:(?:for\s+)?notice\s+)?[1-9]\d*-\d{4}\b",
    "",
    question,
    flags=re.IGNORECASE,
).strip()

response = requests.post(
    EMBEDDING_URL,
    json={"texts": ["query: " + (search_question or question)]},
    timeout=60
)
response.raise_for_status()

data = response.json()

if data["model"] != index_data["model"]:
    raise ValueError("The question and document embeddings must use the same model.")

question_embedding = data["embeddings"][0]

print("Stored chunks:", len(index_data["chunks"]))
print("Question embeddings received:", len(data["embeddings"]))
print("Numbers in question embedding:", len(question_embedding))

selected_source = os.getenv(
    "TENDERPILOT_SOURCE_FILE", "2026-OJS214-00763826-en.pdf"
)

notice_id = re.search(r"\b([1-9]\d*)-(\d{4})\b", question)

if notice_id and not selected_source:
    number, year = notice_id.groups()
    prefix = re.compile(rf"^{year}-OJS\d+-0*{number}-")

    for chunk in index_data["chunks"]:
        if prefix.match(chunk["source_file"]):
            selected_source = chunk["source_file"]
            break

    if not selected_source:
        raise SystemExit(f"Notice {notice_id.group()} is not indexed.")

results = []

for chunk in index_data["chunks"]:
    if selected_source and chunk["source_file"] != selected_source:
        continue

    result = chunk.copy()
    result["score"] = similarity(
        question_embedding,
        chunk["embedding"]
    )
    results.append(result)

print("Chunks searched:", len(results))

ranked_chunks = sorted(results, key=get_score, reverse=True)
top_results = []
seen_pages = set()

for chunk in ranked_chunks:
    page_key = (chunk["source_file"], chunk["page_number"])
    if page_key in seen_pages:
        continue

    seen_pages.add(page_key)
    top_results.append(chunk)

    if len(top_results) == 3:
        break

for result in top_results:
    print(
        result["source_file"],
        "| Page:", result["page_number"],
        "| Chunk:", result["chunk_number"]
    )
    print("Similarity:", result["score"])
    print(result["text"])
    print()

context = ""
included_pages = set()
source_pages = {}

for result in top_results:
    page_key = (result["source_file"], result["page_number"])

    if page_key in included_pages:
        continue

    pages_path = (
        Path("documents") / result["source_file"]
    ).with_suffix(".pages.json")

    with open(pages_path, "r", encoding="utf-8") as file:
        pages = json.load(file)

    full_page = pages[result["page_number"] - 1]
    included_pages.add(page_key)

    source_number = len(included_pages)
    source_pages[str(source_number)] = {
        "source_file": result["source_file"],
        "page_number": result["page_number"],
    }
    context += f"[Source {source_number}]\n"
    context += "File: " + result["source_file"] + "\n"
    context += "Page: " + str(result["page_number"]) + "\n"
    context += full_page["text"] + "\n\n"

with open("documents/retrieved_context.txt", "w", encoding="utf-8") as file:
    file.write(context)

print("Context saved:", len(included_pages), "complete pages")

with open(run_dir / "source_pages.json", "w", encoding="utf-8") as file:
    json.dump(source_pages, file, indent=2)

instructions = """Answer the question using only the supplied sources.
If a source directly states the answer, give that fact in one sentence.
After your answer, copy one short, exact quote that supports it.
Put the source label immediately after the quote, in the form [Source N].
Use the label from the passage you quoted.
For contract duration, state the initial term, renewal terms, and maximum total when the sources provide them.
If the answer is missing, say "The supplied sources do not state this."
"""

prompt = (
    instructions
    + "\nQuestion:\n" + question
    + "\n\nSources:\n" + context
)

with open(run_dir / "answer_prompt.txt", "w", encoding="utf-8") as file:
    file.write(prompt)

print("Answer prompt saved.")