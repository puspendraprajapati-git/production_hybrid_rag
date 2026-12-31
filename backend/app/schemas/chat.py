from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=2,
        max_length=2000
    )


class SourceResponse(BaseModel):

    citation_number: int
    document_id: str
    chunk_id: str
    page_number: int | None
    content: str


class ChatResponse(BaseModel):

    answer: str
    sources: list[SourceResponse]