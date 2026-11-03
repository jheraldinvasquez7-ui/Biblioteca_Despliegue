"""Crea usuarios y roles."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003_usuarios"
down_revision = "0002_multa_pagada"
branch_labels = None
depends_on = None
rol = postgresql.ENUM("admin", "bibliotecario", "socio", name="rolusuario", create_type=False)


def upgrade() -> None:
    bind = op.get_bind()
    rol.create(bind, checkfirst=True)
    op.create_table("usuarios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(150), nullable=False),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("rol", rol, nullable=False, server_default="socio"),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("intentos_fallidos", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("bloqueado_hasta", sa.DateTime(timezone=True), nullable=True),
        sa.Column("socio_id", sa.Integer(), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["socio_id"], ["socios.id"], name=op.f("fk_usuarios_socio_id_socios"), ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_usuarios")),
        sa.UniqueConstraint("socio_id", name=op.f("uq_usuarios_socio_id")))
    op.create_index("ix_usuarios_email", "usuarios", ["email"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_usuarios_email", table_name="usuarios")
    op.drop_table("usuarios")
    rol.drop(op.get_bind(), checkfirst=True)
