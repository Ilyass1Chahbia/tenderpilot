import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import shlex
from settings import OLLAMA_HOST, OLLAMA_MODEL, OLLAMA_SSH_TARGET


def answer_question(question):
    question = " ".join(question.splitlines()).strip()
    if not question:
        raise ValueError("Enter a question.")

    if not OLLAMA_SSH_TARGET:
        raise RuntimeError("Set TENDERPILOT_OLLAMA_SSH_TARGET before running TenderPilot.")

    remote_command = shlex.join([
        "env", f"OLLAMA_HOST={OLLAMA_HOST}",
        "ollama", "run", OLLAMA_MODEL, "--think=false",
    ])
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
            ["ssh", "--", OLLAMA_SSH_TARGET, remote_command],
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