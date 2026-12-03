from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from dotenv import load_dotenv

from app.services.ai.factory import get_ai_provider

load_dotenv()

app = FastAPI(
    title="Job Agent API",
    description="AI-powered job hunting assistant",
    version="1.0.0"
)


class AIRequest(BaseModel):
    prompt: str
    json_mode: bool = False


@app.get("/")
def home():
    return {
        "message": "Job Agent API is running"
    }


@app.post("/ai/generate")
def generate_ai_response(request: AIRequest):
    try:
        ai = get_ai_provider()

        result = ai.generate(
            request.prompt,
            request.json_mode
        )

        return {
            "success": True,
            "result": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
