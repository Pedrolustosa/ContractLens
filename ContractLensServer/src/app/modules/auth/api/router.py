from fastapi import APIRouter, Depends, status

from app.modules.auth.api.dependencies import (
    authenticate_user_use_case,
    get_current_user_use_case,
    register_user_use_case,
)
from app.modules.auth.api.schemas import LoginIn, LoginOut, RegisterIn, UserOut
from app.modules.auth.application.use_cases import AuthenticateUser, GetCurrentUser, RegisterUser
from app.shared.auth import CurrentUser, get_current_user

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterIn,
    use_case: RegisterUser = Depends(register_user_use_case),
) -> UserOut:
    user = await use_case.execute(email=body.email, password=body.password)
    return UserOut.from_entity(user)


@router.post("/login", response_model=LoginOut)
async def login(
    body: LoginIn,
    use_case: AuthenticateUser = Depends(authenticate_user_use_case),
) -> LoginOut:
    session = await use_case.execute(email=body.email, password=body.password)
    return LoginOut(
        access_token=session.access_token,
        token_type=session.token_type,
        expires_in=session.expires_in,
        user=UserOut.from_entity(session.user),
    )


@router.get("/me", response_model=UserOut)
async def me(
    current: CurrentUser = Depends(get_current_user),
    use_case: GetCurrentUser = Depends(get_current_user_use_case),
) -> UserOut:
    user = await use_case.execute(current.id)
    return UserOut.from_entity(user)
