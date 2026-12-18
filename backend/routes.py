from io import BytesIO
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from pypdf import PdfReader
from docx import Document

from extraction_agent import ExtractionAgent


router = APIRouter(
    prefix="/extract",
    tags=["Meeting Extraction"],
)


class TranscriptInput(BaseModel):
    transcript: str = Field(min_length=1, max_length=100000)


@router.post("/tasks")
def extract_tasks(body: TranscriptInput):
    transcript = body.transcript.strip()

    if not transcript:
        raise HTTPException(
            status_code=400,
            detail="Please provide a meeting transcript.",
        )

    try:
        result = ExtractionAgent().extract(transcript)

        return {
            "status": "success",
            "summary": result["summary"],
            "tasks": result["tasks"],
        }

    except ValueError as exc:
        message = str(exc)
        status_code = 503 if "GEMINI_API_KEY" in message else 502

        raise HTTPException(
            status_code=status_code,
            detail=message,
        ) from exc

    except Exception as exc:
        print(f"Extraction failure: {type(exc).__name__}: {exc}")

        raise HTTPException(
            status_code=502,
            detail=(
                "Gemini could not process this transcript. "
                "Check the backend terminal for the underlying error."
            ),
        ) from exc


@router.post("/read-file")
async def read_file(file: UploadFile = File(...)):
    filename = file.filename or ""
    extension = Path(filename).suffix.lower()

    supported_extensions = {".txt", ".md", ".pdf", ".docx"}

    if extension not in supported_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload TXT, MD, PDF, or DOCX.",
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    if len(content) > 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File too large. Maximum size is 1 MB.",
        )

    try:
        if extension in {".txt", ".md"}:
            text = content.decode("utf-8-sig")

        elif extension == ".pdf":
            reader = PdfReader(BytesIO(content))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)

        else:
            document = Document(BytesIO(content))
            text = "\n".join(paragraph.text for paragraph in document.paragraphs)

            for table in document.tables:
                for row in table.rows:
                    text += "\n" + " | ".join(cell.text for cell in row.cells)

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not read this document. Check that it is a valid, "
                "text-readable file."
            ),
        ) from exc

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text was found. Scanned PDFs may require OCR.",
        )

    return {"filename": filename, "text": text}
