"""Marco 11: a manchete recontada, sem nenhuma chamada à API.

Uma banca rodada contra o projeto (dezembro de 2026) apontou furos na manchete do Marco 10 ("16 erros por 1.000
contra 68 reencaminhados hoje"). Este módulo refaz a conta com as previsões já guardadas e com a base da CGU,
e grava results/marco11_manchete.json. Os resultados publicados antes (manchete.json, marco8_resultado.json) não mudam.

O que ele mede:
1. a mesma população: nos 1.200 pedidos de março a outubro, quantas vezes errou o cidadão, a IA sozinha e a mesa;
2. o lote do INSS contado como erro, e com o peso que ele tem no volume (a amostra aceita só 5 pedidos por solicitante);
3. outubro: a base com texto só traz pedidos concluídos, e foi baixada no começo de novembro;
4. o erro por ramo da regra: confiança alta; ou média com o modelo estatístico concordando;
5. a régua de hoje: 2025 na base completa contra 2026 na base com texto; e São Paulo sem a SMSUB.

Nada aqui escolhe regra, limiar ou prompt: são contagens sobre respostas já pagas e já publicadas.

Uso: python -m triagem.marco11          (precisa de data/raw/filtrada_2026/, para as partes 2, 3 e 5)
"""
import json
from collections import Counter
from datetime import datetime, timezone

from triagem import config
from triagem.metricas import intervalo_wilson
from triagem.preparar import ler_jsonl

ARQ = config.RESULTS / "marco11_manchete.json"
PRED = config.RESULTS / "predicoes"
NIVEL = {"alta": 2, "media": 1, "baixa": 0, None: -1}
NOME_MES = {1: "jan", 2: "fev", 3: "mar", 4: "abr", 5: "mai", 6: "jun", 7: "jul", 8: "ago", 9: "set", 10: "out", 11: "nov"}


def limiar_v1() -> tuple:
    """O limiar congelado no Marco 4 (o mesmo que o Marco 8 aplicou)."""
    return tuple(json.loads((config.RESULTS / "marco8_regra.json").read_text())["regra_original"]["limiar"])


def _nota(r: dict, prev: str = "previsto", p: str = "p_ml_do_previsto") -> tuple:
    return (NIVEL[r["confianca"]], int(r[prev] == r["ml"]), r[p])


def monitor() -> list[dict]:
    """As 1.200 respostas de março a outubro (Marco 8), sem texto: uma linha por pedido."""
    return [{"id": r["id"], "mes": r["mes"], "rotulo": r["verdadeiro"], "nota": _nota(r), "ok": r["previsto"] == r["verdadeiro"],
             "cidadao_errou": bool(r["reencaminhado"])} for r in ler_jsonl(PRED / "v1_monitor_2026.jsonl")]


def _por_1000(k: int, n: int) -> dict:
    lo, hi = intervalo_wilson(k, n)
    return {"erros": k, "por_1000": round(1000 * k / n, 1), "ic95_por_1000": [round(1000 * lo, 1), round(1000 * hi, 1)]}


def _p_binomial_exato(a: int, b: int) -> float:
    """Teste exato dos pares em que mesa e cidadão diferem (McNemar exato): se os dois errassem igual, a chance de um
    desequilíbrio deste tamanho ou maior."""
    from scipy.stats import binomtest
    return round(float(binomtest(min(a, b), a + b, 0.5).pvalue), 4)


def mesma_populacao(linhas: list[dict], lim: tuple) -> dict:
    """Cidadão, IA sozinha e mesa, nos mesmos pedidos.

    O rótulo é o órgão que respondeu. O cidadão errou quando o pedido foi reencaminhado. É um piso: a amostra só tem pedidos com
    órgão certo conhecido, e deixa de fora os que receberam "órgão não tem competência". A mesa erra na parte automática
    quando a IA erra; o que acontece na fila humana depende do servidor, que não foi medido. Por isso há cenários:
    - o servidor acerta todos;
    - o servidor não conserta nem estraga: mantém o órgão que o cidadão escolheu;
    - o servidor aceita sempre a sugestão da IA (equivale à IA sozinha).
    """
    n = len(linhas)
    auto = [l for l in linhas if l["nota"] >= lim]
    fila = [l for l in linhas if l["nota"] < lim]
    cid = sum(l["cidadao_errou"] for l in linhas)
    ia = sum(not l["ok"] for l in linhas)
    e_auto = sum(not l["ok"] for l in auto)
    consertados = sum(l["cidadao_errou"] and l["ok"] for l in auto)
    mantidos = sum(l["cidadao_errou"] and not l["ok"] for l in auto)
    criados = sum((not l["cidadao_errou"]) and not l["ok"] for l in auto)
    cid_fila = sum(l["cidadao_errou"] for l in fila)
    ia_melhor = sum(l["cidadao_errou"] and l["ok"] for l in linhas)
    cid_melhor = sum((not l["cidadao_errou"]) and not l["ok"] for l in linhas)
    return {
        "pedidos": n,
        "cidadao": _por_1000(cid, n),
        "ia_sem_abstencao": _por_1000(ia, n),
        "ia_sozinha_contra_o_cidadao": {
            "ia_certa_cidadao_errado": ia_melhor, "ia_errada_cidadao_certo": cid_melhor,
            "p_binomial_exato": _p_binomial_exato(ia_melhor, cid_melhor),
            "nota": ("Na amostra a IA sozinha erra mais, mas a diferença cabe no acaso. O que se pode afirmar: sozinha, ela não "
                     "ganha do cidadão. A régua favorece o cidadão: fora dos reencaminhados, o rótulo é a própria escolha dele."),
        },
        "mesa": {
            "automaticos": len(auto), "fila_humana": len(fila), "leituras_humanas_por_1000": round(1000 * len(fila) / n),
            "erros_automaticos": e_auto,
            "erros_do_cidadao_que_a_mesa_conserta": consertados,
            "erros_do_cidadao_que_a_mesa_repete": mantidos,
            "erros_que_a_mesa_cria": criados,
            "erros_do_cidadao_na_fila_humana": cid_fila,
            "ia_certa_na_fila_humana": sum(l["ok"] for l in fila),
            "cenarios": {
                "servidor_acerta_todos": _por_1000(e_auto, n),
                "servidor_mantem_a_escolha_do_cidadao": _por_1000(e_auto + cid_fila, n),
                "servidor_aceita_a_sugestao_da_ia": _por_1000(ia, n),
            },
            "nota_dos_cenarios": ("São cenários, não uma faixa. O erro do servidor não foi medido. O total só fica em 30 por 1.000 "
                                  "ou menos se ele errar até o primeiro número abaixo; empata com o cidadão no segundo."),
            "erros_do_servidor_na_fila": {"para_o_total_ficar_em_ate_30_por_1000": cid_fila, "para_empatar_com_o_cidadao": cid - e_auto,
                                          "para_empatar_com_o_cidadao_fatia_da_fila": round((cid - e_auto) / len(fila), 4) if fila else None},
        },
        "pares_em_que_mesa_e_cidadao_diferem": {
            "mesa_certa_cidadao_errado": consertados, "mesa_errada_cidadao_certo": criados,
            "p_binomial_exato": _p_binomial_exato(consertados, criados),
            "nota": ("Vale só para o cenário em que o servidor mantém a escolha do cidadão. Parte dos erros criados vem do lote do "
                     "INSS (um solicitante, textos quase iguais): não são independentes, e na amostra o lote está limitado a 5 pedidos. "
                     "O teste foi escolhido depois de ver os dados."),
        },
    }


def _ramos(nome: str, itens: list[tuple], lim: tuple) -> dict:
    """Erro em cada ramo da regra. itens = (nota, acertou)."""
    alta = [ok for nota, ok in itens if nota[0] == 2]
    media = [ok for nota, ok in itens if nota[0] == 1 and nota >= lim]
    def r(ls):
        e = len(ls) - sum(ls)
        return {"encaminhados": len(ls), "erros": e, "erro": round(e / len(ls), 4) if ls else None,
                "erro_ic95": list(intervalo_wilson(e, len(ls))) if ls else None, "fatia_dos_pedidos": round(len(ls) / len(itens), 4)}
    return {"conjunto": nome, "pedidos": len(itens), "confianca_alta": r(alta), "media_com_o_estatistico_concordando": r(media)}


def ramos_da_regra(lim: tuple) -> dict:
    """A regra tem dois ramos. Aqui, o erro de cada um, em cada conjunto já medido (só previsões guardadas)."""
    from triagem import marco4
    conj = {
        "dev de 2025 (onde o limiar foi escolhido)": [(l["sonnet"][1], l["sonnet"][0] == l["verdadeiro"]) for l in marco4.carregar("dev")],
        "teste de 2025": [(l["sonnet"][1], l["sonnet"][0] == l["verdadeiro"]) for l in marco4.carregar("test")],
        "janeiro de 2026": [(_nota(r, "sonnet", "p_ml_do_sonnet"), r["sonnet"] == r["verdadeiro"]) for r in ler_jsonl(PRED / "holdout_2026.jsonl")],
        "fevereiro de 2026": [(_nota(r), r["previsto"] == r["verdadeiro"]) for r in ler_jsonl(PRED / "v1_holdout_2026_02.jsonl")],
        "março a outubro de 2026": [(_nota(r), r["previsto"] == r["verdadeiro"]) for r in ler_jsonl(PRED / "v1_monitor_2026.jsonl")],
    }
    fora = [x for k, v in conj.items() if not k.startswith("dev") for x in v]
    sp = [(_nota(r), r["previsto"] == r["verdadeiro"]) for r in ler_jsonl(PRED / "sp_teste.jsonl")]
    saida = {"por_conjunto": [_ramos(k, v, lim) for k, v in conj.items()],
             "fora_do_dev": _ramos("teste de 2025 + janeiro a outubro de 2026", fora, lim),
             "sao_paulo_teste_de_2025": _ramos("São Paulo, teste de 2025 (regra da v1 federal)", sp, lim)}
    f = saida["fora_do_dev"]
    saida["nota"] = ("Contagem feita depois de ver todos os resultados. Mostra onde a regra falhou; não é uma regra nova. "
                     "Uma regra só com confiança alta teria de ser registrada antes e medida em pedidos novos.")
    saida["so_confianca_alta_fora_do_dev_retrospectivo"] = {"cobertura": f["confianca_alta"]["fatia_dos_pedidos"], "erro": f["confianca_alta"]["erro"],
                                                           "erro_ic95": f["confianca_alta"]["erro_ic95"]}
    return saida


def sao_paulo() -> dict:
    """A dor de São Paulo com e sem a SMSUB, e a IA sozinha contra essa dor (só resultados já publicados)."""
    b = json.loads((config.RESULTS / "marco9_dor.json").read_text())["bases_anuais_2021_2024"]["2024"]
    t, sm = b["10_orgaos"], b["por_orgao"]["SMSUB"]
    enc_sm = round(sm["pedidos"] * sm["taxa"])
    n, k = t["pedidos"] - sm["pedidos"], t["encaminhamento_deferido"] - enc_sm
    c = json.loads((config.RESULTS / "marco9_comparacao.json").read_text())["sao_paulo"]
    return {
        "dor_2024_10_orgaos": {"pedidos": t["pedidos"], "encaminhados": t["encaminhamento_deferido"], "taxa": t["taxa"], "por_1000": round(1000 * t["taxa"])},
        "smsub": {"pedidos": sm["pedidos"], "encaminhados": enc_sm, "taxa": sm["taxa"]},
        "dor_2024_sem_a_smsub": {"pedidos": n, "encaminhados": k, "taxa": round(k / n, 4), "ic95": list(intervalo_wilson(k, n)), "por_1000": round(1000 * k / n)},
        "ia_sem_abstencao_teste_2025_erros_por_1000": round(1000 * (1 - c["acuracia_sonnet_teste_2025"])),
        "nota": ("A SMSUB recebe pedidos que passam de uma subprefeitura para a secretaria, e isso conta como encaminhamento. "
                 "A dor é de 2024 e o teste é de 2025: a comparação com a IA é indicativa, não é a mesma população."),
    }


# ---------- partes que leem a base da CGU (data/raw/, fora do git)

def _lote_e_volume() -> dict:
    """O lote do INSS no volume todo, o volume por mês e a régua de 2026. Só contagens; nenhum texto ou id sai daqui."""
    import pandas as pd
    from triagem import marco8, orgaos, pii
    pool, todos, _ = marco8._pool_2026()
    pool = pool.copy()
    pool["_rot"] = [orgaos.sigla(o) for o in pool["OrgaoDestinatario"]]
    pool["_reenc"] = pool["FoiReencaminhado"] == "Sim"
    datas = pd.to_datetime(todos["DataRegistro"], format="%d/%m/%Y")

    # o lote, com o mesmo critério do Marco 8 (marco8.ml_sem_lote)
    top5 = [t["termo"] for t in json.loads(marco8.ARQ_INSS.read_text())["termos_mais_frequentes_na_queda"][:5]]
    inss = pool[(pool["_rot"] == "INSS") & pool["_mes"].between(2, 10)].copy()
    inss["_lote"] = marco8._no_lote(pii.mascarar(inss["_texto"].tolist(), Counter()), top5)
    lote = inss[inss["_lote"]]
    publicado = json.loads(marco8.ARQ_ML_SEM_LOTE.read_text())
    if len(lote) != publicado["pedidos_do_lote"]:
        raise SystemExit(f"lote com {len(lote)} pedidos; o Marco 8 publicou {publicado['pedidos_do_lote']}")
    concedido = int((lote["Decisao"] == "Acesso Concedido").sum())
    orientacao = int(lote["EspecificacaoDecisao"].astype(str).str.startswith("Orientação sobre como encontrar").sum())

    por_mes = {}
    for m in range(1, 12):
        g = pool[pool["_mes"] == m]
        if len(g):
            por_mes[NOME_MES[m]] = {"pedidos": int(len(g)), "reencaminhados": int(g["_reenc"].sum()), "pct_reencaminhados": round(100 * float(g["_reenc"].mean()), 2)}
    mar_out = pool[pool["_mes"].between(3, 10)]
    jan_ago = pool[pool["_mes"].between(1, 8)]
    mar_set = pool[pool["_mes"].between(3, 9)]
    situacoes = {str(k): int(v) for k, v in todos["Situacao"].value_counts().items()} if "Situacao" in todos else None
    fatias = {k: float(v) for k, v in mar_out["_rot"].value_counts(normalize=True).items()}
    return {
        "lote": {
            "pedidos": int(len(lote)), "solicitantes": int(lote["IdSolicitante"].nunique()),
            "por_mes": {NOME_MES[int(k)]: int(v) for k, v in lote["_mes"].value_counts().sort_index().items()},
            "decisao_do_inss": {"acesso_concedido": concedido, "outras": int(len(lote)) - concedido,
                                "concedido_com_orientacao_de_onde_achar_na_internet": orientacao},
            "reencaminhados": int(lote["_reenc"].sum()),
            "previsao_do_modelo_estatistico_no_lote": publicado["previsoes_no_lote"],
        },
        "volume_mar_out": int(len(mar_out)),
        "lote_no_volume_mar_out": int(lote["_mes"].between(3, 10).sum()),
        "por_mes": por_mes,
        "ultima_data_de_registro_na_base": str(datas.max().date()),
        "situacoes_na_base_com_texto": situacoes,
        "regua_2026": {
            "jan_ago": {"pedidos": int(len(jan_ago)), "pct_reencaminhados": round(100 * float(jan_ago["_reenc"].mean()), 2)},
            "mar_set": {"pedidos": int(len(mar_set)), "pct_reencaminhados": round(100 * float(mar_set["_reenc"].mean()), 2)},
            "mar_out": {"pedidos": int(len(mar_out)), "pct_reencaminhados": round(100 * float(mar_out["_reenc"].mean()), 2)},
        },
        "fatia_de_cada_orgao_no_volume_mar_out": fatias,
    }


def _repesar(linhas: list[dict], lim: tuple, pesos: dict) -> dict:
    auto = [l for l in linhas if l["nota"] >= lim]
    den = sum(pesos[l["rotulo"]] for l in auto)
    num = sum(pesos[l["rotulo"]] for l in auto if not l["ok"])
    return {"erro": round(num / den, 4), "cobertura": round(den / sum(pesos[l["rotulo"]] for l in linhas), 4)}


def lote_no_peso_real(linhas: list[dict], lim: tuple, ids_lote: set, vol: dict) -> dict:
    """A amostra aceita no máximo 5 pedidos por solicitante: o lote tem 5 de 1.200 na amostra, mas pesa mais no volume.

    Conta: os pedidos fora do lote seguem as taxas da amostra sem o lote; os do lote entram com a fatia que têm no volume.
    Hipótese: os pedidos do lote que não caíram na amostra teriam a mesma resposta dos 5 que caíram (todos automáticos e
    errados). O modelo estatístico, rodado no volume todo, mandou os 158 para o mesmo órgão.
    """
    w = vol["lote_no_volume_mar_out"] / vol["volume_mar_out"]
    fora = [l for l in linhas if l["id"] not in ids_lote]
    dentro = [l for l in linhas if l["id"] in ids_lote]
    if not all(l["nota"] >= lim and not l["ok"] and not l["cidadao_errou"] for l in dentro):
        raise SystemExit("os pedidos do lote na amostra não são todos automáticos, errados e não reencaminhados")
    m = mesma_populacao(fora, lim)
    n = len(fora)
    taxa = lambda k: (1 - w) * k / n
    auto = taxa(m["mesa"]["erros_automaticos"]) + w
    fila_cid = taxa(m["mesa"]["erros_do_cidadao_na_fila_humana"])
    exato = {"cidadao": 1000 * taxa(m["cidadao"]["erros"]), "mesa_servidor_acerta_todos": 1000 * auto,
             "mesa_servidor_mantem_a_escolha_do_cidadao": 1000 * (auto + fila_cid), "ia_sem_abstencao": 1000 * (taxa(m["ia_sem_abstencao"]["erros"]) + w)}
    return {
        "fatia_do_lote_no_volume": round(w, 4), "fatia_do_lote_na_amostra": round(len(dentro) / len(linhas), 4),
        "por_1000": {k: round(v, 1) for k, v in exato.items()},
        "por_1000_inteiro": {k: round(v) for k, v in exato.items()},
        "hipotese": ("Cenário pessimista: os pedidos do lote fora da amostra teriam a mesma resposta dos 5 que caíram nela "
                     "(automáticos e errados). São 5 de 5, não uma medida."),
        "cenario_oposto_lote_todo_na_fila_humana_por_1000": [round(1000 * taxa(m["mesa"]["erros_automaticos"]), 1),
                                                             round(1000 * (taxa(m["mesa"]["erros_automaticos"]) + fila_cid), 1)],
        "pares_sem_o_lote": m["pares_em_que_mesa_e_cidadao_diferem"] | {"nota": "amostra sem os 5 pedidos do lote"},
        "limite": ("Corrige só este lote. O teto de 5 pedidos por solicitante por mês deixa outros pedidos repetidos fora da amostra, "
                   "e eles continuam sem peso."),
    }


def _registrar_teste(ramos: dict) -> None:
    """Todo cálculo sobre o teste de 2025 fica registrado (regra do projeto desde o Marco 2)."""
    from triagem.marco2 import REGISTRO_TESTE
    t = next(r for r in ramos["por_conjunto"] if r["conjunto"] == "teste de 2025")
    novo = {"marco": 11, "o_que": "erro por ramo da regra congelada, nas previsões guardadas do Sonnet; nenhuma escolha feita",
            "erros_por_ramo_teste": {"confianca_alta": [t["confianca_alta"]["erros"], t["confianca_alta"]["encaminhados"]],
                                     "media_com_o_estatistico_concordando": [t["media_com_o_estatistico_concordando"]["erros"],
                                                                             t["media_com_o_estatistico_concordando"]["encaminhados"]]}}
    antigos = [json.loads(x) for x in REGISTRO_TESTE.read_text().splitlines() if x.strip()]
    if any({k: v for k, v in a.items() if k != "quando"} == novo for a in antigos):
        return   # a mesma conta já está registrada; rodar de novo não repete a linha
    with open(REGISTRO_TESTE, "a", encoding="utf-8") as f:
        f.write(json.dumps(novo | {"quando": datetime.now(timezone.utc).isoformat(timespec="seconds")}, ensure_ascii=False, sort_keys=True) + "\n")


def gerar() -> dict:
    lim = limiar_v1()
    linhas = monitor()
    m8 = json.loads((config.RESULTS / "marco8_resultado.json").read_text())
    mp = mesma_populacao(linhas, lim)
    a8 = m8["acumulado_mar_out"]["original"]
    if (mp["mesa"]["automaticos"], mp["mesa"]["erros_automaticos"]) != (a8["cobertos"], a8["erros"]):
        raise SystemExit("a contagem não bate com o Marco 8")
    ids_lote = set(m8["sem_o_lote_repetido_do_inss"]["pedidos_do_lote_na_amostra"])
    vol = _lote_e_volume()
    dor = json.loads((config.RESULTS / "dor.json").read_text())["federal_concluida_top10"]
    man = json.loads((config.RESULTS / "manchete.json").read_text())

    # outubro: quanto pesa tirar o mês incompleto
    sem_out = mesma_populacao([l for l in linhas if l["mes"] != 10], lim)
    ate_ago = mesma_populacao([l for l in linhas if l["mes"] <= 8], lim)
    out = [l for l in linhas if l["mes"] == 10]
    meses_cheios = [v for k, v in vol["por_mes"].items() if k in ("mar", "abr", "mai", "jun", "jul", "ago")]
    outubro = {
        "motivo": ("A base com texto só traz pedidos concluídos, e o arquivo vai até 09/11/2026. Outubro tem menos pedidos que os "
                   "outros meses: os que ainda não tinham resposta ficaram de fora."),
        "o_que_nao_esta_explicado": ("A taxa de reencaminhados cai em setembro e em outubro. O volume menor de outubro não basta para "
                                     "explicar a queda, e setembro tem volume normal. Pode ser mudança real ou marcação tardia do "
                                     "campo. Só um download posterior decide."),
        "situacoes_na_base_com_texto": vol["situacoes_na_base_com_texto"],
        "ultima_data_de_registro_na_base": vol["ultima_data_de_registro_na_base"],
        "volume_por_mes": vol["por_mes"],
        "volume_de_marco_a_agosto": {"pedidos_por_mes_min_max": [min(v["pedidos"] for v in meses_cheios), max(v["pedidos"] for v in meses_cheios)],
                            "pct_reencaminhados_min_max": [min(v["pct_reencaminhados"] for v in meses_cheios), max(v["pct_reencaminhados"] for v in meses_cheios)]},
        "na_amostra_de_outubro": {"pedidos": len(out), "reencaminhados": sum(l["cidadao_errou"] for l in out)},
        "marco_a_setembro": {"pedidos": sem_out["pedidos"], "cidadao_por_1000": sem_out["cidadao"]["por_1000"],
                             "mesa_por_1000": [sem_out["mesa"]["cenarios"]["servidor_acerta_todos"]["por_1000"],
                                               sem_out["mesa"]["cenarios"]["servidor_mantem_a_escolha_do_cidadao"]["por_1000"]],
                             "erro_na_parte_automatica": round(sem_out["mesa"]["erros_automaticos"] / sem_out["mesa"]["automaticos"], 4),
                             "cobertura": round(sem_out["mesa"]["automaticos"] / sem_out["pedidos"], 4)},
        "so_marco_a_agosto": {"pedidos": ate_ago["pedidos"], "cidadao_por_1000": ate_ago["cidadao"]["por_1000"],
                              "mesa_por_1000": [ate_ago["mesa"]["cenarios"]["servidor_acerta_todos"]["por_1000"],
                                                ate_ago["mesa"]["cenarios"]["servidor_mantem_a_escolha_do_cidadao"]["por_1000"]],
                              "ia_sem_abstencao_por_1000": ate_ago["ia_sem_abstencao"]["por_1000"]},
    }

    # reponderação por órgão: a amostra é estratificada; aqui, cada órgão com a fatia que tem na base
    cont = Counter(l["rotulo"] for l in linhas)
    fat_vol = vol["fatia_de_cada_orgao_no_volume_mar_out"]
    pesos_vol = {o: fat_vol[o] / (cont[o] / len(linhas)) for o in cont}
    pop = {d["orgao"]: d["n_pedidos"] for d in json.loads((config.RESULTS / "dor.json").read_text())["federal_concluida_por_orgao_top10"]}
    pesos_2025 = {o: (pop[o] / sum(pop.values())) / (cont[o] / len(linhas)) for o in cont}
    sem_lote = [l for l in linhas if l["id"] not in ids_lote]
    repond = {
        "contagem_direta": {"erro": a8["erro"], "cobertura": a8["cobertura"]},
        "pela_fatia_de_cada_orgao_na_base_com_texto_mar_out_2026": _repesar(linhas, lim, pesos_vol),
        "pela_fatia_de_cada_orgao_na_base_completa_de_2025": _repesar(linhas, lim, pesos_2025),
        "pela_base_completa_de_2025_sem_os_5_pedidos_do_lote": _repesar(sem_lote, lim, pesos_2025),
        "fatia_do_inss": {"amostra": round(cont["INSS"] / len(linhas), 4), "base_com_texto_mar_out_2026": round(fat_vol["INSS"], 4),
                          "base_completa_2025": round(pop["INSS"] / sum(pop.values()), 4)},
        "nota": ("A diferença entre as duas reponderações vem dos 5 erros do lote do INSS: com a fatia que o INSS tinha na base "
                 "completa de 2025, cada um conta quase três vezes. Sem eles, a reponderação de 2025 fica abaixo da contagem direta."),
    }

    peso_real = lote_no_peso_real(linhas, lim, ids_lote, vol)
    ramos = ramos_da_regra(lim)
    lote_na_media = sum(l["nota"][0] == 1 and l["nota"] >= lim and not l["ok"] for l in linhas if l["id"] in ids_lote)
    med = ramos["fora_do_dev"]["media_com_o_estatistico_concordando"]
    ramos["media_fora_do_dev_sem_o_lote_do_inss"] = {
        "pedidos_do_lote_neste_ramo": lote_na_media, "encaminhados": med["encaminhados"] - lote_na_media, "erros": med["erros"] - lote_na_media,
        "erro": round((med["erros"] - lote_na_media) / (med["encaminhados"] - lote_na_media), 4),
        "erro_ic95": list(intervalo_wilson(med["erros"] - lote_na_media, med["encaminhados"] - lote_na_media))}
    _registrar_teste(ramos)
    c = mp["mesa"]["cenarios"]
    saida = {
        "descricao": "Marco 11: a manchete recontada na mesma população, sem chamada à API. Os resultados dos Marcos 8 a 10 ficam como estavam.",
        "gerado_em": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "regra": {"limiar": list(lim), "em_palavras": "confiança alta; ou média com o modelo estatístico concordando e segurança >= 0,8035"},
        "fontes": ["results/predicoes/v1_monitor_2026.jsonl", "results/marco8_resultado.json", "results/marco8_ml_sem_lote.json",
                   "results/marco9_dor.json", "results/dor.json", "data/raw/filtrada_2026 (base com texto da CGU, fora do git)"],
        "mesma_populacao_mar_out": mp,
        "lote_do_inss": vol["lote"] | {
            "na_amostra": len(ids_lote), "erros_automaticos_na_amostra": m8["sem_o_lote_repetido_do_inss"]["erros_automaticos_do_lote"]["original"],
            "leitura": ("Na manchete, conta como erro: é a leitura conservadora. O INSS respondeu quase todos e não reencaminhou "
                        "nenhum. A ressalva continua: quase todas as respostas só orientam onde achar a informação na internet, "
                        "e o destino certo é discutível. O número sem o lote (1,37%) deixa de ser a leitura principal."),
        },
        "lote_no_peso_do_volume": peso_real,
        "outubro_incompleto": outubro,
        "reponderacao_por_orgao": repond,
        "regua_de_hoje": {
            "base_completa_2025_10_orgaos_pct": dor["pct_reencaminhados"],
            "base_com_texto_2026_10_orgaos_pct": {k: v["pct_reencaminhados"] for k, v in vol["regua_2026"].items()},
            "amostra_mar_out_2026_pct": round(100 * mp["cidadao"]["erros"] / mp["pedidos"], 2),
            "nota": ("A manchete antiga comparava a mesa em 2026 com os reencaminhados da base completa de 2025. "
                     "A comparação certa é com os mesmos pedidos. Em 2026 a taxa é menor que a de 2025."),
        },
        "ramos_da_regra": ramos,
        "sao_paulo": sao_paulo(),
        "manchete_antiga": {"hoje_por_1000": man["hoje_por_1000"], "erros_por_1000": round(man["acumulado"]["por_1000"]["erros"]),
                            "erro_sem_o_lote": man["sem_o_lote_do_inss"]["erro"], "fonte": "results/manchete.json (Marco 10)"},
    }
    de, ate = round(c["servidor_acerta_todos"]["por_1000"]), round(c["servidor_mantem_a_escolha_do_cidadao"]["por_1000"])
    ia_1000 = round(mp["ia_sem_abstencao"]["por_1000"])
    p_ia = f"{mp['ia_sozinha_contra_o_cidadao']['p_binomial_exato']:.2f}".replace(".", ",")
    saida["frase"] = (
        f"Nos mesmos {mp['pedidos']:,}".replace(",", ".") + " pedidos de março a outubro de 2026, "
        f"{round(mp['cidadao']['por_1000'])} de cada 1.000 foram reencaminhados: o cidadão escolheu o órgão errado. "
        f"A mesa encaminha {round(1000 * mp['mesa']['automaticos'] / mp['pedidos'])} sozinha e erra em {de}. "
        f"Os outros {mp['mesa']['leituras_humanas_por_1000']} vão a um servidor, que não foi medido: se ele acertar todos, o total fica em {de}; "
        f"se mantiver a escolha do cidadão, {ate}; se seguir sempre a IA, {ia_1000}. "
        f"Sozinha, a IA errou {ia_1000} por 1.000: na amostra, mais que o cidadão, mas a diferença cabe no acaso (p = {p_ia}).")
    pr, fd, sp = peso_real["por_1000_inteiro"], ramos["fora_do_dev"], saida["sao_paulo"]
    saida["resumo"] = {
        "cidadao_por_1000": round(mp["cidadao"]["por_1000"]), "mesa_por_1000": [de, ate],
        "leituras_humanas_por_1000": mp["mesa"]["leituras_humanas_por_1000"],
        "erros_em_1200": {"cidadao": mp["cidadao"]["erros"], "ia_sem_abstencao": mp["ia_sem_abstencao"]["erros"],
                          "mesa_parte_automatica": mp["mesa"]["erros_automaticos"]},
        "na_parte_automatica": {"conserta": mp["mesa"]["erros_do_cidadao_que_a_mesa_conserta"], "cria": mp["mesa"]["erros_que_a_mesa_cria"]},
        "cenarios_da_mesa_por_1000": {"servidor_acerta_todos": de, "servidor_mantem_a_escolha_do_cidadao": ate, "servidor_segue_a_ia": ia_1000},
        "ia_sozinha_contra_o_cidadao_p": mp["ia_sozinha_contra_o_cidadao"]["p_binomial_exato"],
        "servidor_pode_errar_ate_para_empatar_com_o_cidadao": [mp["mesa"]["erros_do_servidor_na_fila"]["para_empatar_com_o_cidadao"], mp["mesa"]["fila_humana"]],
        "com_o_lote_no_peso_do_volume_por_1000": {"cidadao": pr["cidadao"], "mesa": [pr["mesa_servidor_acerta_todos"],
                                                                                    pr["mesa_servidor_mantem_a_escolha_do_cidadao"]]},
        "so_marco_a_agosto_por_1000": {"cidadao": round(outubro["so_marco_a_agosto"]["cidadao_por_1000"]),
                                       "mesa": [round(x) for x in outubro["so_marco_a_agosto"]["mesa_por_1000"]]},
        "erro_por_ramo_sao_paulo": {"confianca_alta": ramos["sao_paulo_teste_de_2025"]["confianca_alta"]["erro"],
                                    "media_com_o_estatistico_concordando": ramos["sao_paulo_teste_de_2025"]["media_com_o_estatistico_concordando"]["erro"]},
        "erro_por_ramo_fora_do_dev": {"confianca_alta": fd["confianca_alta"]["erro"],
                                      "media_com_o_estatistico_concordando": fd["media_com_o_estatistico_concordando"]["erro"]},
        "outubro": {"pedidos": vol["por_mes"]["out"]["pedidos"], "pct_reencaminhados": vol["por_mes"]["out"]["pct_reencaminhados"]},
        "sao_paulo_dor_por_1000": {"com_a_smsub": sp["dor_2024_10_orgaos"]["por_1000"], "sem_a_smsub": sp["dor_2024_sem_a_smsub"]["por_1000"]},
    }
    ARQ.write_text(json.dumps(saida, ensure_ascii=False, indent=1) + "\n")
    print(saida["frase"])
    print(json.dumps({k: saida[k] for k in ("lote_no_peso_do_volume", "reponderacao_por_orgao", "regua_de_hoje")}, ensure_ascii=False, indent=1))
    return saida


if __name__ == "__main__":
    gerar()
