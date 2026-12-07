from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field, field_validator


def _limpar_texto(valor: str | None) -> str | None:
    if valor is None:
        return None

    valor = " ".join(valor.split())
    return valor or None


class ValePresenteAtualizacao(BaseModel):
    """Campos que podem ser alterados depois da compra (PUT)."""

    nome_destinatario: str = Field(min_length=2, max_length=120)
    email_destinatario: EmailStr
    mensagem: str | None = Field(default=None, max_length=300)

    @field_validator("nome_destinatario")
    @classmethod
    def validar_nome(cls, valor: str) -> str:
        valor = _limpar_texto(valor) or ""

        if len(valor) < 2:
            raise ValueError("Informe o nome de quem vai receber o vale.")

        return valor

    @field_validator("email_destinatario")
    @classmethod
    def normalizar_email(cls, valor: str) -> str:
        return valor.strip().lower()

    @field_validator("mensagem")
    @classmethod
    def normalizar_mensagem(cls, valor: str | None) -> str | None:
        return _limpar_texto(valor)


class ValePresenteEntrada(ValePresenteAtualizacao):
    """Campos do formulário de compra do vale-presente (POST)."""

    valor: Decimal = Field(
        ge=Decimal("25"),
        le=Decimal("1000"),
        max_digits=10,
        decimal_places=2,
    )
    metodo_pagamento: str = Field(default="PIX")

    @field_validator("metodo_pagamento")
    @classmethod
    def validar_metodo_pagamento(cls, valor: str) -> str:
        valor = valor.strip().upper()

        if valor not in {"PIX", "CARTAO"}:
            raise ValueError(
                "O método de pagamento deve ser PIX ou CARTAO."
            )

        return valor
