// ============================================================
// WEBLUE ADMIN - CUPONS DE DESCONTO (RF-007)
// ============================================================
//
// CRUD completo:
//   GET    /api/cupons?incluir_inativos=true  (listar)
//   GET    /api/cupons/{id}                   (detalhar)
//   POST   /api/cupons                        (criar)
//   PUT    /api/cupons/{id}                   (alterar)
//   DELETE /api/cupons/{id}                   (excluir)
// Dados da API são exibidos com textContent (proteção XSS).
// ============================================================

const form = document.getElementById("formCupom");
const campoId = document.getElementById("cupomId");
const campoCodigo = document.getElementById("codigo");
const campoTipo = document.getElementById("tipo");
const campoValor = document.getElementById("valor");
const campoMinimo = document.getElementById("minimo");
const campoLimite = document.getElementById("limite");
const campoAtivo = document.getElementById("ativo");
const blocoLimite = document.getElementById("campoLimite");
const tituloForm = document.getElementById("tituloForm");
const btnSalvar = document.getElementById("btnSalvar");
const btnCancelarEdicao = document.getElementById("btnCancelarEdicao");
const aviso = document.getElementById("aviso");
const estadoLista = document.getElementById("estadoLista");
const tabela = document.getElementById("tabelaCupons");
const corpoTabela = document.getElementById("corpoTabela");

// ------------------------------------------------------------
// AUTENTICAÇÃO
// ------------------------------------------------------------

function obterToken() {
    return (
        sessionStorage.getItem("tokenAdminWeblue") ||
        localStorage.getItem("tokenAdminWeblue")
    );
}

function sair() {
    sessionStorage.removeItem("tokenAdminWeblue");
    localStorage.removeItem("tokenAdminWeblue");
    window.location.href = "/admin-login";
}

if (!obterToken()) {
    window.location.href = "/admin-login";
}

document.getElementById("btnLogout").addEventListener("click", sair);

async function chamarApi(url, opcoes = {}) {
    const resposta = await fetch(url, {
        ...opcoes,
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${obterToken()}`,
        },
    });

    if (resposta.status === 401) {
        sair();
        throw new Error("Sessão expirada. Faça login novamente.");
    }

    if (resposta.status === 204) {
        return null;
    }

    const dados = await resposta.json().catch(() => ({}));

    if (!resposta.ok) {
        if (typeof dados.detail === "string") {
            throw new Error(dados.detail);
        }
        if (Array.isArray(dados.detail) && dados.detail[0]?.msg) {
            throw new Error(dados.detail[0].msg.replace(/^Value error, /, ""));
        }
        throw new Error("Não foi possível concluir a operação.");
    }

    return dados;
}

// ------------------------------------------------------------
// MENSAGENS E FORMATAÇÃO
// ------------------------------------------------------------

function mostrarAviso(texto, tipo) {
    aviso.textContent = texto;
    aviso.className = `aviso ${tipo}`;
    aviso.hidden = false;
    aviso.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function esconderAviso() {
    aviso.hidden = true;
}

function formatarMoeda(valor) {
    return Number(valor || 0).toLocaleString("pt-BR", {
        style: "currency",
        currency: "BRL",
    });
}

function descreverDesconto(cupom) {
    if (cupom.tipo === "percentual") {
        const limite = cupom.limite ? ` (máx. ${formatarMoeda(cupom.limite)})` : "";
        return `${cupom.valor}%${limite}`;
    }
    return formatarMoeda(cupom.valor);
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

function validarCodigo() {
    const valor = campoCodigo.value.trim().toUpperCase();
    let msg = "";
    if (!valor) msg = "Informe o código do cupom.";
    else if (!/^[A-Z0-9]{3,40}$/.test(valor)) msg = "Use de 3 a 40 letras ou números, sem espaços.";
    return marcarCampo(campoCodigo, msg);
}

function validarValor() {
    const valor = Number(campoValor.value);
    let msg = "";
    if (campoValor.value === "" || Number.isNaN(valor)) msg = "Informe o valor do desconto.";
    else if (valor <= 0) msg = "O desconto deve ser maior que zero.";
    else if (campoTipo.value === "percentual" && valor > 100) msg = "O percentual não pode passar de 100%.";
    return marcarCampo(campoValor, msg);
}

function validarMinimo() {
    const valor = Number(campoMinimo.value || 0);
    return marcarCampo(campoMinimo, valor < 0 || Number.isNaN(valor) ? "A compra mínima não pode ser negativa." : "");
}

function validarLimite() {
    if (campoTipo.value !== "percentual" || campoLimite.value === "") {
        return marcarCampo(campoLimite, "");
    }
    const valor = Number(campoLimite.value);
    return marcarCampo(campoLimite, valor > 0 ? "" : "O desconto máximo deve ser maior que zero.");
}

function validarFormulario() {
    const resultados = [validarCodigo(), validarValor(), validarMinimo(), validarLimite()];
    marcarCampo(campoTipo, "");
    return resultados.every(Boolean);
}

function atualizarCampoLimite() {
    blocoLimite.hidden = campoTipo.value !== "percentual";
    if (blocoLimite.hidden) campoLimite.value = "";
}

campoCodigo.addEventListener("input", validarCodigo);
campoValor.addEventListener("input", validarValor);
campoMinimo.addEventListener("input", validarMinimo);
campoLimite.addEventListener("input", validarLimite);
campoTipo.addEventListener("change", () => {
    atualizarCampoLimite();
    if (campoValor.value) validarValor();
});

// ------------------------------------------------------------
// FORMULÁRIO (CREATE / UPDATE)
// ------------------------------------------------------------

function limparFormulario() {
    form.reset();
    campoId.value = "";
    campoMinimo.value = "0";
    campoAtivo.checked = true;
    tituloForm.textContent = "Novo cupom";
    btnSalvar.textContent = "Cadastrar cupom";
    btnCancelarEdicao.hidden = true;
    form.querySelectorAll(".valido, .invalido").forEach((el) => el.classList.remove("valido", "invalido"));
    form.querySelectorAll(".erro-campo").forEach((el) => (el.textContent = ""));
    atualizarCampoLimite();
}

function lerFormulario() {
    return {
        codigo: campoCodigo.value.trim().toUpperCase(),
        tipo: campoTipo.value,
        valor: Number(campoValor.value),
        minimo: Number(campoMinimo.value || 0),
        limite: campoTipo.value === "percentual" && campoLimite.value !== "" ? Number(campoLimite.value) : null,
        ativo: campoAtivo.checked,
    };
}

async function editarCupom(id) {
    esconderAviso();
    try {
        const cupom = await chamarApi(`/api/cupons/${id}`);
        campoId.value = cupom.id;
        campoCodigo.value = cupom.codigo;
        campoTipo.value = cupom.tipo;
        campoValor.value = cupom.valor;
        campoMinimo.value = cupom.minimo;
        campoLimite.value = cupom.limite ?? "";
        campoAtivo.checked = cupom.ativo;
        atualizarCampoLimite();
        tituloForm.textContent = `Editar cupom ${cupom.codigo}`;
        btnSalvar.textContent = "Salvar alterações";
        btnCancelarEdicao.hidden = false;
        form.scrollIntoView({ behavior: "smooth" });
        campoCodigo.focus();
    } catch (erro) {
        mostrarAviso(erro.message, "erro");
    }
}

form.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    esconderAviso();

    if (!validarFormulario()) {
        mostrarAviso("Corrija os campos destacados em vermelho.", "erro");
        return;
    }

    const id = campoId.value;
    const textoOriginal = btnSalvar.textContent;
    btnSalvar.disabled = true;
    btnSalvar.textContent = "Salvando...";

    try {
        const dados = await chamarApi(id ? `/api/cupons/${id}` : "/api/cupons", {
            method: id ? "PUT" : "POST",
            body: JSON.stringify(lerFormulario()),
        });
        mostrarAviso(
            id ? `Cupom ${dados.cupom.codigo} atualizado com sucesso!` : `Cupom ${dados.cupom.codigo} cadastrado com sucesso!`,
            "sucesso"
        );
        limparFormulario();
        await carregarCupons();
    } catch (erro) {
        mostrarAviso(erro.message, "erro");
    } finally {
        btnSalvar.disabled = false;
        if (btnSalvar.textContent === "Salvando...") btnSalvar.textContent = textoOriginal;
    }
});

btnCancelarEdicao.addEventListener("click", () => {
    limparFormulario();
    esconderAviso();
});

// ------------------------------------------------------------
// DELETE
// ------------------------------------------------------------

async function excluirCupom(cupom, botao) {
    if (!window.confirm(`Excluir o cupom ${cupom.codigo}? Essa ação não pode ser desfeita.`)) {
        return;
    }

    esconderAviso();
    botao.disabled = true;
    botao.textContent = "Excluindo...";

    try {
        await chamarApi(`/api/cupons/${cupom.id}`, { method: "DELETE" });
        if (campoId.value === String(cupom.id)) limparFormulario();
        mostrarAviso(`Cupom ${cupom.codigo} excluído com sucesso.`, "sucesso");
        await carregarCupons();
    } catch (erro) {
        mostrarAviso(erro.message, "erro");
        botao.disabled = false;
        botao.textContent = "Excluir";
    }
}

// ------------------------------------------------------------
// READ (LISTA)
// ------------------------------------------------------------

function criarCelula(texto) {
    const td = document.createElement("td");
    td.textContent = texto;
    return td;
}

function criarLinha(cupom) {
    const tr = document.createElement("tr");

    const situacao = document.createElement("td");
    const etiqueta = document.createElement("span");
    etiqueta.className = `etiqueta ${cupom.ativo ? "ativo" : "inativo"}`;
    etiqueta.textContent = cupom.ativo ? "Ativo" : "Inativo";
    situacao.appendChild(etiqueta);

    const acoes = document.createElement("td");
    const caixa = document.createElement("div");
    caixa.className = "celula-acoes";

    const editar = document.createElement("button");
    editar.type = "button";
    editar.className = "botao secundario pequeno";
    editar.textContent = "Editar";
    editar.addEventListener("click", () => editarCupom(cupom.id));

    const excluir = document.createElement("button");
    excluir.type = "button";
    excluir.className = "botao perigo pequeno";
    excluir.textContent = "Excluir";
    excluir.addEventListener("click", () => excluirCupom(cupom, excluir));

    caixa.append(editar, excluir);
    acoes.appendChild(caixa);

    tr.append(
        criarCelula(cupom.codigo),
        criarCelula(descreverDesconto(cupom)),
        criarCelula(formatarMoeda(cupom.minimo)),
        situacao,
        acoes
    );
    return tr;
}

async function carregarCupons() {
    estadoLista.hidden = false;
    estadoLista.textContent = "Carregando cupons...";

    try {
        const dados = await chamarApi("/api/cupons?incluir_inativos=true");
        const cupons = dados.cupons || [];

        if (!cupons.length) {
            tabela.hidden = true;
            estadoLista.textContent = "Nenhum cupom cadastrado. Use o formulário acima para criar o primeiro.";
            return;
        }

        corpoTabela.replaceChildren(...cupons.map(criarLinha));
        tabela.hidden = false;
        estadoLista.hidden = true;
    } catch (erro) {
        tabela.hidden = true;
        estadoLista.textContent = "Não foi possível carregar os cupons.";
        mostrarAviso(erro.message, "erro");
    }
}

atualizarCampoLimite();
carregarCupons();
