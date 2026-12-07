"""RF-008: pagamento de pedidos com vale-presente.

Acrescenta em pedidos o código do vale usado na compra e o valor
abatido, para que o cancelamento devolva o saldo ao vale. Aditivo e
condicional: nada existente é alterado ou removido.

Revision ID: 007_pedido_vale
Revises: 006_vales_endereco
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision = "007_pedido_vale"
down_revision = "006_vales_endereco"
branch_labels = None
depends_on = None


def _colunas():
    if op.get_context().as_sql:
        return set()
    return {c["name"] for c in inspect(op.get_bind()).get_columns("pedidos")}


def upgrade():
    colunas = _colunas()

    if "vale_codigo" not in colunas:
        op.add_column(
            "pedidos",
            sa.Column("vale_codigo", sa.String(length=20), nullable=True),
        )

    if "valor_vale" not in colunas:
        op.add_column(
            "pedidos",
            sa.Column("valor_vale", sa.Numeric(10, 2), nullable=True),
        )


def downgrade():
    colunas = _colunas()

    if "valor_vale" in colunas:
        op.drop_column("pedidos", "valor_vale")

    if "vale_codigo" in colunas:
        op.drop_column("pedidos", "vale_codigo")
