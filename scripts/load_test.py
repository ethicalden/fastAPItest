import asyncio
import random
from httpx import AsyncClient
from app.main import app
from app.auth import EXPECTED_KEY

async def worker(ac: AsyncClient, n: int):
    for _ in range(n):
        title = f"LoadDoc-{random.randint(1, 999999)}"
        await ac.post("/documents", headers={"X-API-Key": EXPECTED_KEY}, json={"title": title, "tags": ["load"]})

async def main():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        tasks = [worker(ac, 50) for _ in range(10)]
        await asyncio.gather(*tasks)
        r = await ac.get("/documents?tag=load", headers={"X-API-Key": EXPECTED_KEY})
        print("Created:", len(r.json()))

if __name__ == "__main__":
    asyncio.run(main())

