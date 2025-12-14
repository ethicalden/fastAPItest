import pytest
from httpx import AsyncClient
from app.main import app
from app.auth import EXPECTED_KEY

pytestmark = pytest.mark.asyncio

def headers():
    return {"X-API-Key": EXPECTED_KEY}

async def test_health():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r = await ac.get("/health")
        assert r.status_code == 200
        assert r.json()["ok"] is True

async def test_auth_required():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r = await ac.get("/documents/doc_1")
        assert r.status_code == 401

async def test_create_document_default_status_lowercase_new():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r = await ac.post("/documents", headers=headers(), json={"title": "My Document", "tags": ["alpha"]})
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "new"

async def test_list_documents_stable_ordering():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        await ac.post("/documents", headers=headers(), json={"title": "Doc A", "tags": ["alpha"]})
        await ac.post("/documents", headers=headers(), json={"title": "Doc B", "tags": ["beta"]})
        r = await ac.get("/documents", headers=headers())
        assert r.status_code == 200
        ids = [d["id"] for d in r.json()]
        assert ids == sorted(ids)

async def test_list_filter_by_status_query_param_name_is_status():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r1 = await ac.post("/documents", headers=headers(), json={"title": "Doc C", "tags": ["x"]})
        doc_id = r1.json()["id"]
        await ac.patch(f"/documents/{doc_id}", headers=headers(), json={"status": "archived"})
        r = await ac.get("/documents?status=archived", headers=headers())
        assert r.status_code == 200
        assert all(d["status"] == "archived" for d in r.json())

async def test_update_rejects_invalid_status():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r1 = await ac.post("/documents", headers=headers(), json={"title": "Doc D", "tags": []})
        doc_id = r1.json()["id"]
        r = await ac.patch(f"/documents/{doc_id}", headers=headers(), json={"status": "INVALID"})
        assert r.status_code == 422

async def test_delete_missing_returns_404():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r = await ac.delete("/documents/does_not_exist", headers=headers())
        assert r.status_code == 404

async def test_delete_existing_then_get_returns_404():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r1 = await ac.post("/documents", headers=headers(), json={"title": "Doc E", "tags": []})
        doc_id = r1.json()["id"]
        r2 = await ac.delete(f"/documents/{doc_id}", headers=headers())
        assert r2.status_code == 200
        r3 = await ac.get(f"/documents/{doc_id}", headers=headers())
        assert r3.status_code == 404

