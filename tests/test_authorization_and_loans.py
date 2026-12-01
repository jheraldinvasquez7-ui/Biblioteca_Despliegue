from datetime import date, timedelta

from app.core.security import hashear_password
from app.models.autor import Autor
from app.models.categoria import Categoria
from app.models.libro import Libro
from app.models.prestamo import Prestamo
from app.models.socio import Socio
from app.models.usuario import RolUsuario, Usuario


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def login(client, email, password="BiblioPass123"):
    return client.post("/api/v1/auth/login", data={"username": email, "password": password}).json()["access_token"]


def test_roles_propiedad_multas_y_pagos(client, db):
    author = Autor(nombre="Autor de Prueba")
    category = Categoria(nombre="pruebas")
    ana = Socio(nombre="Ana Torres", email="ana@example.com", activo=True, fecha_alta=date.today())
    luis = Socio(nombre="Luis Perez", email="luis@example.com", activo=True, fecha_alta=date.today())
    biblio = Usuario(email="biblio@example.com", nombre="Bibliotecario",
                     password_hash=hashear_password("BiblioPass123"), rol=RolUsuario.bibliotecario)
    ana_user = Usuario(email="ana@example.com", nombre="Ana Torres",
                       password_hash=hashear_password("AnaPass123"), rol=RolUsuario.socio, socio=ana)
    luis_user = Usuario(email="luis@example.com", nombre="Luis Perez",
                        password_hash=hashear_password("LuisPass123"), rol=RolUsuario.socio, socio=luis)
    book = Libro(titulo="Libro de prueba", isbn="9781111111111", anio_publicacion=2020,
                 ejemplares=3, autor=author, categorias=[category])
    self_service_book = Libro(titulo="Préstamo desde catálogo", isbn="9781111111112",
                              anio_publicacion=2021, ejemplares=2, autor=author,
                              categorias=[category])
    db.add_all([biblio, ana_user, luis_user, book])
    db.add(self_service_book)
    db.flush()
    overdue = Prestamo(libro=book, socio=ana, fecha_prestamo=date.today()-timedelta(days=20),
                       fecha_limite=date.today()-timedelta(days=13), multa=0)
    luis_loan = Prestamo(libro=book, socio=luis, fecha_prestamo=date.today(),
                         fecha_limite=date.today()+timedelta(days=14), multa=0)
    db.add_all([overdue, luis_loan]); db.commit()
    ana_loan_id, luis_loan_id, book_id, self_service_book_id = overdue.id, luis_loan.id, book.id, self_service_book.id

    ana_token = login(client, "ana@example.com", "AnaPass123")
    staff_token = login(client, "biblio@example.com")
    assert client.post("/api/v1/libros/", headers=bearer(ana_token), json={}).status_code == 403
    own = client.get("/api/v1/prestamos?socio_id=" + str(luis.id), headers=bearer(ana_token))
    assert own.status_code == 200 and own.json()["total"] == 1
    assert own.json()["items"][0]["socio_id"] == ana.id
    self_service = client.post(
        "/api/v1/socios/me/prestamos",
        headers=bearer(login(client, "luis@example.com", "LuisPass123")),
        json={"libro_id": self_service_book_id, "dias": 7},
    )
    assert self_service.status_code == 201, self_service.text
    assert self_service.json()["socio_id"] == luis.id
    assert self_service.json()["registrado_por_id"] is None
    assert self_service.json()["fecha_limite"] == (date.today() + timedelta(days=7)).isoformat()
    fines = client.get(
        "/api/v1/socios/me/multas",
        headers=bearer(login(client, "luis@example.com", "LuisPass123")),
    )
    assert fines.status_code == 200
    assert fines.json() == {"items": [], "total_adeudado": 0}
    assert client.post("/api/v1/socios/me/prestamos", headers=bearer(ana_token),
                       json={"libro_id": self_service_book_id}).status_code == 422
    assert client.post("/api/v1/prestamos", headers=bearer(ana_token),
                       json={"libro_id": self_service_book_id, "socio_id": ana.id}).status_code == 403
    assert client.get(f"/api/v1/prestamos/{luis_loan_id}", headers=bearer(ana_token)).status_code == 404
    assert client.get("/api/v1/reportes/resumen", headers=bearer(ana_token)).status_code == 403
    assert client.get("/api/v1/reportes/resumen", headers=bearer(staff_token)).status_code == 200

    returned = client.post(f"/api/v1/prestamos/{ana_loan_id}/devolucion", headers=bearer(staff_token), json={})
    assert returned.status_code == 200 and returned.json()["multa"] == 6.5
    assert client.post("/api/v1/prestamos/", headers=bearer(staff_token),
                       json={"libro_id": book_id, "socio_id": ana.id}).json()["detail"] == "El socio tiene multas pendientes"
    assert client.post(f"/api/v1/prestamos/{ana_loan_id}/pago-multa", headers=bearer(staff_token)).status_code == 200
    assert client.post(f"/api/v1/prestamos/{ana_loan_id}/pago-multa", headers=bearer(staff_token)).status_code == 409
    next_loan = client.post("/api/v1/prestamos/", headers=bearer(staff_token),
                            json={"libro_id": book_id, "socio_id": ana.id})
    assert next_loan.status_code == 201
    assert next_loan.json()["registrado_por_id"] == biblio.id

    profile = client.patch("/api/v1/socios/me", headers=bearer(ana_token), json={"activo": False})
    assert profile.status_code == 422


def test_catalogo_reportes_socios_y_gestion_admin(client, db):
    admin = Usuario(email="admin@example.com", nombre="Admin",
                    password_hash=hashear_password("AdminPass123"), rol=RolUsuario.admin)
    db.add(admin); db.commit()
    admin_token = login(client, "admin@example.com", "AdminPass123")
    librarian = client.post("/api/v1/usuarios", headers=bearer(admin_token), json={
        "email": "biblio@example.com", "nombre": "Bibliotecario",
        "password": "BiblioPass123", "rol": "bibliotecario",
    })
    assert librarian.status_code == 201
    staff_token = login(client, "biblio@example.com")

    author = client.post("/api/v1/autores", headers=bearer(staff_token), json={
        "nombre": "Autor Uno", "nacionalidad": "Colombiana", "anio_naci": 1980,
    })
    assert author.status_code == 201
    category = client.post("/api/v1/categorias", headers=bearer(staff_token), json={"nombre": "novela"})
    assert category.status_code == 201
    book = client.post("/api/v1/libros/", headers=bearer(staff_token), json={
        "titulo": "Libro Uno", "isbn": "9782222222222", "anio_publicacion": 2020,
        "ejemplares": 2, "autor_id": author.json()["id"], "categoria_ids": [category.json()["id"]],
    })
    assert book.status_code == 201, book.text
    book_id = book.json()["id"]
    assert client.get("/api/v1/libros/").json()["total"] == 1
    assert client.get(f"/api/v1/libros/{book_id}").status_code == 200
    assert client.get(f"/api/v1/autores/{author.json()['id']}/libros").json()["total"] == 1
    assert client.get("/api/v1/reportes/autores", headers=bearer(admin_token)).status_code == 200
    assert client.patch(f"/api/v1/libros/{book_id}", headers=bearer(staff_token), json={"titulo": "Libro Editado"}).status_code == 200
    assert client.delete(f"/api/v1/libros/{book_id}", headers=bearer(staff_token)).status_code == 403
    assert client.delete(f"/api/v1/libros/{book_id}", headers=bearer(admin_token)).status_code == 204
    assert client.patch(f"/api/v1/autores/{author.json()['id']}", headers=bearer(staff_token), json={"nacionalidad": "Chile"}).status_code == 200
    assert client.patch(f"/api/v1/categorias/{category.json()['id']}", headers=bearer(staff_token), json={"descripcion": "Narrativa"}).status_code == 200
    assert client.get("/api/v1/autores").json()["total"] == 1
    assert client.get("/api/v1/categorias").json()["total"] == 1

    member = client.post("/api/v1/socios", headers=bearer(staff_token), json={
        "nombre": "Socio Nuevo", "email": "nuevo@example.com", "telefono": "3001234567",
    })
    assert member.status_code == 201
    member_id = member.json()["id"]
    assert client.get("/api/v1/socios", headers=bearer(staff_token)).json()["total"] == 1
    assert client.get(f"/api/v1/socios/{member_id}", headers=bearer(staff_token)).status_code == 200
    assert client.patch(f"/api/v1/socios/{member_id}", headers=bearer(staff_token), json={"nombre": "Socio Actualizado"}).status_code == 200
    assert client.delete(f"/api/v1/socios/{member_id}", headers=bearer(admin_token)).status_code == 204

    for path in ("libros-mas-prestados", "categorias", "prestamos-vencidos", "socios-con-multas", "autores"):
        assert client.get(f"/api/v1/reportes/{path}", headers=bearer(staff_token)).status_code == 200
    assert client.get("/api/v1/usuarios", headers=bearer(admin_token)).json()["total"] == 2
    assert client.patch(f"/api/v1/usuarios/{librarian.json()['id']}/rol", headers=bearer(admin_token), json={"rol": "admin"}).status_code == 200
    assert client.patch(f"/api/v1/usuarios/{librarian.json()['id']}/activo", headers=bearer(admin_token), json={"activo": False}).status_code == 200
    assert client.get("/api/v1/auth/me", headers=bearer(staff_token)).status_code == 403
    assert client.patch(f"/api/v1/usuarios/{admin.id}/rol", headers=bearer(admin_token), json={"rol": "socio"}).status_code == 422
    assert client.delete(f"/api/v1/autores/{author.json()['id']}", headers=bearer(admin_token)).status_code == 204
    assert client.delete(f"/api/v1/categorias/{category.json()['id']}", headers=bearer(admin_token)).status_code == 204
