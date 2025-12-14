# FastAPI Developer Task

## Goal
You have been given a small FastAPI service that manages "documents". The service is intentionally buggy.

Your task:
1. Make all tests pass.
2. Fix root causes, not just symptoms.
3. Improve reliability and correctness.

## Rules
- Do not remove tests. You may add tests if needed.
- Keep endpoints the same unless a test indicates otherwise.
- Provide a brief writeup of what was broken and how you fixed it.

## What to deliver
- A PR or zip of the updated repo
- `FIXES.md` explaining:
  - root causes
  - fixes
  - tradeoffs
- `RUN.md` explaining how to run tests and the app

## Setup
Create a venv and install requirements:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt

