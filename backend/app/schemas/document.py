from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Literal

DocumentStatus = Literal["pending", "processing", "ready", "failed"]

class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    content_type: str
    size_bytes: int
    status: DocumentStatus
    error: str | None
    chunk_count: int
    chunk_size: int
    chunk_overlap: int
    embedding_model: str
    created_at: datetime