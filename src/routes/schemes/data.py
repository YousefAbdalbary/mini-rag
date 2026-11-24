from pydantic import BaseModel
from typing import Optional

class ProcessRequest(BaseModel):
    file_id: str
    chunk_size: int | None = 100
    overlap_size: int | None = 20
    reset: int | None = 0