"""Registra que usuario creo cada prestamo."""
from alembic import op
import sqlalchemy as sa

revision = "0005_auditoria_prestamos"
down_revision = "0004_refresh_tokens"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("prestamos", sa.Column("registrado_por_id", sa.Integer(), nullable=True))
    op.create_foreign_key(op.f("fk_prestamos_registrado_por_id_usuarios"), "prestamos", "usuarios",
                          ["registrado_por_id"], ["id"], ondelete="SET NULL")


def downgrade() -> None:
    op.drop_constraint(op.f("fk_prestamos_registrado_por_id_usuarios"), "prestamos", type_="foreignkey")
    op.drop_column("prestamos", "registrado_por_id")
