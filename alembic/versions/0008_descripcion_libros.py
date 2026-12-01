"""Agrega descripciones al catalogo de libros."""
from alembic import op
import sqlalchemy as sa


revision = "0008_descripcion_libros"
down_revision = "0007_categorias_iniciales"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("libros", sa.Column("descripcion", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("libros", "descripcion")
