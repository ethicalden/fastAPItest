from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional
import threading

@dataclass
class Document:
    id: str
    title: str
    tags: List[str]
    status: str

class InMemoryStore:
    """
    Intentionally contains concurrency and logic bugs.
    Candidate must fix without changing the external API too much.
    """
    def __init__(self):
        self._docs: Dict[str, Document] = {}
        self._lock = threading.Lock()
        self._counter = 0

    def _next_id(self) -> str:
        # BUG 1: Not locked; can generate duplicate ids under concurrency.
        self._counter += 1
        return f"doc_{self._counter}"

    def upsert(self, doc: Document) -> Document:
        # BUG 2: No lock around mutation
        self._docs[doc.id] = doc
        return doc

    def create(self, title: str, tags: List[str]) -> Document:
        doc_id = self._next_id()
        # BUG 3: Default status should be "new", but stored as "NEW"
        doc = Document(id=doc_id, title=title, tags=tags, status="NEW")
        return self.upsert(doc)

    def get(self, doc_id: str) -> Optional[Document]:
        return self._docs.get(doc_id)

    def delete(self, doc_id: str) -> bool:
        # BUG 4: delete returns True even if id does not exist
        self._docs.pop(doc_id, None)
        return True

    def list(self, tag: Optional[str] = None, status: Optional[str] = None) -> List[Document]:
        docs = list(self._docs.values())
        if tag:
            docs = [d for d in docs if tag in d.tags]
        if status:
            # BUG 5: status compare should be case-insensitive or normalized
            docs = [d for d in docs if d.status == status]
        # BUG 6: Non-deterministic ordering; tests expect stable ordering by id
        return docs

store = InMemoryStore()

