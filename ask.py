import subprocess, sys

subprocess.run([sys.executable, "semantic_search.py"], check=True)

with open("documents/answer_prompt.txt", encoding="utf-8") as prompt:
    result = subprocess.run(
        [
            "ssh",
            "yassine@100.90.217.38",
            "OLLAMA_HOST=http://172.17.0.1:11434 "
            "ollama run qwen3.5:4b --think=false",            
        ],
        stdin=prompt,
        capture_output=True,
        text=True,
        check=True,
    )

subprocess.run(
    [sys.executable, "add_citations.py"],
    input=result.stdout,
    text=True,
    check=True,
)