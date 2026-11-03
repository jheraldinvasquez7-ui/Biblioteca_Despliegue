from datetime import date, timedelta

from app.models.socio import Socio
from app.models.usuario import RolUsuario, Usuario


def registrar(client, email="ana@example.com", nombre="Ana Torres", password="AnaPass123", confirmar="AnaPass123"):
    return client.post("/api/v1/auth/registro", json={
        "email": email, "nombre": nombre, "password": password,
        "confirmar_password": confirmar, "telefono": "3001234567",
    })


def login(client, email, password):
    return client.post("/api/v1/auth/login", data={"username": email, "password": password})


def test_registro_valida_y_protege_credenciales(client):
    assert registrar(client, password="abcdefgh").status_code == 422
    assert registrar(client, confirmar="Distinta123").status_code == 422
    response = registrar(client)
    assert response.status_code == 201
    body = response.json()
    assert body["rol"] == "socio" and body["socio_id"]
    assert "password" not in body and "password_hash" not in body
    assert registrar(client, email="ANA@EXAMPLE.COM").status_code == 409


def test_login_jwt_refresh_rotation_y_www_authenticate(client):
    registrar(client)
    assert login(client, "ana@example.com", "incorrecta").json()["detail"] == "Credenciales inv\u00e1lidas"
    assert login(client, "no-existe@example.com", "Incorrecta123").json()["detail"] == "Credenciales inv\u00e1lidas"
    tokens = login(client, "ana@example.com", "AnaPass123").json()
    assert tokens["token_type"] == "bearer" and tokens["expires_in"] == 900
    missing = client.get("/api/v1/auth/me")
    assert missing.status_code == 401
    assert missing.headers["www-authenticate"] == "Bearer"
    assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer " + tokens["access_token"] + "x"}).status_code == 401
    assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer " + tokens["refresh_token"]}).status_code == 401
    rotated = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert rotated.status_code == 200
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}).status_code == 401


def test_logout_revoca_refresh_y_bloqueo_por_intentos(client):
    registrar(client)
    tokens = login(client, "ana@example.com", "AnaPass123").json()
    assert client.post("/api/v1/auth/logout", json={"refresh_token": tokens["refresh_token"]},
                       headers={"Authorization": "Bearer " + tokens["access_token"]}).status_code == 204
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]}).status_code == 401

    registrar(client, email="luis@example.com", nombre="Luis Perez", password="LuisPass123", confirmar="LuisPass123")
    for _ in range(4):
        assert login(client, "luis@example.com", "mal").status_code == 401
    assert login(client, "luis@example.com", "mal").status_code == 423
    assert login(client, "luis@example.com", "LuisPass123").status_code == 423


def test_rate_limit_login(client):
    for attempt in range(10):
        assert login(client, "no-existe@example.com", "Incorrecta123").status_code == 401
    assert login(client, "no-existe@example.com", "Incorrecta123").status_code == 429


def test_salud_y_catalogo_publicos(client):
    assert client.get("/api/v1/health").json() == {"status": "ok", "database": "ok"}
    listing = client.get("/api/v1/libros/")
    assert listing.status_code == 200
    assert set(listing.json()) == {"items", "total", "skip", "limit"}

