from fastapi import FastAPI, Depends, HTTPException, status
from typing import Optional, List
from app.auth import require_api_key
from app.models import DocumentCreate, DocumentUpdate, DocumentOut
from app.storage import store, Document

app = FastAPI(title="FastAPI Hiring Task")

ALLOWED_STATUSES = {"new", "archived"}

def to_out(doc: Document) -> DocumentOut:
    return DocumentOut(id=doc.id, title=doc.title, tags=doc.tags, status=doc.status)

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/documents", response_model=DocumentOut)
def create_document(payload: DocumentCreate, _: bool = Depends(require_api_key)):
    doc = store.create(title=payload.title, tags=payload.tags)
    return to_out(doc)

@app.get("/documents/{doc_id}", response_model=DocumentOut)
def get_document(doc_id: str, _: bool = Depends(require_api_key)):
    doc = store.get(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    return to_out(doc)

@app.get("/documents", response_model=List[DocumentOut])
def list_documents(tag: Optional[str] = None, status_filter: Optional[str] = None, _: bool = Depends(require_api_key)):
    # BUG: query parameter name mismatch: tests call "status", not "status_filter"
    docs = store.list(tag=tag, status=status_filter)
    return [to_out(d) for d in docs]

@app.patch("/documents/{doc_id}", response_model=DocumentOut)
def update_document(doc_id: str, payload: DocumentUpdate, _: bool = Depends(require_api_key)):
    doc = store.get(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")

    # BUG: status validation missing. Also tags None handling is inconsistent.
    if payload.title is not None:
        doc.title = payload.title
    if payload.tags is not None:
        doc.tags = payload.tags
    if payload.status is not None:
        doc.status = payload.status

    store.upsert(doc)
    return to_out(doc)

@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str, _: bool = Depends(require_api_key)):
    ok = store.delete(doc_id)
    # BUG: should return 404 when missing
    return {"deleted": ok}

