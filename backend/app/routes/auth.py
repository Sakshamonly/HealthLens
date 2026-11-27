from fastapi import APIRouter, HTTPException, Request, Response, status

from app.schemas import (
    LocalAccountResponse,
    LocalAuthResponse,
    LocalLoginRequest,
    LocalSignupRequest,
)
from app.services.local_auth import (
    AccountAlreadyExistsError,
    InvalidCredentialsError,
    LocalAccount,
    LocalAuthStore,
    SESSION_TTL_SECONDS,
)

router = APIRouter(prefix="/api/auth", tags=["local authentication"])
SESSION_COOKIE = "healthlens_session"


def _store(request: Request) -> LocalAuthStore:
    store = getattr(request.app.state, "auth_store", None)
    if store is None:
        raise HTTPException(status_code=404, detail="Local authentication is disabled.")
    return store


def _response(account: LocalAccount) -> LocalAuthResponse:
    return LocalAuthResponse(
        user=LocalAccountResponse(
            id=account.id,
            email=account.email,
            full_name=account.full_name,
        )
    )


def _set_session(response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
    )


@router.post("/signup", response_model=LocalAuthResponse, status_code=status.HTTP_201_CREATED)
def signup(
    payload: LocalSignupRequest,
    request: Request,
    response: Response,
):
    try:
        account, token = _store(request).create_account(
            payload.full_name,
            payload.email,
            payload.password,
        )
    except AccountAlreadyExistsError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    _set_session(response, token)
    return _response(account)


@router.post("/login", response_model=LocalAuthResponse)
def login(
    payload: LocalLoginRequest,
    request: Request,
    response: Response,
):
    try:
        account, token = _store(request).sign_in(payload.email, payload.password)
    except InvalidCredentialsError as error:
        raise HTTPException(status_code=401, detail=str(error)) from error
    _set_session(response, token)
    return _response(account)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response):
    _store(request).end_session(request.cookies.get(SESSION_COOKIE))
    response.delete_cookie(
        key=SESSION_COOKIE,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
    )
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.get("/me", response_model=LocalAuthResponse)
def current_account(request: Request):
    account = _store(request).get_account(request.cookies.get(SESSION_COOKIE))
    if account is None:
        raise HTTPException(status_code=401, detail="Sign in to continue.")
    return _response(account)
