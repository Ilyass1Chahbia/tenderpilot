import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def answer_question(question):
    question = " ".join(question.splitlines()).strip()
    if not question:
        raise ValueError("Enter a question.")

    with TemporaryDirectory() as directory:
        run_dir = Path(directory)
        options = {
            "env": {**os.environ, "TENDERPILOT_RUN_DIR": directory},
            "encoding": "utf-8",
            "capture_output": True,
            "check": True,
            "timeout": 180,
        }
        subprocess.run(
            [sys.executable, "semantic_search.py"],
            input=question + "\n",
            **options,
        )
        generated = subprocess.run(
            [
                "ssh", "yassine@100.90.217.38",
                "OLLAMA_HOST=http://172.17.0.1:11434 "
                "ollama run qwen3.5:4b --think=false",
            ],
            input=(run_dir / "answer_prompt.txt").read_text(encoding="utf-8"),
            **options,
        )
        formatted = subprocess.run(
            [sys.executable, "add_citations.py"],
            input=generated.stdout,
            **options,
        )

    return formatted.stdout.strip()


if __name__ == "__main__":
    print(answer_question(input("Question: ")))