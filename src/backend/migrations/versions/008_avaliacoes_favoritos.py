"""RF-FINAL01 e RF-FINAL02: avaliações de produtos e favoritos.

Cria as tabelas avaliacoes e favoritos. Aditiva e condicional: só cria
o que ainda não existe e não altera nenhuma tabela anterior.

Revision ID: 008_avaliacoes_favoritos
Revises: 007_pedido_vale
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "008_avaliacoes_favoritos"
down_revision = "007_pedido_vale"
branch_labels = None
depends_on = None


def _tabelas():
    if op.get_context().as_sql:
        return set()
    return set(inspect(op.get_bind()).get_table_names())


def upgrade():
    tabelas = _tabelas()

    if "avaliacoes" not in tabelas:
        op.create_table(
            "avaliacoes",
            sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
            sa.Column("cliente_id", sa.BigInteger(), sa.ForeignKey("clientes.id"), nullable=False),
            sa.Column("produto_id", sa.BigInteger(), sa.ForeignKey("produtos.id"), nullable=False),
            sa.Column("nota", sa.SmallInteger(), nullable=False),
            sa.Column("comentario", sa.String(length=500), nullable=True),
            sa.Column("criado_em", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.Column("atualizado_em", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.CheckConstraint("nota >= 1 AND nota <= 5", name="ck_avaliacoes_nota"),
            sa.UniqueConstraint("cliente_id", "produto_id", name="uq_avaliacoes_cliente_produto"),
        )
        op.create_index("ix_avaliacoes_cliente_id", "avaliacoes", ["cliente_id"])
        op.create_index("ix_avaliacoes_produto_id", "avaliacoes", ["produto_id"])

    if "favoritos" not in tabelas:
        op.create_table(
            "favoritos",
            sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
            sa.Column("cliente_id", sa.BigInteger(), sa.ForeignKey("clientes.id"), nullable=False),
            sa.Column("produto_id", sa.BigInteger(), sa.ForeignKey("produtos.id"), nullable=False),
            sa.Column("observacao", sa.String(length=200), nullable=True),
            sa.Column("criado_em", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.Column("atualizado_em", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.UniqueConstraint("cliente_id", "produto_id", name="uq_favoritos_cliente_produto"),
        )
        op.create_index("ix_favoritos_cliente_id", "favoritos", ["cliente_id"])
        op.create_index("ix_favoritos_produto_id", "favoritos", ["produto_id"])


def downgrade():
    tabelas = _tabelas()

    if "favoritos" in tabelas:
        op.drop_table("favoritos")

    if "avaliacoes" in tabelas:
        op.drop_table("avaliacoes")
