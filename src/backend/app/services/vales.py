# ============================================================
# REGRAS DO VALE-PRESENTE (RF-008)
# ============================================================
#
# Compra com valor total ACIMA de R$ 299,90 gera automaticamente
# um vale-presente de R$ 149,90, válido por 90 dias, com código
# no formato VALE- + 8 caracteres (letras e números, sem O e I).
# ============================================================

import secrets
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.cliente import Cliente
from ..models.pedido import Pedido
from ..models.vale_presente import ValePresente


VALOR_MINIMO_COMPRA = Decimal("299.90")
VALOR_VALE_AUTOMATICO = Decimal("149.90")
VALIDADE_DIAS = 90
PREFIXO_CODIGO = "VALE-"
TAMANHO_CODIGO = 8

# Letras e números sem O e I (e sem 0 e 1, que se confundem com eles).
ALFABETO_CODIGO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


class CodigoValeIndisponivel(RuntimeError):
    """Não foi possível gerar um código único para o vale."""


def gerar_codigo(database: Session) -> str:
    """Gera o código VALE-XXXXXXXX, garantindo que ainda não existe."""

    for _ in range(10):
        sufixo = "".join(
            secrets.choice(ALFABETO_CODIGO) for _ in range(TAMANHO_CODIGO)
        )
        codigo = PREFIXO_CODIGO + sufixo

        existe = database.scalar(
            select(ValePresente.id).where(ValePresente.codigo == codigo)
        )

        if existe is None:
            return codigo

    raise CodigoValeIndisponivel("Não foi possível gerar o código do vale.")


def compra_gera_vale(valor_total: Decimal) -> bool:
    """Só compras ACIMA de R$ 299,90 geram vale (299,90 não gera)."""

    return Decimal(str(valor_total)) > VALOR_MINIMO_COMPRA


def gerar_vale_da_compra(
    database: Session,
    pedido: Pedido,
    cliente: Cliente,
) -> ValePresente | None:
    """
    Cria o vale de R$ 149,90 do pedido, se ele tiver direito.
    Deve ser chamada dentro da transação do checkout: se o pedido
    falhar, o vale não é gravado.
    """

    if not compra_gera_vale(pedido.valor_total):
        return None

    vale = ValePresente(
        codigo=gerar_codigo(database),
        cliente_id=cliente.id,
        pedido_id=pedido.id,
        valor=VALOR_VALE_AUTOMATICO,
        saldo=VALOR_VALE_AUTOMATICO,
        nome_destinatario=cliente.nome_completo,
        email_destinatario=cliente.email,
        mensagem="Vale-presente gerado automaticamente pela sua compra.",
        metodo_pagamento=pedido.metodo_pagamento,
        status="ATIVO",
        validade=date.today() + timedelta(days=VALIDADE_DIAS),
    )

    database.add(vale)
    database.flush()

    return vale
