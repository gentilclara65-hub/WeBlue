# ============================================================
# MODELO FAVORITO (RF-FINAL02)
# ============================================================

from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class Favorito(Base):
    """Produto que o cliente guardou na sua lista de favoritos."""

    __tablename__ = "favoritos"

    __table_args__ = (
        UniqueConstraint(
            "cliente_id",
            "produto_id",
            name="uq_favoritos_cliente_produto",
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

    observacao: Mapped[str | None] = mapped_column(String(200), nullable=True)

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
