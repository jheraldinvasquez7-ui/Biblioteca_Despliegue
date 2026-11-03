from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.controllers import auth as auth_controller
from app.core.dependencies import CurrentUser, SessionDep
from app.schemas.auth import CambiarPassword, TokenRefresh, TokenRespuesta
from app.schemas.usuario import UsuarioRegistro, UsuarioRespuesta

router = APIRouter(prefix="/auth", tags=["Autenticacion"])
limiter = Limiter(key_func=get_remote_address)


@router.post("/registro", response_model=UsuarioRespuesta, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
def registro(request: Request, datos: UsuarioRegistro, db: SessionDep):
    return auth_controller.registrar_socio(db, datos)


@router.post("/login", response_model=TokenRespuesta)
@limiter.limit("10/minute")
def iniciar_sesion(request: Request, db: SessionDep, form: OAuth2PasswordRequestForm = Depends()):
    return auth_controller.login(db, form.username, form.password)


@router.post("/refresh", response_model=TokenRespuesta)
def refresh(datos: TokenRefresh, db: SessionDep):
    return auth_controller.rotar_refresh(db, datos.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(datos: TokenRefresh, usuario: CurrentUser, db: SessionDep):
    auth_controller.cerrar_sesion(db, datos.refresh_token, usuario.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UsuarioRespuesta)
def me(usuario: CurrentUser):
    return usuario


@router.patch("/me/password", status_code=status.HTTP_204_NO_CONTENT)
def actualizar_password(datos: CambiarPassword, usuario: CurrentUser, db: SessionDep):
    auth_controller.cambiar_password(db, usuario, datos)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
