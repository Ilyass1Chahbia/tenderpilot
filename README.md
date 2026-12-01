# tenderpilot

## Run TenderPilot locally

You’ll need Python 3.12, a reachable embedding server, and SSH access
to a machine running Ollama with `qwen3.5:4b`. See the
[embedding server setup](remote_embeddings/README.md).

From the repository root, create a virtual environment and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Set the connection details for your machines:

```bash
export TENDERPILOT_EMBEDDING_URL=http://EMBEDDING_HOST:8765/embed
export TENDERPILOT_OLLAMA_SSH_TARGET=user@SSH_HOST
export TENDERPILOT_OLLAMA_HOST=http://127.0.0.1:11434
```

`TENDERPILOT_OLLAMA_HOST` is the address Ollama listens on **from the SSH
machine**. Change it if Ollama listens on a different address there.

Place `2026-OJS214-00763826-en.pdf` in `documents/`. The current demo
selects this file by name. Build the index and start the API:

```bash
python process_documents.py
python chunk_documents.py
python embed_documents.py
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

In another terminal, ask a question:

```bash
curl -sS http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"How long must the submitted tender remain valid?"}'
```