"""Estado inicial de la biblioteca (Taller 1)."""
from alembic import op
import sqlalchemy as sa

revision = "0001_estado_inicial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("autores",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("nacionalidad", sa.String(60), nullable=True),
        sa.Column("anio_naci", sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_autores")),
        sa.UniqueConstraint("nombre", name=op.f("uq_autores_nombre")))
    op.create_index("ix_autores_id", "autores", ["id"])
    op.create_table("categorias",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(50), nullable=False),
        sa.Column("descripcion", sa.String(200), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_categorias")),
        sa.UniqueConstraint("nombre", name=op.f("uq_categorias_nombre")))
    op.create_index("ix_categorias_id", "categorias", ["id"])
    op.create_table("socios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(100), nullable=False),
        sa.Column("email", sa.String(100), nullable=False),
        sa.Column("telefono", sa.String(20), nullable=True),
        sa.Column("activo", sa.Boolean(), nullable=True),
        sa.Column("fecha_alta", sa.Date(), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_socios")))
    op.create_index("ix_socios_id", "socios", ["id"])
    op.create_index("ix_socios_email", "socios", ["email"], unique=True)
    op.create_table("libros",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("titulo", sa.String(150), nullable=False),
        sa.Column("isbn", sa.String(50), nullable=False),
        sa.Column("anio_publicacion", sa.Integer(), nullable=False),
        sa.Column("ejemplares", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("autor_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["autor_id"], ["autores.id"], name=op.f("fk_libros_autor_id_autores")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_libros")))
    op.create_index("ix_libros_id", "libros", ["id"])
    op.create_index("ix_libros_isbn", "libros", ["isbn"], unique=True)
    op.create_table("libro_categoria",
        sa.Column("libro_id", sa.Integer(), nullable=False),
        sa.Column("categoria_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["categoria_id"], ["categorias.id"], name=op.f("fk_libro_categoria_categoria_id_categorias")),
        sa.ForeignKeyConstraint(["libro_id"], ["libros.id"], name=op.f("fk_libro_categoria_libro_id_libros")),
        sa.PrimaryKeyConstraint("libro_id", "categoria_id", name=op.f("pk_libro_categoria")))
    op.create_table("prestamos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("libro_id", sa.Integer(), nullable=False),
        sa.Column("socio_id", sa.Integer(), nullable=False),
        sa.Column("fecha_prestamo", sa.Date(), nullable=False),
        sa.Column("fecha_limite", sa.Date(), nullable=False),
        sa.Column("fecha_devolucion", sa.Date(), nullable=True),
        sa.Column("multa", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(["libro_id"], ["libros.id"], name=op.f("fk_prestamos_libro_id_libros")),
        sa.ForeignKeyConstraint(["socio_id"], ["socios.id"], name=op.f("fk_prestamos_socio_id_socios")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_prestamos")))
    op.create_index("ix_prestamos_id", "prestamos", ["id"])


def downgrade() -> None:
    op.drop_index("ix_prestamos_id", table_name="prestamos")
    op.drop_table("prestamos")
    op.drop_table("libro_categoria")
    op.drop_index("ix_libros_isbn", table_name="libros")
    op.drop_index("ix_libros_id", table_name="libros")
    op.drop_table("libros")
    op.drop_index("ix_socios_email", table_name="socios")
    op.drop_index("ix_socios_id", table_name="socios")
    op.drop_table("socios")
    op.drop_index("ix_categorias_id", table_name="categorias")
    op.drop_table("categorias")
    op.drop_index("ix_autores_id", table_name="autores")
    op.drop_table("autores")
