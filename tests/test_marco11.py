"""Marco 11: a manchete recontada bate com as previsões guardadas e com os resultados já publicados."""
import json

import pytest

from triagem import config, marco11

ARQ = config.RESULTS / "marco11_manchete.json"
pytestmark = pytest.mark.skipif(not ARQ.exists(), reason="rode make marco11")


def test_mesma_populacao_refeita_das_previsoes():
    m = json.loads(ARQ.read_text())
    refeito = marco11.mesma_populacao(marco11.monitor(), marco11.limiar_v1())
    assert refeito == m["mesma_populacao_mar_out"]
    mesa = refeito["mesa"]
    # os erros automáticos são os que a mesa cria mais os do cidadão que ela repete
    assert mesa["erros_automaticos"] == mesa["erros_que_a_mesa_cria"] + mesa["erros_do_cidadao_que_a_mesa_repete"]
    assert refeito["cidadao"]["erros"] == (mesa["erros_do_cidadao_que_a_mesa_conserta"] + mesa["erros_do_cidadao_que_a_mesa_repete"]
                                           + mesa["erros_do_cidadao_na_fila_humana"])
    assert mesa["automaticos"] + mesa["fila_humana"] == refeito["pedidos"] == 1200


def test_bate_com_o_marco8_e_nao_muda_a_manchete_antiga():
    m = json.loads(ARQ.read_text())
    a8 = json.loads((config.RESULTS / "marco8_resultado.json").read_text())["acumulado_mar_out"]["original"]
    assert (m["mesma_populacao_mar_out"]["mesa"]["automaticos"], m["mesma_populacao_mar_out"]["mesa"]["erros_automaticos"]) == (a8["cobertos"], a8["erros"])
    antiga = json.loads((config.RESULTS / "manchete.json").read_text())
    assert m["manchete_antiga"]["hoje_por_1000"] == antiga["hoje_por_1000"] == 68


def test_ramos_refeitos_e_lote_no_peso_do_volume():
    m = json.loads(ARQ.read_text())
    r = marco11.ramos_da_regra(marco11.limiar_v1())
    assert r["fora_do_dev"] == m["ramos_da_regra"]["fora_do_dev"]
    assert r["fora_do_dev"]["pedidos"] == 2700
    lote, peso = m["lote_do_inss"], m["lote_no_peso_do_volume"]
    assert lote["pedidos"] == 158 and lote["solicitantes"] == 1 and lote["reencaminhados"] == 0
    assert peso["fatia_do_lote_no_volume"] > peso["fatia_do_lote_na_amostra"]
    assert peso["por_1000"]["mesa_servidor_acerta_todos"] > m["mesma_populacao_mar_out"]["mesa"]["cenarios"]["servidor_acerta_todos"]["por_1000"]


def test_aviso_no_readme_usa_os_numeros_do_json():
    m = json.loads(ARQ.read_text())["resumo"]
    topo = (config.RAIZ / "README.md").read_text().split("**Resumo:**")[0]
    assert "results/marco11_manchete.json" in topo
    c, lote, ago = m["cenarios_da_mesa_por_1000"], m["com_o_lote_no_peso_do_volume_por_1000"]["mesa"], m["so_marco_a_agosto_por_1000"]
    e, n = m["servidor_pode_errar_ate_para_empatar_com_o_cidadao"]
    for trecho in (f"{m['cidadao_por_1000']} de cada 1.000 pedidos foram reencaminhados ({m['erros_em_1200']['cidadao']} pedidos)",
                   f"em **{c['servidor_acerta_todos']}** se", f"em **{c['servidor_mantem_a_escolha_do_cidadao']}** se",
                   f"em **{c['servidor_segue_a_ia']}** se", f"errar {e} dos {n} pedidos",
                   f"({m['erros_em_1200']['ia_sem_abstencao']} pedidos)", f"p = {m['ia_sozinha_contra_o_cidadao_p']:.2f}".replace(".", ","),
                   f"em {lote[0]} ou {lote[1]} por 1.000", f"{ago['cidadao']} do cidadão; {ago['mesa'][0]} ou {ago['mesa'][1]} da mesa"):
        assert trecho in topo, trecho


def test_frase_tem_os_tres_cenarios_e_nao_chama_de_faixa():
    m = json.loads(ARQ.read_text())
    c = m["mesma_populacao_mar_out"]["mesa"]["cenarios"]
    for k in ("servidor_acerta_todos", "servidor_mantem_a_escolha_do_cidadao", "servidor_aceita_a_sugestao_da_ia"):
        assert str(round(c[k]["por_1000"])) in m["frase"]
    assert "cabe no acaso" in m["frase"] and " a 30" not in m["frase"]
    assert m["mesma_populacao_mar_out"]["ia_sozinha_contra_o_cidadao"]["p_binomial_exato"] > 0.05
