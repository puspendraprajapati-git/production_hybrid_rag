from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.ingestion import ingest_document


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)

UPLOAD_DIR = Path("backend/uploads")

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)

ALLOWED_EXTENSIONS = {
    ".pdf", ".docx", ".txt", ".md",
    ".py", ".java", ".js", ".jsx",
    ".ts", ".tsx", ".html", ".css",
    ".json", ".sql"
}


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format"
        )

    safe_filename = (
        f"{uuid4().hex}{extension}"
    )

    file_path = UPLOAD_DIR / safe_filename

    try:

        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty file"
            )

        if len(content) > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="File exceeds 20 MB limit"
            )

        file_path.write_bytes(content)

        result = ingest_document(
            str(file_path),
            db
        )

        result["message"] = (
            "Document uploaded and indexed successfully"
        )

        return result

    except HTTPException:
        raise

    except Exception as error:

        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )