from pydantic import BaseModel, Field


class TokenRefresh(BaseModel):
    refresh_token: str


class CambiarPassword(BaseModel):
    password_actual: str
    password_nueva: str = Field(min_length=8, max_length=64)


class TokenRespuesta(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
