

from fastapi import UploadFile, File
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from app.services.resume import extract_resume_text, analyze_resume

from dotenv import load_dotenv
from app.services.ai.factory import get_ai_provider

from pathlib import Path

import importlib.util

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "db.py"

spec = importlib.util.spec_from_file_location("job_agent_db", DB_PATH)
db_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(db_module)

init_db = db_module.init_db
save_candidate = db_module.save_candidate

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


@app.post("/resume/upload")
async def upload_resume(file: UploadFile = File(...)):
    try:
        filename = file.filename or ""

        if not filename.lower().endswith((".pdf", ".docx")):
            raise HTTPException(
                status_code=400,
                detail="Upload a PDF or DOCX resume."
            )

        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty."
            )

        if len(file_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="Resume must be smaller than 10 MB."
            )

        resume_text = extract_resume_text(filename, file_bytes)
        profile = analyze_resume(resume_text)

        init_db()
        candidate_id = save_candidate(profile, filename)

        return {
            "success": True,
            "candidate_id": candidate_id,
            "filename": filename,
            "profile": profile
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
