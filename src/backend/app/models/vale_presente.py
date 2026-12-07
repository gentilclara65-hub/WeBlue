# ============================================================
# MODELO VALE-PRESENTE (RF-008)
# ============================================================

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    text,
)
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


STATUS_VALE = ("ATIVO", "USADO", "EXPIRADO")


class ValePresente(Base):
    """Vale-presente comprado por um cliente para presentear alguém."""

    __tablename__ = "vales_presente"

    __table_args__ = (
        CheckConstraint(
            "valor >= 25 AND valor <= 1000",
            name="ck_vales_presente_valor",
        ),
        CheckConstraint(
            "saldo >= 0 AND saldo <= valor",
            name="ck_vales_presente_saldo",
        ),
        CheckConstraint(
            "status IN ('ATIVO', 'USADO', 'EXPIRADO')",
            name="ck_vales_presente_status",
        ),
    )

    id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True).with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )

    codigo: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        unique=True,
    )

    cliente_id: Mapped[int] = mapped_column(
        BIGINT(unsigned=True),
        ForeignKey("clientes.id"),
        nullable=False,
        index=True,
    )

    # Pedido que gerou o vale automaticamente (RF-008). Vazio nos
    # vales comprados avulso pelo cliente.
    pedido_id: Mapped[int | None] = mapped_column(
        BIGINT(unsigned=True).with_variant(Integer, "sqlite"),
        ForeignKey("pedidos.id"),
        nullable=True,
        index=True,
    )

    valor: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    saldo: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    nome_destinatario: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    email_destinatario: Mapped[str] = mapped_column(
        String(254),
        nullable=False,
    )

    mensagem: Mapped[str | None] = mapped_column(
        String(300),
        nullable=True,
    )

    metodo_pagamento: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="ATIVO",
        server_default=text("'ATIVO'"),
    )

    validade: Mapped[date] = mapped_column(Date, nullable=False)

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
