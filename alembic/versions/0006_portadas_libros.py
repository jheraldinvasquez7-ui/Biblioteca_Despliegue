"""Agrega metadatos de portadas a los libros."""
from alembic import op
import sqlalchemy as sa


revision = "0006_portadas_libros"
down_revision = "0005_auditoria_prestamos"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("libros", sa.Column("portada_url", sa.String(length=512), nullable=True))
    op.add_column("libros", sa.Column("portada_public_id", sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column("libros", "portada_public_id")
    op.drop_column("libros", "portada_url")