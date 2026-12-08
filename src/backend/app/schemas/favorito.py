from pydantic import BaseModel, Field, field_validator


def _limpar_texto(valor: str | None) -> str | None:
    if valor is None:
        return None

    valor = " ".join(valor.split())
    return valor or None


class FavoritoAtualizacao(BaseModel):
    """Campo que o cliente pode alterar em um favorito (PUT)."""

    observacao: str | None = Field(default=None, max_length=200)

    @field_validator("observacao")
    @classmethod
    def normalizar_observacao(cls, valor: str | None) -> str | None:
        return _limpar_texto(valor)


class FavoritoEntrada(FavoritoAtualizacao):
    """Campos do formulário de favoritos (POST)."""

    produto_id: int = Field(ge=1)
