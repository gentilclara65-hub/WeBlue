# ============================================================
# MODELO AVALIAÇÃO DE PRODUTO (RF-FINAL01)
# ============================================================

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class Avaliacao(Base):
    """Nota (1 a 5) e comentário de um cliente sobre um produto."""

    __tablename__ = "avaliacoes"

    __table_args__ = (
        CheckConstraint(
            "nota >= 1 AND nota <= 5",
            name="ck_avaliacoes_nota",
        ),
        UniqueConstraint(
            "cliente_id",
            "produto_id",
            name="uq_avaliacoes_cliente_produto",
        ),
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True).with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )

    cliente_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("clientes.id"),
        nullable=False,
        index=True,
    )

    produto_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("produtos.id"),
        nullable=False,
        index=True,
    )

    nota: Mapped[int] = mapped_column(SmallInteger, nullable=False)

    comentario: Mapped[str | None] = mapped_column(String(500), nullable=True)

    criado_em: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=datetime.now,
    )
