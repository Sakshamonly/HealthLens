import os
from uuid import UUID

from fastapi import Header, HTTPException, Request
import httpx


async def require_user(
    request: Request,
    authorization: str | None = Header(default=None),
) -> str:
    if getattr(request.app.state, "auth_mode", "local") == "local":
        auth_store = getattr(request.app.state, "auth_store", None)
        account = (
            auth_store.get_account(request.cookies.get("healthlens_session"))
            if auth_store is not None
            else None
        )
        if account is None:
            raise HTTPException(status_code=401, detail="Sign in to access reports.")
        return account.id

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Sign in to access reports.")

    supabase_url = os.environ.get("SUPABASE_URL")
    publishable_key = os.environ.get("SUPABASE_PUBLISHABLE_KEY")
    client = getattr(request.app.state, "auth_http_client", None)
    if not supabase_url or not publishable_key or client is None:
        raise HTTPException(
            status_code=503,
            detail="Authentication is not configured on this server.",
        )

    try:
        response = await client.get(
            f"{supabase_url.rstrip('/')}/auth/v1/user",
            headers={
                "apikey": publishable_key,
                "Authorization": authorization,
            },
        )
    except httpx.RequestError as error:
        raise HTTPException(
            status_code=503,
            detail="Authentication service is temporarily unavailable.",
        ) from error

    if response.status_code in (401, 403):
        raise HTTPException(status_code=401, detail="Your session is invalid or expired.")
    if response.status_code != 200:
        raise HTTPException(
            status_code=503,
            detail="Authentication service is temporarily unavailable.",
        )

    try:
        user_id = UUID(response.json()["id"])
    except (KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=401,
            detail="Authentication service returned an invalid user.",
        ) from error
    return str(user_id)
