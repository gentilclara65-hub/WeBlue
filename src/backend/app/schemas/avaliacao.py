from pydantic import BaseModel, Field, field_validator


def _limpar_texto(valor: str | None) -> str | None:
    if valor is None:
        return None

    valor = " ".join(valor.split())
    return valor or None


class AvaliacaoAtualizacao(BaseModel):
    """Campos que o cliente pode alterar depois de avaliar (PUT)."""

    nota: int = Field(ge=1, le=5)
    comentario: str | None = Field(default=None, max_length=500)

    @field_validator("comentario")
    @classmethod
    def normalizar_comentario(cls, valor: str | None) -> str | None:
        return _limpar_texto(valor)


class AvaliacaoEntrada(AvaliacaoAtualizacao):
    """Campos do formulário de avaliação (POST)."""

    produto_id: int = Field(ge=1)
