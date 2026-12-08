// ============================================================
// WEBLUE - FAVORITOS (RF-FINAL02)
// ============================================================
//
// CRUD do cliente autenticado:
//   POST   /api/favoritos        (favoritar um produto)
//   GET    /api/favoritos        (listar meus favoritos)
//   GET    /api/favoritos/{id}   (detalhar)
//   PUT    /api/favoritos/{id}   (alterar a observação)
//   DELETE /api/favoritos/{id}   (remover dos favoritos)
// Dados da API são exibidos com textContent (proteção XSS).
// ============================================================

const form = document.getElementById("formFavorito");
const campoId = document.getElementById("favoritoId");
const campoProduto = document.getElementById("produto_id");
const blocoProduto = document.getElementById("blocoProduto");
const campoObservacao = document.getElementById("observacao");
const contador = document.getElementById("contadorObservacao");
const btnSalvar = document.getElementById("btnSalvar");
const btnCancelar = document.getElementById("btnCancelarEdicao");
const aviso = document.getElementById("aviso");
const pedirLogin = document.getElementById("pedirLogin");
const areaPrincipal = document.getElementById("areaPrincipal");
const linkLogin = document.getElementById("linkLogin");
const estadoLista = document.getElementById("estadoLista");
const lista = document.getElementById("lista");
const titulo = document.getElementById("tituloFormulario");

let favoritos = [];

// ------------------------------------------------------------
// AUTENTICAÇÃO E API
// ------------------------------------------------------------

function obterToken() {
    return sessionStorage.getItem("tokenWeblue");
}

function exigirLogin() {
    sessionStorage.removeItem("tokenWeblue");
    sessionStorage.setItem("redirecionarAposLogin", "/favoritos");
    pedirLogin.hidden = false;
    areaPrincipal.hidden = true;
}

linkLogin.addEventListener("click", () => {
    sessionStorage.setItem("redirecionarAposLogin", "/favoritos");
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
    campo.classList.toggle("valido", !mensagem);
    campo.classList.toggle("invalido", Boolean(mensagem));
    campo.setAttribute("aria-invalid", mensagem ? "true" : "false");
    erro.textContent = mensagem ? `✗ ${mensagem}` : "";
    return !mensagem;
}

function validarProduto() {
    if (campoId.value) return true; // o produto não muda na edição
    return marcarCampo(
        campoProduto,
        "erro-produto_id",
        campoProduto.value ? "" : "Escolha o produto que você quer guardar."
    );
}

function validarObservacao() {
    return marcarCampo(
        campoObservacao,
        "erro-observacao",
        campoObservacao.value.length > 200
            ? "A observação pode ter no máximo 200 caracteres."
            : ""
    );
}

campoProduto.addEventListener("change", validarProduto);
campoObservacao.addEventListener("input", () => {
    contador.textContent = `${campoObservacao.value.length}/200`;
    validarObservacao();
});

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

function formatarMoeda(valor) {
    return Number(valor || 0).toLocaleString("pt-BR", {
        style: "currency",
        currency: "BRL",
    });
}

function desenharLista() {
    lista.replaceChildren();

    if (favoritos.length === 0) {
        estadoLista.textContent =
            "Sua lista está vazia. Escolha um produto no formulário ao lado.";
        estadoLista.hidden = false;
        return;
    }

    estadoLista.hidden = true;

    favoritos.forEach((favorito) => {
        const item = document.createElement("article");
        item.className = "item com-imagem";

        const imagem = document.createElement("img");
        imagem.alt = favorito.produto_nome || "Produto";
        imagem.src = favorito.produto_imagem_url || "/img/produto-sem-imagem.png";
        imagem.addEventListener("error", () => {
            imagem.onerror = null;
            imagem.src = "/img/produto-sem-imagem.png";
        }, { once: true });

        const corpo = document.createElement("div");

        const nome = document.createElement("h3");
        const link = document.createElement("a");
        link.href = `/produto.html?id=${encodeURIComponent(favorito.produto_id)}`;
        link.textContent = favorito.produto_nome || "Produto";
        link.style.color = "inherit";
        nome.append(link);

        const preco = document.createElement("p");
        preco.className = "preco";
        preco.textContent = formatarMoeda(favorito.produto_preco);

        const texto = document.createElement("p");
        texto.className = "texto";
        texto.textContent = favorito.observacao || "Sem observação.";

        const botoes = document.createElement("div");
        botoes.className = "botoes";

        const editar = document.createElement("button");
        editar.type = "button";
        editar.className = "botao pequeno secundario";
        editar.textContent = "Editar observação";
        editar.addEventListener("click", () => iniciarEdicao(favorito.id));

        const remover = document.createElement("button");
        remover.type = "button";
        remover.className = "botao pequeno perigo";
        remover.textContent = "Remover";
        remover.addEventListener("click", () =>
            pedirConfirmacao(botoes, favorito.id)
        );

        botoes.append(editar, remover);
        corpo.append(nome, preco, texto, botoes);
        item.append(imagem, corpo);
        lista.append(item);
    });
}

async function carregarFavoritos() {
    estadoLista.textContent = "Carregando seus favoritos...";
    estadoLista.hidden = false;

    try {
        const dados = await chamarApi("/api/favoritos");
        favoritos = dados.favoritos || [];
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
    contador.textContent = "0/200";
    titulo.textContent = "Adicionar aos favoritos";
    btnSalvar.textContent = "Adicionar aos favoritos";
    btnCancelar.hidden = true;
    form.querySelectorAll(".valido, .invalido").forEach((campo) =>
        campo.classList.remove("valido", "invalido")
    );
    ["erro-produto_id", "erro-observacao"].forEach((id) => {
        document.getElementById(id).textContent = "";
    });
}

function iniciarEdicao(id) {
    const favorito = favoritos.find((f) => f.id === id);
    if (!favorito) return;

    esconderAviso();
    campoId.value = String(id);
    blocoProduto.hidden = true;
    titulo.textContent = `Editar favorito: ${favorito.produto_nome || "produto"}`;
    btnSalvar.textContent = "Salvar alterações";
    btnCancelar.hidden = false;
    campoObservacao.value = favorito.observacao || "";
    contador.textContent = `${campoObservacao.value.length}/200`;
    form.scrollIntoView({ behavior: "smooth", block: "start" });
}

btnCancelar.addEventListener("click", () => {
    limparFormulario();
    esconderAviso();
});

form.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    esconderAviso();

    if (![validarProduto(), validarObservacao()].every(Boolean)) {
        mostrarAviso("Corrija os campos destacados em vermelho.", "erro");
        return;
    }

    const editando = Boolean(campoId.value);
    const corpo = { observacao: campoObservacao.value.trim() || null };

    if (!editando) {
        corpo.produto_id = Number(campoProduto.value);
    }

    btnSalvar.disabled = true;
    btnSalvar.textContent = "Salvando...";

    try {
        const dados = await chamarApi(
            editando ? `/api/favoritos/${campoId.value}` : "/api/favoritos",
            { method: editando ? "PUT" : "POST", body: JSON.stringify(corpo) }
        );
        limparFormulario();
        mostrarAviso(dados.mensagem, "sucesso");
        await carregarFavoritos();
    } catch (erro) {
        mostrarAviso(erro.message, "erro");
        btnSalvar.textContent = editando ? "Salvar alterações" : "Adicionar aos favoritos";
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
    pergunta.textContent = "Remover dos favoritos?";

    const confirmar = document.createElement("button");
    confirmar.type = "button";
    confirmar.className = "botao pequeno perigo";
    confirmar.textContent = "Sim, remover";
    confirmar.addEventListener("click", () => remover(id));

    const cancelar = document.createElement("button");
    cancelar.type = "button";
    cancelar.className = "botao pequeno secundario";
    cancelar.textContent = "Cancelar";
    cancelar.addEventListener("click", desenharLista);

    botoes.append(pergunta, confirmar, cancelar);
}

async function remover(id) {
    esconderAviso();

    try {
        await chamarApi(`/api/favoritos/${id}`, { method: "DELETE" });
        if (campoId.value === String(id)) limparFormulario();
        mostrarAviso("Produto removido dos favoritos.", "sucesso");
        await carregarFavoritos();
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
    carregarFavoritos();
}

