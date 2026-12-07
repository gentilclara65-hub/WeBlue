// ============================================================
// WEBLUE - MEUS PEDIDOS (RF-006)
// ============================================================
//
// Lista (GET /api/pedidos/me), altera o endereço de entrega
// (PUT /api/pedidos/{id}) e cancela pedidos (DELETE /api/pedidos/{id}).
// Todos os dados vindos da API são exibidos com textContent (XSS).
// ============================================================

const listaPedidos = document.getElementById("listaPedidos");
const mensagemPedidos = document.getElementById("mensagemPedidos");
const avisoPedidos = document.getElementById("avisoPedidos");
const painelPedidos = document.getElementById("painelPedidos");

const NOMES_STATUS = {
    PENDENTE: "Pendente",
    PAGO: "Pago",
    EM_SEPARACAO: "Em separação",
    ENVIADO: "Enviado",
    ENTREGUE: "Entregue",
    CANCELADO: "Cancelado",
};

function formatarPreco(valor) {
    return new Intl.NumberFormat("pt-BR", {
        style: "currency",
        currency: "BRL",
    }).format(Number(valor || 0));
}

function obterToken() {
    return sessionStorage.getItem("tokenWeblue");
}

function irParaLogin() {
    sessionStorage.removeItem("tokenWeblue");
    sessionStorage.setItem("redirecionarAposLogin", "/pedidos");
    window.location.href = "/login";
}

function mostrarAviso(texto, tipo) {
    avisoPedidos.textContent = texto;
    avisoPedidos.className = `aviso ${tipo}`;
    avisoPedidos.hidden = false;
}

function esconderAviso() {
    avisoPedidos.hidden = true;
    avisoPedidos.textContent = "";
}

async function chamarApi(url, opcoes = {}) {
    const token = obterToken();

    if (!token) {
        irParaLogin();
        throw new Error("Sessão expirada.");
    }

    const resposta = await fetch(url, {
        ...opcoes,
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
            ...(opcoes.headers || {}),
        },
    });

    if (resposta.status === 401) {
        irParaLogin();
        throw new Error("Sessão expirada. Faça login novamente.");
    }

    if (resposta.status === 204) {
        return null;
    }

    const dados = await resposta.json().catch(() => ({}));

    if (!resposta.ok) {
        throw new Error(traduzirErro(dados));
    }

    return dados;
}

function traduzirErro(dados) {
    if (typeof dados.detail === "string") {
        return dados.detail;
    }

    if (Array.isArray(dados.detail) && dados.detail.length) {
        return "Confira os dados informados. O endereço precisa ter pelo menos 5 caracteres.";
    }

    return "Não foi possível concluir a operação. Tente novamente.";
}

// ------------------------------------------------------------
// VALIDAÇÃO VISUAL DO ENDEREÇO
// ------------------------------------------------------------

function validarEndereco(input, erro) {
    const valor = input.value.trim().replace(/\s+/g, " ");
    let mensagem = "";

    if (!valor) {
        mensagem = "Informe o endereço de entrega.";
    } else if (valor.length < 5) {
        mensagem = "O endereço precisa ter pelo menos 5 caracteres.";
    } else if (valor.length > 250) {
        mensagem = "O endereço pode ter no máximo 250 caracteres.";
    }

    input.classList.toggle("valido", !mensagem);
    input.classList.toggle("invalido", Boolean(mensagem));
    input.setAttribute("aria-invalid", mensagem ? "true" : "false");
    erro.textContent = mensagem;

    return !mensagem;
}

// ------------------------------------------------------------
// RENDERIZAÇÃO
// ------------------------------------------------------------

function criarFormularioEndereco(pedido, artigo) {
    const form = document.createElement("form");
    form.className = "form-endereco";
    form.noValidate = true;

    const idCampo = `endereco-${pedido.id}`;

    const label = document.createElement("label");
    label.htmlFor = idCampo;
    label.textContent = "Novo endereço de entrega";

    const input = document.createElement("input");
    input.id = idCampo;
    input.name = "endereco";
    input.type = "text";
    input.maxLength = 250;
    input.required = true;
    input.value = pedido.endereco || "";
    input.autocomplete = "street-address";

    const erro = document.createElement("p");
    erro.className = "erro-campo";
    erro.id = `${idCampo}-erro`;
    input.setAttribute("aria-describedby", erro.id);

    input.addEventListener("input", () => validarEndereco(input, erro));

    const acoes = document.createElement("div");
    acoes.className = "acoes";

    const salvar = document.createElement("button");
    salvar.type = "submit";
    salvar.className = "botao";
    salvar.textContent = "Salvar endereço";

    const cancelar = document.createElement("button");
    cancelar.type = "button";
    cancelar.className = "botao secundario";
    cancelar.textContent = "Desistir";
    cancelar.addEventListener("click", () => form.remove());

    acoes.append(salvar, cancelar);
    form.append(label, input, erro, acoes);

    form.addEventListener("submit", async (evento) => {
        evento.preventDefault();
        esconderAviso();

        if (!validarEndereco(input, erro)) {
            input.focus();
            return;
        }

        salvar.disabled = true;
        salvar.textContent = "Salvando...";

        try {
            const dados = await chamarApi(`/api/pedidos/${pedido.id}`, {
                method: "PUT",
                body: JSON.stringify({ endereco: input.value }),
            });

            artigo.replaceWith(renderPedido(dados.pedido));
            mostrarAviso(`Endereço do pedido #${pedido.id} atualizado com sucesso!`, "sucesso");
        } catch (falha) {
            mostrarAviso(falha.message, "erro");
            salvar.disabled = false;
            salvar.textContent = "Salvar endereço";
        }
    });

    return form;
}

async function cancelarPedido(pedido, botao) {
    const confirmou = window.confirm(
        `Deseja cancelar o pedido #${pedido.id}? Os produtos voltam ao estoque e o pedido será excluído.`
    );

    if (!confirmou) {
        return;
    }

    esconderAviso();
    botao.disabled = true;
    botao.textContent = "Cancelando...";

    try {
        await chamarApi(`/api/pedidos/${pedido.id}`, { method: "DELETE" });
        mostrarAviso(`Pedido #${pedido.id} cancelado com sucesso.`, "sucesso");
        await buscarPedidos();
    } catch (falha) {
        mostrarAviso(falha.message, "erro");
        botao.disabled = false;
        botao.textContent = "Cancelar pedido";
    }
}

function renderPedido(pedido) {
    const artigo = document.createElement("article");
    artigo.className = "pedido";

    const cabecalho = document.createElement("div");
    cabecalho.className = "pedido-header";

    const identificador = document.createElement("strong");
    identificador.textContent = `Pedido #${pedido.id}`;

    const status = document.createElement("span");
    status.className = "badge";
    status.textContent = NOMES_STATUS[pedido.status] || pedido.status || "Indefinido";
    cabecalho.append(identificador, status);

    const data = document.createElement("p");
    data.textContent = `Data: ${pedido.criado_em ? new Date(pedido.criado_em).toLocaleString("pt-BR") : "-"}`;

    const endereco = document.createElement("p");
    endereco.textContent = `Entrega: ${pedido.endereco || "endereço não informado"}`;

    const total = document.createElement("p");
    total.append(document.createTextNode("Total: "));
    const precoTotal = document.createElement("strong");
    precoTotal.textContent = formatarPreco(pedido.valor_total);
    total.appendChild(precoTotal);

    if (pedido.cupom_codigo) {
        total.append(document.createTextNode(` (cupom ${pedido.cupom_codigo}: -${formatarPreco(pedido.valor_desconto)})`));
    }

    const listaItens = document.createElement("ul");
    const itens = Array.isArray(pedido.itens) ? pedido.itens : [];
    if (!itens.length) {
        const itemVazio = document.createElement("li");
        itemVazio.textContent = "Sem itens registrados.";
        listaItens.appendChild(itemVazio);
    } else {
        itens.forEach((item) => {
            const linha = document.createElement("li");
            linha.textContent = `${item.quantidade}x ${item.nome || "Produto"} — ${formatarPreco(item.subtotal)}`;
            listaItens.appendChild(linha);
        });
    }

    artigo.append(cabecalho, data, endereco, total, listaItens);

    if (pedido.pode_alterar) {
        const acoes = document.createElement("div");
        acoes.className = "acoes";

        const editar = document.createElement("button");
        editar.type = "button";
        editar.className = "botao secundario";
        editar.textContent = "Editar endereço";
        editar.addEventListener("click", () => {
            if (artigo.querySelector(".form-endereco")) {
                return;
            }
            const form = criarFormularioEndereco(pedido, artigo);
            artigo.appendChild(form);
            form.querySelector("input").focus();
        });

        const cancelar = document.createElement("button");
        cancelar.type = "button";
        cancelar.className = "botao perigo";
        cancelar.textContent = "Cancelar pedido";
        cancelar.addEventListener("click", () => cancelarPedido(pedido, cancelar));

        acoes.append(editar, cancelar);
        artigo.appendChild(acoes);
    }

    return artigo;
}

// ------------------------------------------------------------
// CARREGAMENTO
// ------------------------------------------------------------

async function buscarPedidos() {
    if (!obterToken()) {
        irParaLogin();
        return;
    }

    painelPedidos.setAttribute("aria-busy", "true");
    mensagemPedidos.textContent = "Carregando pedidos...";

    try {
        const dados = await chamarApi("/api/pedidos/me");
        const pedidos = Array.isArray(dados.pedidos) ? dados.pedidos : [];

        if (!pedidos.length) {
            listaPedidos.replaceChildren();
            mensagemPedidos.textContent = "Sua conta ainda não possui pedidos.";
            return;
        }

        mensagemPedidos.textContent = "";
        const fragmento = document.createDocumentFragment();
        pedidos.forEach((pedido) => fragmento.appendChild(renderPedido(pedido)));
        listaPedidos.replaceChildren(fragmento);
    } catch (erro) {
        console.error("Erro ao buscar pedidos.", erro);
        listaPedidos.replaceChildren();
        mensagemPedidos.textContent = "";
        mostrarAviso(erro.message || "Erro ao buscar pedidos.", "erro");
    } finally {
        painelPedidos.setAttribute("aria-busy", "false");
    }
}

buscarPedidos();
