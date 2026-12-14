"""Modo apresentação da Mesa (mesa/apresentacao.html) e indicadores do topo da Mesa (mesa/index.html): os números
escritos à mão batem com os resultados, os pedidos escolhidos existem entre os exemplos aprovados e nenhum texto de
pedido foi copiado para a página."""
import json
import re

from triagem import config

MESA = config.RAIZ / "mesa"
HTML = (MESA / "apresentacao.html").read_text(encoding="utf-8")
JS = (MESA / "apresentacao.js").read_text(encoding="utf-8")
M11 = json.loads((config.RESULTS / "marco11_manchete.json").read_text())["mesma_populacao_mar_out"]
M8 = json.loads((config.RESULTS / "marco8_resultado.json").read_text())


def _br(x: float, casas: int) -> str:
    return f"{x:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def _n(chave: str) -> str:
    achados = re.findall(rf'data-n="{chave}">([^<]+)<', HTML)
    assert len(achados) == 1, chave
    return achados[0]


def test_numeros_do_resultado_batem_com_os_json():
    acum = M8["acumulado_mar_out"]["original"]
    cen = M11["mesa"]["cenarios"]
    assert M11["mesa"]["automaticos"] == acum["cobertos"]
    assert _n("sem_pessoa_pct") == _br(100 * acum["cobertura"], 1) + "%"
    assert _n("automaticos") == _br(acum["cobertos"], 0)
    assert _n("cidadao_por_1000") == str(round(M11["cidadao"]["por_1000"]))
    assert _n("mesa_min_por_1000") == str(round(cen["servidor_acerta_todos"]["por_1000"]))
    assert _n("mesa_max_por_1000") == str(round(cen["servidor_mantem_a_escolha_do_cidadao"]["por_1000"]))
    assert _n("custo_por_1000") == _br(M8["custo_por_1000_usd"], 2)
    # a frase da tela 4 sobre a regra escolhida, de março a outubro
    assert f"{_br(100 * acum['cobertura'], 1)}% sem pessoa e {_br(100 * acum['erro'], 2)}% de erro" in JS


def test_indicadores_da_mesa_batem_com_a_apresentacao():
    index = (MESA / "index.html").read_text(encoding="utf-8")
    # o topo da Mesa mostra a manchete oficial: de 44 para 30, sem ninguém no circuito (sem o 16)
    for chave in ("sem_pessoa_pct", "cidadao_por_1000", "mesa_max_por_1000", "custo_por_1000"):
        achados = re.findall(rf'data-k="{chave}">([^<]+)<', index)
        assert achados == [_n(chave)], chave


def test_pedidos_escolhidos_sao_exemplos_aprovados_com_o_status_certo():
    exemplos = {e["id"]: e for e in json.loads((MESA / "dados" / "exemplos.json").read_text())["exemplos"]}
    claro = re.search(r'PEDIDO_CLARO = "(\d+)"', JS).group(1)
    incerto = re.search(r'PEDIDO_INCERTO = "(\d+)"', JS).group(1)
    assert claro == "10203458" and exemplos[claro]["sonnet"] == "PETROBRAS"
    assert exemplos[claro]["status"] == "encaminhado automaticamente"
    assert exemplos[incerto]["status"] == "aguardando servidor"
    assert exemplos[claro]["trecho"] in exemplos[claro]["texto"]


def test_nenhum_texto_de_pedido_na_pagina():
    exemplos = json.loads((MESA / "dados" / "exemplos.json").read_text())["exemplos"]
    pagina = HTML + JS + (MESA / "apresentacao.css").read_text(encoding="utf-8")
    for e in exemplos:
        for campo in ("texto", "trecho", "justificativa"):
            assert e[campo] not in pagina, (e["id"], campo)
