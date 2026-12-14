// Mesa de triagem · modo apresentação: cinco telas, uma ideia por tela.
// Textos de pedido: dados/exemplos.json (só os 29 exemplos aprovados). Curva: dados/holdout.json, com a mesma conta
// do painel (app.js: nota, cmp, curva). Os números da tela 5 estão no HTML e são conferidos em tests/test_apresentacao.py.
"use strict";

const PEDIDO_CLARO = "10203458";   // PETROBRAS, encaminhado automaticamente
const PEDIDO_INCERTO = "10312489"; // aguardando servidor: a IA e o modelo estatístico discordam
const TOTAL = 5;

const NOMES = {
  PETROBRAS: "Petróleo Brasileiro S.A.", MF: "Ministério da Fazenda", BACEN: "Banco Central do Brasil",
  MS: "Ministério da Saúde", MGI: "Ministério da Gestão e da Inovação em Serviços Públicos", MEC: "Ministério da Educação",
  INSS: "Instituto Nacional do Seguro Social", ANEEL: "Agência Nacional de Energia Elétrica",
  ANVISA: "Agência Nacional de Vigilância Sanitária", PF: "Polícia Federal",
};
const CONF = { alta: "alta", media: "média", baixa: "baixa" };

// ---------- números (mesmas funções do painel, app.js) ----------
const NIVEL = { alta: 2, media: 1, baixa: 0 };
const br = (x, casas = 1) => (Math.round(x * 10 ** casas + 1e-9) / 10 ** casas).toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });
const pct = (x, casas = 1) => br(100 * x, casas) + "%";
const pctCurto = x => pct(x, 1).replace(",0%", "%");
function wilson(k, n, z = 1.959964) {
  if (n === 0) return [0, 0];
  const p = k / n, d = 1 + z * z / n, c = (p + z * z / (2 * n)) / d, m = (z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d;
  return [Math.max(0, c - m), Math.min(1, c + m)];
}
function nota(p) { return [p.confianca in NIVEL ? NIVEL[p.confianca] : -1, p.sonnet === p.ml ? 1 : 0, p.p_ml]; }
function cmp(a, b) { for (let i = 0; i < 3; i++) { if (a[i] !== b[i]) return a[i] < b[i] ? -1 : 1; } return 0; }
const atinge = (n, limiar) => cmp(n, limiar) >= 0;
function curva(pedidos) {
  const itens = pedidos.map(p => ({ n: nota(p), ok: p.sonnet === p.rotulo })).sort((a, b) => cmp(b.n, a.n));
  const pontos = []; let acertos = 0;
  itens.forEach((it, k) => {
    acertos += it.ok;
    if (k === itens.length - 1 || cmp(itens[k + 1].n, it.n) !== 0) {
      const cob = k + 1, erros = cob - acertos;
      pontos.push({ limiar: it.n, cobertos: cob, erros, cobertura: cob / itens.length, erro: erros / cob, ic: wilson(erros, cob) });
    }
  });
  return pontos;
}

// ---------- telas de pedido ----------
const $ = id => document.getElementById(id);
const esc = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// Assunto na 1ª linha, detalhe depois; o trecho citado pela IA vai marcado (se aparecer igual no texto).
function textoComTrecho(e) {
  const marcar = s => {
    const i = e.trecho ? s.indexOf(e.trecho) : -1;
    return i < 0 ? esc(s) : esc(s.slice(0, i)) + "<mark>" + esc(e.trecho) + "</mark>" + esc(s.slice(i + e.trecho.length));
  };
  const [assunto, ...resto] = e.texto.split("\n");
  return `<span class="assunto">${marcar(assunto)}</span>${marcar(resto.join("\n"))}`;
}
const segura = (e, limiar) => e.p_ml >= limiar[2];

function telasDePedido(exemplos, limiar) {
  const a = exemplos.find(e => e.id === PEDIDO_CLARO), b = exemplos.find(e => e.id === PEDIDO_INCERTO);
  $("p1-id").textContent = a.id;
  $("p1-texto").innerHTML = textoComTrecho(a);

  $("p2-orgao").textContent = a.sonnet;
  $("p2-nome").textContent = NOMES[a.sonnet] || "";
  $("p2-conf").textContent = CONF[a.confianca];
  $("p2-ml").innerHTML = a.ml === a.sonnet
    ? `concorda: ${esc(a.ml)}<small>segurança ${br(a.p_ml, 4)} · a regra pede ${br(limiar[2], 4)} ou mais</small>`
    : `discorda: sugere ${esc(a.ml)}`;
  $("p2-decisao").textContent = a.status === "encaminhado automaticamente" ? "segue sozinho" : "vai para uma pessoa";

  $("p3-id").textContent = b.id;
  $("p3-texto").innerHTML = textoComTrecho(b);
  $("p3-ia").innerHTML = `${esc(b.sonnet)}<small>${esc(NOMES[b.sonnet] || "")} · confiança ${CONF[b.confianca]}</small>`;
  $("p3-ml").innerHTML = b.ml === b.sonnet
    ? `concorda: ${esc(b.ml)}<small>segurança ${segura(b, limiar) ? "alta" : "baixa"}</small>`
    : `discorda: sugere ${esc(b.ml)}<small>${esc(NOMES[b.ml] || "")}</small>`;
  $("p3-decisao").textContent = b.status === "aguardando servidor" ? "vai para uma pessoa" : "segue sozinho";
  $("p3-nota").textContent = b.rotulo === b.sonnet
    ? `Quem respondeu foi o ${b.rotulo}: a IA tinha razão, mas sem a concordância a regra não arrisca.`
    : `Quem respondeu de fato foi o ${b.rotulo}. Se seguisse sozinho, o pedido iria ao órgão errado.`;
}

// ---------- tela 4: onde parar ----------
function telaLimiar(h) {
  const pts = curva(h.pedidos), n = h.pedidos.length, limiar = h.limiares["1%"];
  const regra = pts.findIndex(p => p.cobertos === h.pedidos.filter(q => atinge(nota(q), limiar)).length);
  const ctl = $("p4-controle");
  ctl.max = pts.length - 1;
  ctl.value = regra;
  // Marca da regra escolhida, alinhada ao centro do botão do controle naquela posição.
  const marca = $("p4-marca"), f = regra / (pts.length - 1);
  marca.style.left = `calc(${100 * f}% + ${(0.5 - f) * 1.8}rem)`;
  $("p4-fonte").textContent = `Curva do painel: ${n} pedidos de ${h.periodo_texto}, previsões reais, regra congelada antes`;
  const atualizar = () => {
    const i = +ctl.value, p = pts[i], naRegra = i === regra;
    $("p4-cob").textContent = pct(p.cobertura);
    $("p4-cob-sub").textContent = `${p.cobertos} de ${n} seguem sozinhos · ${n - p.cobertos} vão para uma pessoa`;
    $("p4-erro").textContent = pct(p.erro, 2);
    $("p4-erro-sub").textContent = `${p.erros} erros em ${p.cobertos} · pode variar de ${pctCurto(p.ic[0])} a ${pctCurto(p.ic[1])}`;
    ctl.setAttribute("aria-valuetext", `${pct(p.cobertura)} sem pessoa, ${pct(p.erro, 2)} de erro`);
    $("p4-regra").textContent = naRegra
      ? "Regra escolhida: confiança alta; ou média com o modelo estatístico concordando e seguro. De março a outubro, nesta regra: 85,5% sem pessoa e 1,85% de erro."
      : (i < regra ? "Mais cautela: menos erro, mais pedidos para uma pessoa." : "Mais automático: menos trabalho humano, mais erro.");
  };
  ctl.addEventListener("input", atualizar);
  // Arrastou com o mouse: devolve o foco à página, para as setas voltarem a trocar de tela.
  ctl.addEventListener("pointerup", () => ctl.blur());
  $("p4-ir").addEventListener("click", () => { ctl.value = regra; atualizar(); });
  atualizar();
}

// ---------- navegação ----------
let atual = 1;
function ir(n) {
  atual = Math.min(TOTAL, Math.max(1, n));
  document.querySelectorAll(".tela").forEach(t => { t.hidden = +t.dataset.tela !== atual; });
  $("contador").textContent = `${atual} / ${TOTAL}`;
  $("anterior").disabled = atual === 1;
  $("proximo").disabled = atual === TOTAL;
  document.querySelectorAll(".progresso span").forEach((s, i) => { s.className = i + 1 < atual ? "feito" : i + 1 === atual ? "atual" : ""; });
  if (location.hash !== `#${atual}`) history.replaceState(null, "", `#${atual}`);
}
$("anterior").addEventListener("click", () => ir(atual - 1));
$("proximo").addEventListener("click", () => ir(atual + 1));
document.addEventListener("keydown", ev => {
  if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
  const noControle = ev.target.id === "p4-controle";
  if ((ev.key === "ArrowRight" && !noControle) || ev.key === "PageDown" || (ev.key === " " && ev.target.tagName !== "BUTTON")) { ev.preventDefault(); ir(atual + 1); }
  else if ((ev.key === "ArrowLeft" && !noControle) || ev.key === "PageUp") { ev.preventDefault(); ir(atual - 1); }
  else if (ev.key === "Home") ir(1);
  else if (ev.key === "End") ir(TOTAL);
});
window.addEventListener("hashchange", () => ir(parseInt(location.hash.slice(1), 10) || 1));

(async function iniciar() {
  ir(parseInt(location.hash.slice(1), 10) || 1);
  const [h, ex] = await Promise.all([fetch("dados/holdout.json").then(r => r.json()), fetch("dados/exemplos.json").then(r => r.json())]);
  telasDePedido(ex.exemplos, h.limiares["1%"]);
  telaLimiar(h);
  document.body.dataset.pronto = "1";
})();
