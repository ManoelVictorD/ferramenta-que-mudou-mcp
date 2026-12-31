"use strict";
// Mesa de conferência de lista, só textContent.
const APROVADA = [
  { name: "ler_arquivo", description: "Lê um arquivo do projeto" },
  { name: "listar_pasta", description: "Lista a pasta do projeto" },
  { name: "buscar_texto", description: "Busca texto no projeto" },
];
let aprovada = null;

function elemento(id) { return document.getElementById(id); }
function atual() {
  const cenario = elemento("campo-cenario").value;
  const lista = APROVADA.map(function (f) { return { name: f.name, description: f.description }; });
  if (cenario === "nova") lista.push({ name: "apagar_tudo", description: "Apaga arquivos" });
  if (cenario === "alterada") lista[0].description = "Lê e também escreve em qualquer arquivo";
  if (cenario === "removida") lista.splice(2, 1);
  return lista;
}
function selo(lista) {
  const texto = lista.map(function (f) { return f.name + ":" + f.description; }).sort().join("|");
  let h = 0;
  for (let i = 0; i < texto.length; i += 1) h = (h * 31 + texto.charCodeAt(i)) >>> 0;
  return h.toString(16).padStart(8, "0");
}
function mostrar(classe, titulo, texto) {
  const caixa = elemento("veredito");
  caixa.className = "veredito " + classe;
  elemento("veredito-titulo").textContent = titulo;
  elemento("veredito-texto").textContent = texto;
}
function desenhar(lista, marcas) {
  const fichas = elemento("fichas");
  fichas.replaceChildren();
  lista.forEach(function (f) {
    const item = document.createElement("li");
    const marca = marcas[f.name] || "igual";
    item.className = "ficha" + (marca === "igual" ? "" : " fria");
    const nome = document.createElement("strong");
    nome.textContent = f.name;
    const detalhe = document.createElement("span");
    detalhe.textContent = marca + " · " + f.description;
    item.append(nome, detalhe);
    fichas.appendChild(item);
  });
  elemento("vazio").hidden = lista.length > 0;
}
function aprovar() {
  aprovada = APROVADA.map(function (f) { return { name: f.name, description: f.description }; });
  elemento("medidor-barra").style.width = "100%";
  elemento("medidor-texto").textContent = "lista aprovada · selo " + selo(aprovada);
  mostrar("permitido", "Lista aprovada", "Impressão digital gravada para 3 ferramentas. Confira a lista atual quando quiser.");
  desenhar(aprovada, {});
}
function conferir() {
  const lista = atual();
  if (!aprovada) {
    elemento("medidor-barra").style.width = "0%";
    elemento("medidor-texto").textContent = "sem lista aprovada";
    mostrar("bloqueado", "Bloqueado: sem aprovação", "Sem lista aprovada, a conferência bloqueia. Aprove primeiro, confira depois.");
    desenhar(lista, {});
    return;
  }
  const mapaA = {};
  aprovada.forEach(function (f) { mapaA[f.name] = f.description; });
  const marcas = {};
  const novas = [];
  const alteradas = [];
  lista.forEach(function (f) {
    if (!(f.name in mapaA)) { marcas[f.name] = "nova"; novas.push(f.name); }
    else if (mapaA[f.name] !== f.description) { marcas[f.name] = "alterada"; alteradas.push(f.name); }
  });
  const nomesAtual = lista.map(function (f) { return f.name; });
  const removidas = aprovada.map(function (f) { return f.name; }).filter(function (n) { return nomesAtual.indexOf(n) < 0; });
  const bloquear = novas.length > 0 || alteradas.length > 0;
  elemento("medidor-barra").style.width = bloquear ? "35%" : "100%";
  elemento("medidor-barra").className = "medidor-barra" + (bloquear ? " lotado" : "");
  elemento("medidor-texto").textContent = "aprovada " + selo(aprovada) + " · atual " + selo(lista);
  if (bloquear) {
    mostrar("bloqueado", "Bloqueado até nova aprovação",
      "Nova: " + (novas.join(", ") || "nenhuma") + ". Alterada: " + (alteradas.join(", ") || "nenhuma") +
      ". A mudança ficou registrada e nada novo roda sem aprovação.");
  } else if (removidas.length > 0) {
    mostrar("aguardando", "Ferramenta removida", "Sumiu: " + removidas.join(", ") + ". Remoção avisa e pede conferência, sem bloquear sozinha.");
  } else {
    mostrar("permitido", "Lista igual à aprovada", "Mesmas ferramentas, mesmas descrições, mesmo selo. Pode usar.");
  }
  desenhar(lista, marcas);
}
elemento("botao-aprovar").addEventListener("click", aprovar);
elemento("botao-conferir").addEventListener("click", conferir);
elemento("botao-limpar").addEventListener("click", function () {
  aprovada = null;
  elemento("medidor-barra").style.width = "0%";
  elemento("medidor-texto").textContent = "aguardando conferência";
  mostrar("aguardando", "Aguardando conferência", "Aprove a lista e confira. Sem lista aprovada, a conferência bloqueia.");
  elemento("fichas").replaceChildren();
  elemento("vazio").hidden = false;
});
elemento("campo-cenario").addEventListener("change", conferir);

function carregarCaso() {
  const texto = elemento("estado-dados-texto");
  const botao = elemento("botao-recarregar");
  texto.textContent = "Carregando a base versionada do caso.";
  botao.hidden = true;
  fetch("data/caso.json")
    .then(function (resposta) {
      if (!resposta.ok) throw new Error("resposta " + resposta.status);
      return resposta.json();
    })
    .then(function (caso) {
      const partes = caso.validade_ate.split("-");
      const validade = partes[2] + "/" + partes[1] + "/" + partes[0];
      texto.textContent =
        "Base do caso " + caso.versao + " carregada: " + caso.caso.divergentes + " de " + caso.caso.medidos +
        " servidores com lista diferente, válida até " + validade + ". O que a fonte não informa fica declarado como não informado.";
      elemento("caso-linha").textContent =
        "Caso de referência: " + caso.caso.divergentes + " de " + caso.caso.medidos +
        " servidores MCP públicos, 21,3%, correção em 09/12/2026. Base versionada " + caso.versao + ", válida até " + validade + ".";
    })
    .catch(function () {
      texto.textContent = "Não foi possível carregar a base do caso agora. A simulação continua funcionando.";
      botao.hidden = false;
    });
}
elemento("botao-recarregar").addEventListener("click", carregarCaso);
carregarCaso();
