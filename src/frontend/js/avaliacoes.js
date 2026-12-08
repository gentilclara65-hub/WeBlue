// ============================================================
// WEBLUE - AVALIAÇÕES DE PRODUTOS (RF-FINAL01)
// ============================================================
//
// CRUD do cliente autenticado:
//   POST   /api/avaliacoes        (avaliar um produto)
//   GET    /api/avaliacoes        (listar minhas avaliações)
//   GET    /api/avaliacoes/{id}   (detalhar)
//   PUT    /api/avaliacoes/{id}   (alterar nota e comentário)
//   DELETE /api/avaliacoes/{id}   (excluir)
// Dados da API são exibidos com textContent (proteção XSS).
// ============================================================

const form = document.getElementById("formAvaliacao");
const campoId = document.getElementById("avaliacaoId");
const campoProduto = document.getElementById("produto_id");
const blocoProduto = document.getElementById("blocoProduto");
const campoComentario = document.getElementById("comentario");
const contador = document.getElementById("contadorComentario");
const btnSalvar = document.getElementById("btnSalvar");
const btnCancelar = document.getElementById("btnCancelarEdicao");
const aviso = document.getElementById("aviso");
const pedirLogin = document.getElementById("pedirLogin");
const areaPrincipal = document.getElementById("areaPrincipal");
const linkLogin = document.getElementById("linkLogin");
const estadoLista = document.getElementById("estadoLista");
const lista = document.getElementById("lista");
const titulo = document.getElementById("tituloFormulario");

let avaliacoes = [];

// ------------------------------------------------------------
// AUTENTICAÇÃO E API
// ------------------------------------------------------------

function obterToken() {
    return sessionStorage.getItem("tokenWeblue");
}

function exigirLogin() {
    sessionStorage.removeItem("tokenWeblue");
    sessionStorage.setItem("redirecionarAposLogin", "/avaliacoes");
    pedirLogin.hidden = false;
    areaPrincipal.hidden = true;
}

linkLogin.addEventListener("click", () => {
    sessionStorage.setItem("redirecionarAposLogin", "/avaliacoes");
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
// MENSAGENS E VALIDAÇÃO VISUAL
// ------------------------------------------------------------

function mostrarAviso(texto, tipo) {
    aviso.textContent = texto;
    aviso.className = `aviso ${tipo}`;
    aviso.hidden = false;
}

function esconderAviso() {
    aviso.hidden = true;
}

function marcarCampo(campo, idErro, mensagem) {
    const erro = document.getElementById(idErro);
    if (campo) {
        campo.classList.toggle("valido", !mensagem);
        campo.classList.toggle("invalido", Boolean(mensagem));
        campo.setAttribute("aria-invalid", mensagem ? "true" : "false");
    }
    erro.textContent = mensagem ? `✗ ${mensagem}` : "";
    return !mensagem;
}

function notaSelecionada() {
    const marcada = form.querySelector('input[name="nota"]:checked');
    return marcada ? Number(marcada.value) : 0;
}

function validarProduto() {
    if (campoId.value) return true; // o produto não muda na edição
    return marcarCampo(
        campoProduto,
        "erro-produto_id",
        campoProduto.value ? "" : "Escolha o produto que você quer avaliar."
    );
}

function validarNota() {
    return marcarCampo(
        null,
        "erro-nota",
        notaSelecionada() ? "" : "Escolha uma nota de 1 a 5."
    );
}

function validarComentario() {
    return marcarCampo(
        campoComentario,
        "erro-comentario",
        campoComentario.value.length > 500
            ? "O comentário pode ter no máximo 500 caracteres."
            : ""
    );
}

campoProduto.addEventListener("change", validarProduto);
campoComentario.addEventListener("input", () => {
    contador.textContent = `${campoComentario.value.length}/500`;
    validarComentario();
});
form.querySelectorAll('input[name="nota"]').forEach((radio) =>
    radio.addEventListener("change", validarNota)
);

// ------------------------------------------------------------
// PRODUTOS (CATÁLOGO PÚBLICO)
// ------------------------------------------------------------

async function carregarProdutos() {
    try {
        const resposta = await fetch("/api/produtos/catalogo");
        if (!resposta.ok) throw new Error();
        const dados = await resposta.json();
        const produtos = Array.isArray(dados.produtos) ? dados.produtos : [];

        campoProduto.replaceChildren(new Option("Selecione um produto", ""));
        produtos.forEach((produto) => {
            campoProduto.append(new Option(produto.nome, String(produto.id)));
        });
    } catch {
        campoProduto.replaceChildren(
            new Option("Não foi possível carregar os produtos", "")
        );
    }
}

// ------------------------------------------------------------
// LISTA (READ)
// ------------------------------------------------------------

function criarEstrelas(nota) {
    return "★".repeat(nota) + "☆".repeat(5 - nota);
}

function formatarData(iso) {
    const data = new Date(iso);
    return Number.isNaN(data.getTime())
        ? ""
        : data.toLocaleDateString("pt-BR");
}

function desenharLista() {
    lista.replaceChildren();

    if (avaliacoes.length === 0) {
        estadoLista.textContent =
            "Você ainda não avaliou nenhum produto. Use o formulário ao lado.";
        estadoLista.hidden = false;
        return;
    }

    estadoLista.hidden = true;

    avaliacoes.forEach((avaliacao) => {
        const item = document.createElement("article");
        item.className = "item";

        const nome = document.createElement("h3");
        nome.textContent = avaliacao.produto_nome || "Produto";

        const estrelas = document.createElement("p");
        estrelas.className = "estrelas";
        estrelas.textContent = criarEstrelas(avaliacao.nota);
        estrelas.setAttribute("aria-label", `Nota ${avaliacao.nota} de 5`);

        const texto = document.createElement("p");
        texto.className = "texto";
        texto.textContent = avaliacao.comentario || "Sem comentário.";

        const meta = document.createElement("p");
        meta.className = "meta";
        meta.textContent = `Avaliado em ${formatarData(avaliacao.criado_em)}`;

        const botoes = document.createElement("div");
        botoes.className = "botoes";

        const editar = document.createElement("button");
        editar.type = "button";
        editar.className = "botao pequeno secundario";
        editar.textContent = "Editar";
        editar.addEventListener("click", () => iniciarEdicao(avaliacao.id));

        const excluir = document.createElement("button");
        excluir.type = "button";
        excluir.className = "botao pequeno perigo";
        excluir.textContent = "Excluir";
        excluir.addEventListener("click", () =>
            pedirConfirmacao(botoes, avaliacao.id)
        );

        botoes.append(editar, excluir);
        item.append(nome, estrelas, texto, meta, botoes);
        lista.append(item);
    });
}

async function carregarAvaliacoes() {
    estadoLista.textContent = "Carregando suas avaliações...";
    estadoLista.hidden = false;

    try {
        const dados = await chamarApi("/api/avaliacoes");
        avaliacoes = dados.avaliacoes || [];
        desenharLista();
    } catch (erro) {
        lista.replaceChildren();
        estadoLista.textContent = erro.message;
        estadoLista.hidden = false;
    }
}

// ------------------------------------------------------------
// FORMULÁRIO (CREATE / UPDATE)
// ------------------------------------------------------------

function limparFormulario() {
    form.reset();
    campoId.value = "";
    blocoProduto.hidden = false;
    contador.textContent = "0/500";
    titulo.textContent = "Avaliar um produto";
    btnSalvar.textContent = "Enviar avaliação";
    btnCancelar.hidden = true;
    form.querySelectorAll(".valido, .invalido").forEach((campo) =>
        campo.classList.remove("valido", "invalido")
    );
    ["erro-produto_id", "erro-nota", "erro-comentario"].forEach((id) => {
        document.getElementById(id).textContent = "";
    });
}

function iniciarEdicao(id) {
    const avaliacao = avaliacoes.find((a) => a.id === id);
    if (!avaliacao) return;

    esconderAviso();
    campoId.value = String(id);
    blocoProduto.hidden = true;
    titulo.textContent = `Editar avaliação: ${avaliacao.produto_nome || "produto"}`;
    btnSalvar.textContent = "Salvar alterações";
    btnCancelar.hidden = false;

    const radio = form.querySelector(`input[name="nota"][value="${avaliacao.nota}"]`);
    if (radio) radio.checked = true;
    campoComentario.value = avaliacao.comentario || "";
    contador.textContent = `${campoComentario.value.length}/500`;
    form.scrollIntoView({ behavior: "smooth", block: "start" });
}

btnCancelar.addEventListener("click", () => {
    limparFormulario();
    esconderAviso();
});

form.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    esconderAviso();

    const valido = [validarProduto(), validarNota(), validarComentario()].every(Boolean);
    if (!valido) {
        mostrarAviso("Corrija os campos destacados em vermelho.", "erro");
        return;
    }

    const editando = Boolean(campoId.value);
    const corpo = {
        nota: notaSelecionada(),
        comentario: campoComentario.value.trim() || null,
    };

    if (!editando) {
        corpo.produto_id = Number(campoProduto.value);
    }

    btnSalvar.disabled = true;
    btnSalvar.textContent = "Salvando...";

    try {
        const dados = await chamarApi(
            editando ? `/api/avaliacoes/${campoId.value}` : "/api/avaliacoes",
            { method: editando ? "PUT" : "POST", body: JSON.stringify(corpo) }
        );
        limparFormulario();
        mostrarAviso(dados.mensagem, "sucesso");
        await carregarAvaliacoes();
    } catch (erro) {
        mostrarAviso(erro.message, "erro");
        btnSalvar.textContent = editando ? "Salvar alterações" : "Enviar avaliação";
    } finally {
        btnSalvar.disabled = false;
    }
});

// ------------------------------------------------------------
// EXCLUSÃO (DELETE) COM CONFIRMAÇÃO
// ------------------------------------------------------------

function pedirConfirmacao(botoes, id) {
    botoes.replaceChildren();

    const pergunta = document.createElement("span");
    pergunta.className = "meta";
    pergunta.textContent = "Excluir esta avaliação?";

    const confirmar = document.createElement("button");
    confirmar.type = "button";
    confirmar.className = "botao pequeno perigo";
    confirmar.textContent = "Sim, excluir";
    confirmar.addEventListener("click", () => excluir(id));

    const cancelar = document.createElement("button");
    cancelar.type = "button";
    cancelar.className = "botao pequeno secundario";
    cancelar.textContent = "Cancelar";
    cancelar.addEventListener("click", desenharLista);

    botoes.append(pergunta, confirmar, cancelar);
}

async function excluir(id) {
    esconderAviso();

    try {
        await chamarApi(`/api/avaliacoes/${id}`, { method: "DELETE" });
        if (campoId.value === String(id)) limparFormulario();
        mostrarAviso("Avaliação excluída.", "sucesso");
        await carregarAvaliacoes();
    } catch (erro) {
        mostrarAviso(erro.message, "erro");
        desenharLista();
    }
}

// ------------------------------------------------------------
// INÍCIO
// ------------------------------------------------------------

if (!obterToken()) {
    exigirLogin();
} else {
    carregarProdutos();
    carregarAvaliacoes();
}
