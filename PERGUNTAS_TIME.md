# Perguntas prováveis do time técnico

Quinze perguntas, cada uma com resposta de até 3 frases, o número e o arquivo de origem em `results/`. As marcadas com ★ são as que preciso explicar sem ajuda, de cabeça e no quadro.

## O resultado

**1. ★ Qual é o ganho líquido em relação à escolha do cidadão?**
Nos mesmos 1.200 pedidos de março a outubro de 2026, 53 foram reencaminhados (44 por 1.000). A mesa erra em 16 por 1.000 na parte automática, onde conserta 34 erros do cidadão e cria 17; o total depende do servidor, que não medi: 16 se ele acertar tudo, 30 se mantiver a escolha do cidadão, 53 se seguir sempre a IA. A mesa empata com o cidadão se o servidor errar 34 dos 174 pedidos que recebe (19,5%).
*Origem: `marco11_manchete.json`, `mesma_populacao_mar_out`.*

**2. ★ Se a IA sozinha não ganha do cidadão, para que ela serve?**
Sozinha, ela errou 64 contra 53 do cidadão; a diferença cabe no acaso (p = 0,34), e a régua favorece o cidadão, porque fora dos reencaminhados o rótulo é a escolha dele. O valor está em ela separar o fácil do difícil: nos 85,5% que encaminha sozinha, erra 1,85%; nos 174 pedidos que manda para uma pessoa, acertaria só 129 (74%). Sem a abstenção, eu não recomendaria ligar.
*Origem: `marco11_manchete.json`, `mesma_populacao_mar_out`; `marco8_resultado.json`.*

**3. ★ Por que a regra encaminha com confiança "média" quando o modelo estatístico concorda?**
Porque no ajuste a regra inteira cabia na meta: 4 erros em 435 pedidos (0,92%). Fora do ajuste, esse ramo errou 18 de 198 (9,1%; 6,7% sem o lote do INSS), contra 16 de 2.116 (0,76%) do ramo de confiança alta; em São Paulo foi o contrário, com os 8 erros no ramo de confiança alta. Uma regra só com confiança alta teria coberto 78,4% no federal, mas isso é conta feita depois de ver: ela precisa ser registrada antes e medida em pedidos novos.
*Origem: `marco11_manchete.json`, `ramos_da_regra`.*

**4. ★ Por que o limiar foi escolhido sem margem?**
Foi um erro de método, e é a principal lição. Escolhi a maior cobertura com erro de até 1% em 500 pedidos de ajuste; com 4 erros em 435, o intervalo de 95% já ia de 0,4% a 2,3%. O erro medido depois, 1,85%, cabe nesse intervalo: o ajuste nunca teve precisão para prometer 1%.
*Origem: `marco4.json`, `recomendacao`; `marco8_resultado.json`.*

**5. ★ Explique no quadro como sai o limiar e o que é o intervalo que você mostra.**
Cada pedido recebe uma nota com três partes, comparadas em ordem: o nível de confiança que o Sonnet declara, se o modelo estatístico concorda, e a probabilidade que o estatístico dá ao órgão escolhido. Ordeno os pedidos do mais seguro ao menos seguro e, para cada corte, conto quantos saem sozinhos e quantos desses estão errados; o limiar é o corte de maior cobertura com erro dentro da meta. O intervalo é o de Wilson, para uma proporção: com 19 erros em 1.026, o erro de 1,85% pode estar entre 1,2% e 2,9%.
*Origem: `src/triagem/marco4.py` (`curva`, `escolher_limiar`); `src/triagem/metricas.py` (`intervalo_wilson`); `marco8_resultado.json`.*

**6. Por que agora o lote do INSS conta como erro?**
São 158 pedidos quase iguais, de um só solicitante; o INSS concedeu o acesso em 156 e não reencaminhou nenhum, e a IA mandou os 5 da amostra para outro órgão. Contar como erro é a leitura conservadora: em 153 das respostas o INSS só orienta onde achar a informação na internet, então o destino certo continua discutível. Num cenário pessimista, com o peso do lote no volume (1%, contra 0,4% na amostra), a mesa fica em 21 ou 35 erros por 1.000.
*Origem: `marco11_manchete.json`, `lote_do_inss` e `lote_no_peso_do_volume`.*

**7. Quanto erra o servidor nos pedidos que sobram para ele?**
Não medi, e é o número que mais falta. São 145 de cada 1.000 pedidos, e são os difíceis: neles a IA acertaria 74%. Só um piloto em sombra mede isso, com o servidor decidindo sem ver a sugestão.
*Origem: `marco11_manchete.json`, `mesma_populacao_mar_out.mesa`.*

## As escolhas

**8. ★ Por que o Sonnet, e não o modelo clássico, o Haiku ou um modelo local?**
No teste de 2025, o Sonnet acertou 95,2%, o Haiku 90,8% e o estatístico 89,4%; o Haiku empata com o estatístico e custa mais. O Sonnet custa US$ 2,83 por 1.000 pedidos, menos de 1 centavo de dólar por pedido. Não testei modelo aberto local; a alternativa local que medi é o estatístico com a mesma regra, que em janeiro de 2026 cobriu 67% com 1,5% de erro.
*Origem: `marco3.json`, `marco2.json`, `holdout_2026_resultado.json`.*

**9. ★ O que é seu e o que é do Claude Code?**
O código foi escrito pelo Claude Code. É meu o desenho da avaliação: separar por data, congelar antes de cada teste, parar antes de cada gasto, recusar ajustar o prompt depois de ver o teste e publicar a meta que falhou. Também foi minha a decisão de rodar a banca contra o projeto e de recontar a manchete.
*Origem: README, "Como trabalhei com IA"; PROGRESSO.md.*

**10. Como sei que os números não foram escolhidos depois de vistos?**
Antes de cada teste novo, commitei o hash da amostra, o prompt e o limiar: `75ebd4c` (janeiro), `e59c188` (março a outubro) e `d305a99` (São Paulo). Os testes automáticos conferem que nada mudou depois. A ressalva: a hora é a do meu commit local; daqui para a frente, dou push no congelamento antes de rodar.
*Origem: `marco8_congelado.json`, `marco9_congelado.json`, `tests/test_marco8.py`.*

**11. O que há de errado com setembro e outubro?**
A base com texto só traz pedidos concluídos, e outubro tem 1.383 pedidos, contra 1.865 a 2.368 por mês de março a agosto. Além disso, a taxa de reencaminhados cai para 3,4% em setembro e 1,9% em outubro, contra 4% a 6% antes, e eu não sei a causa: pode ser mudança real ou registro tardio. Só com março a agosto, a conta fica em 51 por 1.000 do cidadão e 18 ou 32 da mesa.
*Origem: `marco11_manchete.json`, `outubro_incompleto`.*

## Os limites

**12. E o pedido que não é de nenhum dos 10 órgãos, ou que é de dois?**
O sistema não trata esses casos: ele só escolhe entre 10 órgãos. Nos 10 órgãos, 2,0% dos pedidos de 2025 receberam "não é de nossa competência" e ficaram fora do estudo. A saída "nenhum destes" é o primeiro item do próximo passo, e precisa de um teste próprio.
*Origem: `dor.json`, `federal_concluida_top10`; README §8.*

**13. Funciona numa prefeitura sem histórico rotulado?**
Sem nenhum exemplo, não medi. O que medi em São Paulo: com 2 exemplos por órgão no prompt, o Sonnet acertou 88,6%; o estatístico, treinado com 3.424 pedidos antigos, acertou 77,6%. A regra errou 2,05% em São Paulo, contra 0,94% no teste federal equivalente, então o limiar de uma prefeitura tem de sair de um piloto nela.
*Origem: `marco9_teste.json`, `marco9_comparacao.json`.*

**14. A confiança do modelo é estável? E os dados pessoais que vão para a API?**
A estabilidade eu não medi: cada pedido foi chamado uma vez, com a resposta em cache, e não repeti chamadas para ver se a confiança muda. Sobre dados pessoais: o texto passa por uma máscara antes de sair, e em 1.570 textos auditados ela deixou passar nome de pessoa em 7 (0,45%, limite inferior). Em produção, isso pede contrato com o fornecedor ou um modelo que rode dentro de casa.
*Origem: `pii_detector_offline.json`; README §6.*

**15. A CGU vai sugerir o órgão de destino no Fala.BR, e a Softplan publicou o "Narrow Decision Models". O que você acrescenta?**
No modelo, nada: o meu classificador é genérico. O que eu trago é uma medição: uma regra de abstenção congelada antes e acompanhada por dez meses em dados reais, em que o limiar escolhido no ponto da meta prometia 1% e deu 1,85%. O artigo diz que os limiares seletivos dele são empíricos e que alternativas com garantia dependem de dados reais; o meu resultado é um dado pequeno, de outro domínio, sobre essa mesma questão.
*Origem: `marco8_resultado.json`; fontes externas: notícia no site da CGU de 10/12/2026, "CGU inicia testes para registro de manifestações no Fala.BR pelo WhatsApp e anuncia novas funcionalidades da plataforma"; artigo arXiv 2610.25553, seção de limitações ("The selective thresholds are empirical").*

---

**Para treinar as ★ antes da Vitrine:**
- 1 e 2: desenhe a tabela do slide 8 de cabeça (44, 53, 16, 30, 53) e diga quanto o servidor pode errar (34 de 174) e diga de onde sai cada uma.
- 3 e 4: escreva a regra, os dois ramos e os dois erros (0,76% e 9,1%); diga por que 4 erros em 435 não garantem 1%.
- 5: desenhe a curva de cobertura por erro e marque o limiar; explique o intervalo com o exemplo de 19 em 1.026.
- 8: a tabela das quatro abordagens, com acerto e custo.
- 9: três decisões suas, com o que teria acontecido sem cada uma.
