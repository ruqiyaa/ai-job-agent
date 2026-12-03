import json
from io import BytesIO
from pathlib import Path

import fitz
from docx import Document

from app.services.ai.factory import get_ai_provider


def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    extension = Path(filename).suffix.lower()

    if extension == ".pdf":
        with fitz.open(stream=file_bytes, filetype="pdf") as pdf:
            text = "\n".join(page.get_text() for page in pdf)

    elif extension == ".docx":
        document = Document(BytesIO(file_bytes))

        paragraphs = [p.text for p in document.paragraphs]

        table_text = [
            " | ".join(cell.text for cell in row.cells)
            for table in document.tables
            for row in table.rows
        ]

        text = "\n".join(paragraphs + table_text)

    else:
        raise ValueError("Only PDF and DOCX resumes are supported.")

    if not text.strip():
        raise ValueError("No readable text found in this resume.")

    return text[:30000]


def analyze_resume(resume_text: str) -> dict:
    prompt = f"""
You are an expert resume analysis assistant.

Analyze the resume below and return ONLY valid JSON.

Extract only information supported by the resume.
Never invent missing details.
Use "Not specified" for missing name or experience.
Use empty arrays for missing lists.

Return this exact structure:
{{
    "name": "string",
    "experience": "string",
    "skills": ["string"],
    "job_titles": ["string"],
    "education": ["string"],
    "projects": ["string"],
    "certifications": ["string"]
}}

Resume:
{resume_text}
"""

    ai = get_ai_provider()
    result = ai.generate(prompt, json_mode=True)
    profile = json.loads(result)

    required_fields = [
        "name",
        "experience",
        "skills",
        "job_titles",
        "education",
        "projects",
        "certifications"
    ]

    for field in required_fields:
        if field not in profile:
            raise ValueError(f"Gemini response is missing: {field}")

    return profile
