from pydantic import BaseModel, Field
from typing import List, Optional

class DocumentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    tags: List[str] = Field(default_factory=list)

class DocumentUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=200)
    tags: Optional[List[str]] = None
    status: Optional[str] = None  # BUG: should be validated against allowed statuses

class DocumentOut(BaseModel):
    id: str
    title: str
    tags: List[str]
    status: str

