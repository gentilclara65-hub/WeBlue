"""RF-007: tabela de cupons gerenciada pelo administrador.

Os cupons deixam de ser fixos no código e passam a viver na tabela
`cupons`. Em produção (Neon) esta revisão já havia sido aplicada; por
isso a criação é condicional: só cria e popula a tabela se ela ainda
não existir.

Revision ID: 005_cupons
Revises: 004_pedido_cupom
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


revision = "005_cupons"
down_revision = "004_pedido_cupom"
branch_labels = None
depends_on = None


CUPONS_INICIAIS = [
    # codigo, tipo, valor, minimo, limite
    ("INAUGURA10", "percentual", "10", "100.00", "25.00"),
    ("INAUGURA15", "percentual", "15", "200.00", "40.00"),
    ("BEMVINDA10", "percentual", "10", "120.00", "25.00"),
    ("CUIDESE12", "percentual", "12", "150.00", "30.00"),
    ("BELEZA15", "percentual", "15", "250.00", "45.00"),
    ("MIMO20", "fixo", "20.00", "150.00", None),
    ("ROTINA10", "percentual", "10", "100.00", "20.00"),
    ("KIT15", "percentual", "15", "180.00", "35.00"),
    ("WEBLUE25", "fixo", "25.00", "250.00", None),
    ("SUPER10", "percentual", "10", "80.00", "15.00"),
]


def upgrade():
    if "cupons" in _tabelas():
        return

    cupons = op.create_table(
        "cupons",
        sa.Column("id", _bigint_id(), autoincrement=True, nullable=False),
        sa.Column("codigo", sa.String(length=40), nullable=False),
        sa.Column("tipo", sa.String(length=20), nullable=False),
        sa.Column("valor", sa.Numeric(10, 2), nullable=False),
        sa.Column(
            "minimo",
            sa.Numeric(10, 2),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("limite", sa.Numeric(10, 2), nullable=True),
        sa.Column(
            "ativo",
            sa.Boolean(),
            server_default=sa.true(),
            nullable=False,
        ),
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
        sa.UniqueConstraint("codigo", name="uq_cupons_codigo"),
        sa.CheckConstraint(
            "tipo IN ('percentual', 'fixo')",
            name="ck_cupons_tipo",
        ),
        sa.CheckConstraint("valor > 0", name="ck_cupons_valor"),
        sa.CheckConstraint("minimo >= 0", name="ck_cupons_minimo"),
        sa.CheckConstraint(
            "limite IS NULL OR limite > 0",
            name="ck_cupons_limite",
        ),
        sa.CheckConstraint(
            "tipo <> 'percentual' OR valor <= 100",
            name="ck_cupons_percentual",
        ),
    )
    op.create_index("ix_cupons_ativo", "cupons", ["ativo"])

    op.bulk_insert(
        cupons,
        [
            {
                "codigo": codigo,
                "tipo": tipo,
                "valor": Decimal(valor),
                "minimo": Decimal(minimo),
                "limite": Decimal(limite) if limite else None,
                "ativo": True,
            }
            for codigo, tipo, valor, minimo, limite in CUPONS_INICIAIS
        ],
    )


def downgrade():
    if "cupons" in _tabelas():
        op.drop_index("ix_cupons_ativo", table_name="cupons")
        op.drop_table("cupons")
