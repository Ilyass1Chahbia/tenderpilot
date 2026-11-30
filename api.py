import subprocess

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from ask import answer_question

app = FastAPI()

class AskRequest(BaseModel):
    question: str

@app.post("/ask")
def ask(request: AskRequest):
    try:
        return {"answer": answer_question(request.question)}
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    except subprocess.TimeoutExpired as error:
        raise HTTPException(504, "The answer pipeline timed out.") from error
    except (subprocess.CalledProcessError, OSError) as error:
        raise HTTPException(502, "The answer pipeline failed.") from error