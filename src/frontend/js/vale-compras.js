// ============================================================
// WEBLUE - VALE-PRESENTE (RF-008)
// ============================================================
//
// CRUD do cliente autenticado:
//   POST   /api/vales-presente        (comprar)
//   GET    /api/vales-presente        (listar meus vales)
//   GET    /api/vales-presente/{id}   (detalhar)
//   PUT    /api/vales-presente/{id}   (alterar destinatário/mensagem)
//   DELETE /api/vales-presente/{id}   (cancelar vale não utilizado)
// Dados da API são exibidos com textContent (proteção XSS).
// ============================================================

const formVale = document.getElementById("formVale");
const campoId = document.getElementById("valeId");
const campoValor = document.getElementById("valor");
const campoNome = document.getElementById("nome_destinatario");
const campoEmail = document.getElementById("email_destinatario");
const campoMensagem = document.getElementById("mensagem");
const contadorMensagem = document.getElementById("contadorMensagem");
const blocoValor = document.getElementById("blocoValor");
const blocoPagamento = document.getElementById("blocoPagamento");
const btnSalvar = document.getElementById("btnSalvarVale");
const btnCancelarEdicao = document.getElementById("btnCancelarEdicao");
const avisoVale = document.getElementById("avisoVale");
const pedirLogin = document.getElementById("pedirLogin");
const linkLogin = document.getElementById("linkLogin");
const estadoVales = document.getElementById("estadoVales");
const listaVales = document.getElementById("listaVales");
const tituloCompra = document.getElementById("tituloCompraVale");

const REGEX_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

// ------------------------------------------------------------
// AUTENTICAÇÃO E API
// ------------------------------------------------------------

function obterToken() {
    return sessionStorage.getItem("tokenWeblue");
}

function exigirLogin() {
    sessionStorage.removeItem("tokenWeblue");
    sessionStorage.setItem("redirecionarAposLogin", "/vale-compras#comprar-vale");
    pedirLogin.hidden = false;
    formVale.hidden = true;
    listaVales.replaceChildren();
    estadoVales.textContent = "Entre na sua conta para ver seus vales-presente.";
}

linkLogin.addEventListener("click", () => {
    sessionStorage.setItem("redirecionarAposLogin", "/vale-compras#comprar-vale");
});

async function chamarApi(url, opcoes = {}) {
    const resposta = await fetch(url, {
        ...opcoes,
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${obterToken()}`,
        },
    });

    if (resposta.status === 401) {
        exigirLogin();
        throw new Error("Sua sessão expirou. Entre novamente para continuar.");
    }

    if (resposta.status === 204) {
        return null;
    }

    const dados = await resposta.json().catch(() => ({}));

    if (!resposta.ok) {
        if (typeof dados.detail === "string") {
            throw new Error(dados.detail);
        }
        throw new Error("Confira os dados informados e tente novamente.");
    }

    return dados;
}

// ------------------------------------------------------------
// MENSAGENS E FORMATAÇÃO
// ------------------------------------------------------------

function mostrarAviso(texto, tipo) {
    avisoVale.textContent = texto;
    avisoVale.className = `aviso ${tipo}`;
    avisoVale.hidden = false;
}

function esconderAviso() {
    avisoVale.hidden = true;
}

function formatarMoeda(valor) {
    return Number(valor || 0).toLocaleString("pt-BR", {
        style: "currency",
        currency: "BRL",
    });
}

function formatarData(iso) {
    const [ano, mes, dia] = String(iso).split("-");
    return `${dia}/${mes}/${ano}`;
}

// ------------------------------------------------------------
// VALIDAÇÃO VISUAL
// ------------------------------------------------------------

function marcarCampo(campo, mensagem) {
    const erro = document.getElementById(`erro-${campo.id}`);
    campo.classList.toggle("valido", !mensagem);
    campo.classList.toggle("invalido", Boolean(mensagem));
    campo.setAttribute("aria-invalid", mensagem ? "true" : "false");
    if (erro) {
        erro.textContent = mensagem;
        campo.setAttribute("aria-describedby", erro.id);
    }
    return !mensagem;
}

function validarValor() {
    if (campoId.value) return true; // valor não muda na edição
    const valor = Number(campoValor.value);
    let msg = "";
    if (campoValor.value === "") msg = "Informe o valor do vale.";
    else if (Number.isNaN(valor) || valor < 25) msg = "O valor mínimo é R$ 25,00.";
    else if (valor > 1000) msg = "O valor máximo é R$ 1.000,00.";
    return marcarCampo(campoValor, msg);
}

function validarNome() {
    const valor = campoNome.value.trim();
    let msg = "";
    if (!valor) msg = "Informe o nome de quem vai receber o vale.";
    else if (valor.length < 2) msg = "O nome precisa ter pelo menos 2 letras.";
    return marcarCampo(campoNome, msg);
}

function validarEmail() {
    const valor = campoEmail.value.trim();
    let msg = "";
    if (!valor) msg = "Informe o e-mail de quem vai receber o vale.";
    else if (!REGEX_EMAIL.test(valor)) msg = "Digite um e-mail válido, como nome@exemplo.com.";
    return marcarCampo(campoEmail, msg);
}

function atualizarContador() {
    contadorMensagem.textContent = `${campoMensagem.value.length}/300`;
}

campoValor.addEventListener("input", validarValor);
campoNome.addEventListener("input", validarNome);
campoEmail.addEventListener("input", validarEmail);
campoMensagem.addEventListener("input", atualizarContador);

// ------------------------------------------------------------
// FORMULÁRIO (CREATE / UPDATE)
// ------------------------------------------------------------

function limparFormulario() {
    formVale.reset();
    campoId.value = "";
    blocoValor.hidden = false;
    blocoPagamento.hidden = false;
    btnCancelarEdicao.hidden = true;
    btnSalvar.textContent = "Comprar vale-presente";
    tituloCompra.textContent = "Comprar vale-presente";
    formVale.querySelectorAll(".valido, .invalido").forEach((el) => el.classList.remove("valido", "invalido"));
    formVale.querySelectorAll(".erro-campo").forEach((el) => (el.textContent = ""));
    atualizarContador();
}

async function editarVale(id) {
    esconderAviso();
    try {
        const vale = await chamarApi(`/api/vales-presente/${id}`);
        campoId.value = vale.id;
        campoNome.value = vale.nome_destinatario;
        campoEmail.value = vale.email_destinatario;
        campoMensagem.value = vale.mensagem || "";
        atualizarContador();
        blocoValor.hidden = true;
        blocoPagamento.hidden = true;
        btnCancelarEdicao.hidden = false;
        btnSalvar.textContent = "Salvar alterações";
        tituloCompra.textContent = `Editar vale ${vale.codigo}`;
        formVale.scrollIntoView({ behavior: "smooth" });
        campoNome.focus();
    } catch (erro) {
        mostrarAviso(erro.message, "erro");
    }
}

formVale.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    esconderAviso();

    const valido = [validarValor(), validarNome(), validarEmail()].every(Boolean);
    if (!valido) {
        mostrarAviso("Corrija os campos destacados em vermelho.", "erro");
        return;
    }

    const id = campoId.value;
    const corpo = {
        nome_destinatario: campoNome.value.trim(),
        email_destinatario: campoEmail.value.trim(),
        mensagem: campoMensagem.value.trim() || null,
    };

    if (!id) {
        corpo.valor = Number(campoValor.value);
        corpo.metodo_pagamento = formVale.querySelector("input[name=metodo_pagamento]:checked").value;
    }

    const textoOriginal = btnSalvar.textContent;
    btnSalvar.disabled = true;
    btnSalvar.textContent = id ? "Salvando..." : "Processando pagamento...";

    try {
        const dados = await chamarApi(id ? `/api/vales-presente/${id}` : "/api/vales-presente", {
            method: id ? "PUT" : "POST",
            body: JSON.stringify(corpo),
        });
        limparFormulario();
        mostrarAviso(
            id
                ? `Vale ${dados.vale.codigo} atualizado com sucesso!`
                : `Vale-presente comprado! Código: ${dados.vale.codigo}`,
            "sucesso"
        );
        await carregarVales();
    } catch (erro) {
        mostrarAviso(erro.message, "erro");
        btnSalvar.textContent = textoOriginal;
    } finally {
        btnSalvar.disabled = false;
    }
});

btnCancelarEdicao.addEventListener("click", () => {
    limparFormulario();
    esconderAviso();
});

// ------------------------------------------------------------
// DELETE
// ------------------------------------------------------------

async function cancelarVale(vale, botao) {
    const confirmou = window.confirm(
        `Cancelar o vale ${vale.codigo} de ${formatarMoeda(vale.valor)}? O valor será estornado e o vale deixará de existir.`
    );
    if (!confirmou) return;

    esconderAviso();
    botao.disabled = true;
    botao.textContent = "Cancelando...";

    try {
        await chamarApi(`/api/vales-presente/${vale.id}`, { method: "DELETE" });
        if (campoId.value === String(vale.id)) limparFormulario();
        mostrarAviso(`Vale ${vale.codigo} cancelado com sucesso.`, "sucesso");
        await carregarVales();
    } catch (erro) {
        mostrarAviso(erro.message, "erro");
        botao.disabled = false;
        botao.textContent = "Cancelar vale";
    }
}

// ------------------------------------------------------------
// READ (LISTA)
// ------------------------------------------------------------

function criarParagrafo(texto) {
    const p = document.createElement("p");
    p.textContent = texto;
    return p;
}

function criarCartaoVale(vale) {
    const artigo = document.createElement("article");
    artigo.className = "vale-item";

    const topo = document.createElement("div");
    topo.className = "vale-topo";

    const codigo = document.createElement("span");
    codigo.className = "vale-codigo";
    codigo.textContent = vale.codigo;

    const valor = document.createElement("span");
    valor.className = "vale-valor";
    valor.textContent = formatarMoeda(vale.valor);

    topo.append(codigo, valor);

    artigo.append(
        topo,
        criarParagrafo(`Para: ${vale.nome_destinatario} (${vale.email_destinatario})`),
        criarParagrafo(`Saldo: ${formatarMoeda(vale.saldo)} · Situação: ${vale.status === "ATIVO" ? "Ativo" : vale.status}`),
        criarParagrafo(`Válido até ${formatarData(vale.validade)}`)
    );

    if (vale.mensagem) {
        artigo.appendChild(criarParagrafo(`Mensagem: “${vale.mensagem}”`));
    }

    if (vale.pode_alterar) {
        const acoes = document.createElement("div");
        acoes.className = "vale-acoes";

        const editar = document.createElement("button");
        editar.type = "button";
        editar.className = "botao-pequeno";
        editar.textContent = "Editar destinatário";
        editar.addEventListener("click", () => editarVale(vale.id));

        const cancelar = document.createElement("button");
        cancelar.type = "button";
        cancelar.className = "botao-pequeno perigo";
        cancelar.textContent = "Cancelar vale";
        cancelar.addEventListener("click", () => cancelarVale(vale, cancelar));

        acoes.append(editar, cancelar);
        artigo.appendChild(acoes);
    }

    return artigo;
}

async function carregarVales() {
    if (!obterToken()) {
        exigirLogin();
        return;
    }

    estadoVales.hidden = false;
    estadoVales.textContent = "Carregando seus vales...";

    try {
        const dados = await chamarApi("/api/vales-presente");
        const vales = dados.vales || [];

        if (!vales.length) {
            listaVales.replaceChildren();
            estadoVales.textContent = "Você ainda não comprou nenhum vale-presente.";
            return;
        }

        listaVales.replaceChildren(...vales.map(criarCartaoVale));
        estadoVales.hidden = true;
    } catch (erro) {
        if (obterToken()) {
            estadoVales.textContent = "Não foi possível carregar seus vales.";
            mostrarAviso(erro.message, "erro");
        }
    }
}

atualizarContador();
carregarVales();
