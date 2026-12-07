# ============================================================
# MODELO CUPOM DE DESCONTO (RF-007)
# ============================================================

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    Numeric,
    String,
    text,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


TIPOS_CUPOM = ("percentual", "fixo")


class Cupom(Base):
    """Cupom de desconto aplicado no checkout."""

    __tablename__ = "cupons"

    __table_args__ = (
        CheckConstraint(
            "tipo IN ('percentual', 'fixo')",
            name="ck_cupons_tipo",
        ),
        CheckConstraint("valor > 0", name="ck_cupons_valor"),
        CheckConstraint("minimo >= 0", name="ck_cupons_minimo"),
        CheckConstraint(
            "limite IS NULL OR limite > 0",
            name="ck_cupons_limite",
        ),
        CheckConstraint(
            "tipo <> 'percentual' OR valor <= 100",
            name="ck_cupons_percentual",
        ),
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True).with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )

    codigo: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
        unique=True,
    )

    tipo: Mapped[str] = mapped_column(String(20), nullable=False)

    valor: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    minimo: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        server_default=text("0"),
    )

    limite: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True,
    )

    ativo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        index=True,
        default=True,
        server_default=text("true"),
    )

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
