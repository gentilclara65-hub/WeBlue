import re
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


PADRAO_CODIGO = re.compile(r"^[A-Z0-9]{3,40}$")


class ItemCupomRequest(BaseModel):
    produto_id: int = Field(gt=0)
    quantidade: int = Field(gt=0)


class ValidarCupomRequest(BaseModel):
    codigo: str = Field(min_length=1, max_length=40)
    itens: list[ItemCupomRequest] = Field(min_length=1)


class CupomEntrada(BaseModel):
    """Campos do formulário de cupom (POST e PUT /api/cupons)."""

    codigo: str = Field(min_length=3, max_length=40)
    tipo: Literal["percentual", "fixo"]
    valor: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    minimo: Decimal = Field(
        default=Decimal("0"),
        ge=0,
        max_digits=10,
        decimal_places=2,
    )
    limite: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    ativo: bool = True

    @field_validator("codigo")
    @classmethod
    def normalizar_codigo(cls, valor: str) -> str:
        valor = valor.strip().upper()

        if not PADRAO_CODIGO.fullmatch(valor):
            raise ValueError(
                "O código deve ter de 3 a 40 letras ou números, "
                "sem espaços ou símbolos."
            )

        return valor

    @model_validator(mode="after")
    def validar_regras(self):
        if self.tipo == "percentual" and self.valor > 100:
            raise ValueError(
                "O desconto percentual não pode passar de 100%."
            )

        if self.tipo == "fixo":
            # O limite só faz sentido para desconto percentual.
            self.limite = None

        return self
