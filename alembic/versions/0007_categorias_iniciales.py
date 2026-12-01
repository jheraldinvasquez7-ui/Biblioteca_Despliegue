"""Agrega categorías iniciales para el catálogo."""
from alembic import op
import sqlalchemy as sa


revision = "0007_categorias_iniciales"
down_revision = "0006_portadas_libros"
branch_labels = None
depends_on = None


CATEGORIAS = [
    ("novela", "Narraciones literarias extensas."),
    ("cuento", "Relatos breves de ficción."),
    ("poesía", "Obras literarias escritas en verso."),
    ("ciencia ficción", "Historias sobre ciencia, tecnología y futuros posibles."),
    ("fantasía", "Relatos de mundos imaginarios y elementos mágicos."),
    ("misterio", "Historias de enigmas, investigación y suspenso."),
    ("romance", "Historias centradas en relaciones amorosas."),
    ("historia", "Obras sobre acontecimientos y procesos históricos."),
    ("biografía", "Relatos sobre la vida de personas reales."),
    ("ciencia", "Libros de divulgación e investigación científica."),
    ("tecnología", "Obras sobre informática, innovación y tecnología."),
    ("filosofía", "Textos sobre pensamiento, conocimiento y ética."),
    ("infantil", "Lecturas pensadas para niñas y niños."),
    ("juvenil", "Lecturas dirigidas a adolescentes y jóvenes."),
    ("desarrollo personal", "Obras sobre aprendizaje y crecimiento personal."),
]


def upgrade() -> None:
    bind = op.get_bind()
    bind.execute(
        sa.text(
            "INSERT INTO categorias (nombre, descripcion) "
            "VALUES (:nombre, :descripcion) "
            "ON CONFLICT (nombre) DO NOTHING"
        ),
        [{"nombre": nombre, "descripcion": descripcion} for nombre, descripcion in CATEGORIAS],
    )


def downgrade() -> None:
    # Keep seed categories so a downgrade cannot remove categories now used by the library.
    pass
