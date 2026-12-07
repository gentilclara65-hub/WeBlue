"""RF-006 e RF-008: endereço do pedido e vales-presente.

- pedidos.endereco (e metodo_pagamento / quantidade_parcelas, se ainda
  não existirem): dados do checkout.
- vales_presente: vales gerados automaticamente por compras acima de
  R$ 299,90 (pedido_id) e vales comprados avulso pelos clientes.

Tudo é aditivo e condicional: nenhuma coluna ou tabela existente é
alterada ou removida.

Revision ID: 006_vales_endereco
Revises: 005_cupons
"""
from decimal import Decimal

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect
from sqlalchemy.dialects import mysql


def _bigint_id():
    return (
        sa.BigInteger()
        .with_variant(mysql.BIGINT(unsigned=True), "mysql")
        .with_variant(sa.Integer(), "sqlite")
    )


def _tabelas():
    """Tabelas existentes (vazio ao gerar SQL offline)."""
    if op.get_context().as_sql:
        return set()
    return set(inspect(op.get_bind()).get_table_names())


revision = "006_vales_endereco"
down_revision = "005_cupons"
branch_labels = None
depends_on = None


def upgrade():
    colunas_pedidos = set()
    if not op.get_context().as_sql:
        colunas_pedidos = {
            coluna["name"]
            for coluna in inspect(op.get_bind()).get_columns("pedidos")
        }

    if "metodo_pagamento" not in colunas_pedidos:
        op.add_column(
            "pedidos",
            sa.Column("metodo_pagamento", sa.String(length=20), nullable=True),
        )

    if "quantidade_parcelas" not in colunas_pedidos:
        op.add_column(
            "pedidos",
            sa.Column(
                "quantidade_parcelas",
                sa.Integer(),
                server_default=sa.text("1"),
                nullable=False,
            ),
        )

    if "endereco" not in colunas_pedidos:
        op.add_column(
            "pedidos",
            sa.Column("endereco", sa.String(length=250), nullable=True),
        )

    # --------------------------------------------------------
    # RF-008: vales-presente
    # --------------------------------------------------------
    if "vales_presente" in _tabelas():
        return

    op.create_table(
        "vales_presente",
        sa.Column("id", _bigint_id(), autoincrement=True, nullable=False),
        sa.Column("codigo", sa.String(length=20), nullable=False),
        sa.Column("cliente_id", _bigint_id(), nullable=False),
        sa.Column("pedido_id", _bigint_id(), nullable=True),
        sa.Column("valor", sa.Numeric(10, 2), nullable=False),
        sa.Column("saldo", sa.Numeric(10, 2), nullable=False),
        sa.Column("nome_destinatario", sa.String(length=120), nullable=False),
        sa.Column("email_destinatario", sa.String(length=254), nullable=False),
        sa.Column("mensagem", sa.String(length=300), nullable=True),
        sa.Column("metodo_pagamento", sa.String(length=20), nullable=False),
        sa.Column(
            "status",
            sa.String(length=20),
            server_default=sa.text("'ATIVO'"),
            nullable=False,
        ),
        sa.Column("validade", sa.Date(), nullable=False),
        sa.Column(
            "criado_em",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "atualizado_em",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(
            ["cliente_id"],
            ["clientes.id"],
            name="fk_vales_presente_cliente",
        ),
        sa.ForeignKeyConstraint(
            ["pedido_id"],
            ["pedidos.id"],
            name="fk_vales_presente_pedido",
        ),
        sa.UniqueConstraint("codigo", name="uq_vales_presente_codigo"),
        sa.CheckConstraint(
            "valor >= 25 AND valor <= 1000",
            name="ck_vales_presente_valor",
        ),
        sa.CheckConstraint(
            "saldo >= 0 AND saldo <= valor",
            name="ck_vales_presente_saldo",
        ),
        sa.CheckConstraint(
            "status IN ('ATIVO', 'USADO', 'EXPIRADO')",
            name="ck_vales_presente_status",
        ),
    )
    op.create_index(
        "ix_vales_presente_cliente_id",
        "vales_presente",
        ["cliente_id"],
    )
    op.create_index(
        "ix_vales_presente_pedido_id",
        "vales_presente",
        ["pedido_id"],
    )


def downgrade():
    if "vales_presente" in _tabelas():
        op.drop_index("ix_vales_presente_pedido_id", table_name="vales_presente")
        op.drop_index("ix_vales_presente_cliente_id", table_name="vales_presente")
        op.drop_table("vales_presente")

    if not op.get_context().as_sql:
        colunas = {c["name"] for c in inspect(op.get_bind()).get_columns("pedidos")}
        if "endereco" in colunas:
            op.drop_column("pedidos", "endereco")
