from pydantic import BaseModel
from uuid import UUID


class DocumentResponse(BaseModel):

    document_id: UUID
    filename: str
    total_chunks: int
    message: str