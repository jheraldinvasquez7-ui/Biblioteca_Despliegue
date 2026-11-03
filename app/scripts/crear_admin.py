from getpass import getpass

from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.core.security import hashear_password
from app.models.usuario import RolUsuario, Usuario


def main() -> None:
    email = input("Email del administrador: ").strip().lower()
    nombre = input("Nombre: ").strip().title()
    password = getpass("Contrasena: ")
    confirmacion = getpass("Confirmar contrasena: ")
    if password != confirmacion:
        raise SystemExit("Las contrasenas no coinciden")
    if len(password) < 8 or not any(c.isupper() for c in password) or not any(c.islower() for c in password) or not any(c.isdigit() for c in password):
        raise SystemExit("Use al menos 8 caracteres, mayuscula, minuscula y numero")
    with SessionLocal() as db:
        if db.scalar(select(Usuario.id).where(func.lower(Usuario.email) == email)):
            print("El usuario ya existe; no se realizaron cambios.")
            return
        db.add(Usuario(email=email, nombre=nombre, password_hash=hashear_password(password),
                       rol=RolUsuario.admin, activo=True))
        db.commit()
        print("Administrador creado.")


if __name__ == "__main__":
    main()
