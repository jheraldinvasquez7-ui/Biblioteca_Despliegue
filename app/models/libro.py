from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.categoria import libro_categoria

class Libro(Base):
    __tablename__ = "libros"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    titulo: Mapped[str] = mapped_column(String(150), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    isbn: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    anio_publicacion: Mapped[int] = mapped_column(Integer, nullable=False)
    ejemplares: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    autor_id: Mapped[int] = mapped_column(ForeignKey("autores.id"), nullable=False)
    portada_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    portada_public_id: Mapped[str | None] = mapped_column(String(255), nullable=True)

    autor: Mapped["Autor"] = relationship(back_populates="libros")
    categorias: Mapped[list["Categoria"]] = relationship(secondary=libro_categoria, back_populates="libros")
    prestamos: Mapped[list["Prestamo"]] = relationship(back_populates="libro")
