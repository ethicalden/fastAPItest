from fastapi import Header, HTTPException, status

# For the task: a single API key is enough.
# Candidates must fix auth behavior to match tests.

EXPECTED_KEY = "test-key-123"

def require_api_key(x_api_key: str | None = Header(default=None)):
    # BUG 1: Wrong header name used in tests is "X-API-Key" which maps to x_api_key, ok
    # BUG 2: This logic is intentionally broken. It accepts missing keys.
    if x_api_key is None:
        return True  # incorrect
    if x_api_key != EXPECTED_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    return True

