import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.models.usuario import RolUsuario


class UsuarioRegistro(BaseModel):
    email: EmailStr
    nombre: str = Field(min_length=3, max_length=100)
    telefono: str | None = Field(default=None, pattern=r"^[0-9\s+]{7,15}$")
    password: str = Field(min_length=8, max_length=64)
    confirmar_password: str

    @model_validator(mode="after")
    def validar_password(self):
        if not re.search(r"[A-Z]", self.password) or not re.search(r"[a-z]", self.password) or not re.search(r"\d", self.password):
            raise ValueError("La contrasena debe incluir mayuscula, minuscula y numero")
        if self.password != self.confirmar_password:
            raise ValueError("Las contrasenas no coinciden")
        return self


class UsuarioRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    nombre: str
    rol: RolUsuario
    activo: bool
    socio_id: int | None
    creado_en: datetime


class UsuarioCrearStaff(BaseModel):
    email: EmailStr
    nombre: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=64)
    rol: RolUsuario

    @model_validator(mode="after")
    def validar_password(self):
        if not re.search(r"[A-Z]", self.password) or not re.search(r"[a-z]", self.password) or not re.search(r"\d", self.password):
            raise ValueError("La contrasena debe incluir mayuscula, minuscula y numero")
        return self


class UsuarioRolActualizar(BaseModel):
    rol: RolUsuario


class UsuarioActivoActualizar(BaseModel):
    activo: bool
