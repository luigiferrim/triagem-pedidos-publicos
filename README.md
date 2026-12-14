# Triagem de pedidos públicos: regras, ML clássico e IA

Dá para encaminhar pedidos de cidadãos ao órgão certo de forma automática e segura? Quanto da fila dá para automatizar sem aumentar o erro? Este projeto compara quatro abordagens no mesmo teste e decide onde a IA entra e onde uma pessoa decide.

**Veja funcionando: [mesa-triagem.vercel.app](https://mesa-triagem.vercel.app/)** (a Mesa de Triagem, com 29 pedidos de exemplo e o painel).

Para um diretor: [DECISAO.md](DECISAO.md) (uma página). Para quem não é da área técnica: [COMO_FUNCIONA.md](COMO_FUNCIONA.md). Perguntas de avaliador: [PERGUNTAS.md](PERGUNTAS.md). Gráficos: [relatório](https://mesa-triagem.vercel.app/relatorio.html). Diário do trabalho: [PROGRESSO.md](PROGRESSO.md).

> **Aviso (Marco 11, 14/12/2026): a manchete foi recontada.**
> Rodei uma banca contra o próprio projeto. Ela mostrou que a manchete antiga ("16 erros por 1.000, contra 68 reencaminhados hoje") comparava populações diferentes. Nos mesmos 1.200 pedidos de março a outubro de 2026:
> - **o cidadão:** 44 de cada 1.000 pedidos foram reencaminhados (53 pedidos), porque ele escolheu o órgão errado;
> - **a mesa:** encaminha 855 de cada 1.000 sozinha e erra em 16. Os outros 145 vão a um servidor, e o erro dele não foi medido. São três cenários, não uma faixa: o total fica em **16** se o servidor acertar todos, em **30** se ele mantiver o órgão que o cidadão escolheu, e em **53** se ele seguir sempre a IA. A mesa empata com o cidadão se o servidor errar 34 dos 174 pedidos que recebe;
> - **a IA sozinha, sem a regra de abstenção,** errou 53 de cada 1.000 (64 pedidos). Na amostra é mais que o cidadão, mas a diferença cabe no acaso (p = 0,34). O que dá para afirmar: sozinha, a IA não ganha do cidadão. O valor está na abstenção.
>
> Ressalvas que também mudam:
> - **O lote do INSS conta como erro**, que é a leitura conservadora. Num cenário pessimista, com o peso que o lote tem no volume, a mesa fica em 21 ou 35 por 1.000.
> - **Setembro e outubro têm menos reencaminhados na base**, e não sei a causa. Outubro também tem menos pedidos, porque a base só traz os concluídos. Só com março a agosto: 51 do cidadão; 18 ou 32 da mesa.
> - **A regra tem um ramo fraco.** Fora do dev, o ramo "confiança média" errou 9,1%, contra 0,76% do ramo "confiança alta". Em São Paulo foi o contrário: os 8 erros vieram com confiança alta.
>
> Números e método: [`results/marco11_manchete.json`](results/marco11_manchete.json) (`python -m triagem.marco11`, sem chamada à API). A manchete oficial é o cenário em que o incerto fica com o órgão que o cidadão escolheu, sem ninguém no circuito: **de 44 para 30 por 1.000, 32% a menos**. O resumo, o §1 e o §5 já usam essa conta; a manchete antiga ("16 contra 68") fica só como histórico.

**Resumo:**
- A recomendação é o Claude Sonnet encaminhando sozinho os pedidos claros e passando os incertos para uma pessoa.
- **De março a outubro de 2026** (1.200 pedidos novos, regra congelada antes; §4c), a mesa encaminhou **85,5% sem pessoa** e errou **1,85%** na parte automática (pode variar de 1,2% a 2,9%). Nos mesmos pedidos (§5):
  - o cidadão escolheu o órgão errado em **44 de cada 1.000**; a IA sozinha, sem a regra de abstenção, errou em 53;
  - **a mesa sem ninguém no circuito errou em 30, 32% a menos que o cidadão.** Nesse caso, o pedido incerto segue para o órgão que o cidadão escolheu;
  - com um servidor revisando os incertos, o total fica de 16 a 53, conforme o erro dele, que não foi medido.
  - Sem um lote de 158 pedidos quase iguais de um só solicitante, que a IA mandou a um órgão defensável, o erro fica em 1,37%.
- **A meta de 1% não foi atingida, e recalibrar não resolveu.** Uma regra recalibrada com janeiro e fevereiro errou 1,78%. O honesto é prometer um erro entre 1% e 2%, que oscila de mês a mês.
- **Histórico:** em janeiro e fevereiro de 2026 somados (1.000 pedidos), foram 86,1% sem pessoa e 1,28% de erro (janeiro 0,69%, fevereiro 1,87%).
- Uma versão com consulta à estrutura oficial do governo não melhorou o resultado (§4b).
- **Numa prefeitura (São Paulo, §4d):**
  - hoje, 123 de cada 1.000 pedidos trocam de órgão, quase o dobro do federal;
  - a mesma IA acertou 88,6% sem abstenção;
  - a regra principal, com limiar escolhido num dev pequeno (2 erros em 220), encaminhou 67,7% sem pessoa, com **2,37% de erro**: 16 erros por 1.000. O limiar é instável;
  - a regra da v1 federal, registrada antes como comparação, encaminhou 78,2%, com os mesmos 8 erros (2,05%);
  - no teste federal equivalente, a v1 errou 0,94%.

## 1. A dor

Em 2025, **8,52% dos pedidos de acesso à informação federais chegaram ao órgão errado**: 11.111 de 130.407.
- 6,58% foram reencaminhados a outro órgão.
- 2,23% receberam "não é de nossa competência".

O reencaminhado leva **4 dias a mais**: a mediana do prazo foi de 17 dias, contra 13 dos que chegaram certo. Todos os reencaminhados tiveram o prazo prorrogado.

Fonte: base pública do Fala.BR (CGU). Os números saem de `make dor` (`results/dor.json`).

**Régua usada na decisão (§5).** O sistema só escolhe entre os 10 órgãos estudados. Nesses 10 órgãos, 6,84% dos pedidos de 2025 foram reencaminhados: 68 por 1.000. Essa é a dor de 2025, não a régua da mesa. A comparação com a mesa usa os mesmos 1.200 pedidos de março a outubro de 2026, em que o cidadão errou o órgão em 44 de cada 1.000 (Marco 11). Os 8,52% acima valem para todos os órgãos federais e incluem os "sem competência".

**Numa prefeitura, a dor é quase o dobro.** Na Prefeitura de São Paulo, **12,3% dos pedidos de 2024 aos 10 órgãos com mais pedidos tiveram o encaminhamento a outro órgão deferido**: cerca de 123 por 1.000, contra 68 por 1.000 no federal.
- **A taxa é estável:** 13,0% em 2021, 12,2% em 2022, 13,5% em 2023 e 12,3% em 2024. Na prefeitura toda, foi de 14,1% a 15,2%.
- **Fonte:** base do e-SIC municipal (Controladoria Geral do Município), com o status de cada movimentação. O número sai de `python -m triagem.marco9 dor` (`results/marco9_dor.json`).
- **Ressalvas:** são outros órgãos, outro sistema e outro período. A passagem de uma subprefeitura para a Secretaria das Subprefeituras também conta como encaminhamento.

## 2. O que foi feito

- **Dados.** 17.778 pedidos dos 10 órgãos federais com mais pedidos com texto público: MS, PETROBRAS, ANVISA, BACEN, INSS, MF, MGI, MEC, ANEEL e PF.
- **Rótulo.** O órgão que respondeu. Nos reencaminhados, é o órgão final.
- **Separação por data.**
  - Treino: janeiro a agosto (16.778 pedidos).
  - Ajuste (dev): setembro e outubro (500).
  - **Teste: novembro e dezembro (500)**, separado antes de escrever qualquer classificador.
- **Dados pessoais mascarados antes de qualquer uso.** Nome, CPF, e-mail, telefone, endereço e documentos. Como funciona e quanto escapa: [DADOS.md](DADOS.md) §7.
- **Quatro abordagens:**
  1. **Regras:** nome e sigla de cada órgão, mais palavras-chave tiradas do treino.
  2. **ML clássico:** TF-IDF e regressão logística.
  3. **Claude Haiku 5.5:** poucos exemplos no prompt; responde em JSON com o órgão, um trecho do pedido e uma justificativa curta.
  4. **Claude Sonnet 5.5:** o mesmo prompt.
- **Confirmação em dados novos.** A regra escolhida foi congelada e medida uma vez em 500 pedidos de janeiro de 2026 (holdout), com o hash registrado antes.
- **Escolhas só no dev.** O teste só mede. Cada cálculo do teste fica registrado em `results/registro_avaliacoes_teste.jsonl`.
- **Escopo: só triagem.** Nada de resposta automática ao cidadão.

## 3. As quatro abordagens no teste

500 pedidos. Entre colchetes, o intervalo de 95%.

| Abordagem | Acurácia | F1 macro | Pedidos que citam a sigla (146) | Que não citam (354) | Reencaminhados (34) | Custo por 1.000 | Tempo | Explicação |
|---|---|---|---|---|---|---|---|---|
| Regras | 74,0% [70,0–77,7] | 0,731 | 97,3% | 64,4% | 18 | ≈ 0 | < 1 ms | palavras encontradas |
| ML clássico | 89,4% [86,4–91,8] | 0,888 | 95,9% | 86,7% | 24 | ≈ 0 | < 1 ms | termos de maior peso |
| Haiku 5.5 | 90,8% [88,0–93,0] | 0,903 | 99,3% | 87,3% | 30 | US$ 0,15 | 1,3 s | trecho do pedido + frase |
| **Sonnet 5.5** | **95,2% [93,0–96,8]** | **0,944** | 98,6% | **93,8%** | **31** | US$ 2,83 | 2,0 s | trecho do pedido + frase |

Tempos dos LLMs: mediana por pedido. O custo usa tokens reais e o preço oficial.

**O que a tabela diz:**
- **O Sonnet é o melhor.** Ganha do ML por 5,8 pontos [3,0 a 8,4], nos mesmos pedidos.
- **O Haiku empata com o ML.** A diferença é de 1,4 ponto [−1,4 a 4,2]. Ele custa mais e é mais lento. No F1 de MGI e MF, o ML é melhor.
- **As regras só funcionam quando o pedido cita a sigla.** Com sigla, empatam com os LLMs (142 de 146). Sem sigla, caem para 64%. Quase toda a vantagem das regras vem da sigla: com o peso dela zerado, a acurácia cai de 74,0% para 60,4%.
- **A explicação dos LLMs é verificável:** o trecho citado está mesmo no pedido em 97% das respostas.
- **Em dados novos, a ordem se mantém.** No holdout de janeiro de 2026, o Sonnet acertou 95,4% [93,2–96,9] e o ML, 88,0% [84,9–90,6] (§4).

Fontes: `results/marco2.json` e `results/marco3.json`.

## 4. A curva: quanto a máquina pode fazer sozinha

Cada estratégia dá uma nota de confiança a cada pedido. Acima de um limiar, o pedido é encaminhado sozinho. Abaixo, vai para um servidor. Ir para a direita é automatizar mais e errar mais.

![Curva de cobertura por erro no teste](results/curva_cobertura_erro.png)

Para cada meta de erro, o limiar foi escolhido no dev. A meta de 1% foi adotada depois de ver o teste (§6). Por isso, o limiar foi **congelado** e medido em dados novos: 500 pedidos de janeiro de 2026. O hash desse conjunto foi commitado antes de rodar qualquer modelo (commit `75ebd4c`, de 10/11/2026 às 16:12 (horário de Brasília), antes da primeira chamada ao modelo no holdout), e houve uma rodada só.

**Resultado no holdout de 2026** (número principal):

| Regra congelada | Encaminhados sem pessoa | Erro entre eles [IC 95%] | Meta cumprida? | Reencaminhados que a máquina pegou certo | No teste de 2025 |
|---|---|---|---|---|---|
| **Sonnet, meta de 1%** | **86,6%** | **0,69% de erro (IC 95% 0,24–2,02%)** | **sim em janeiro** (no ponto; o intervalo vai até 2%). **Em fevereiro, não: 1,87%** (§5) | 12 de 12 | 85,4%, com 0,9% de erro |
| Sonnet, meta de 2% | 94,6% | 2,33% [1,30–4,12] | não | 15 de 17 | 96,6%, com 3,1% de erro |
| ML, meta de 1% | 67,2% | 1,49% [0,64–3,44] | não | 8 de 9 | 63,8%, com 0,9% de erro |
| ML, meta de 2% | 73,6% | 2,17% [1,11–4,23] | não | 9 de 11 | 69,6%, com 1,4% de erro |

- O holdout tem 23 pedidos reencaminhados.
- **Sem abstenção, a máquina acerta:** o Sonnet, 19 dos 23; o ML, 14.
- **Com a regra do Sonnet a 1%:** 12 dos 23 ficaram com a máquina, que acertou todos; os outros 11 foram para uma pessoa.
- Fontes: `results/holdout_2026_resultado.json` (`make holdout`) e `results/marco4.json` (`make abstencao`).

**A certeza humana separa o fácil do difícil, como a confiança do modelo.**
- **Quem classificou:** um leigo sem treino (eu), às cegas, 50 pedidos de 2025, 5 por órgão. Para cada um, marcou o órgão e uma certeza de 1 a 3.
- **Comparação justa:** os 50 vieram do treino, por isso regras e ML foram retreinados sem eles.
- Acertos por nível de certeza do leigo:

| Certeza do leigo | Pedidos | Leigo | Regras | ML | Haiku | Sonnet |
|---|---|---|---|---|---|---|
| 3 (seguro) | 14 | 12 | 13 | 13 | 13 | 13 |
| 2 | 22 | 15 | 18 | 21 | 20 | 21 |
| 1 (chute) | 14 | 3 | 9 | 9 | 12 | 13 |

- **A certeza do leigo separa o fácil do difícil.** Com certeza 3, ele acerta 12 de 14; com certeza 1, acerta 3 de 14.
- **As máquinas também caem nos casos em que o leigo chuta,** mas não todas igual: regras e ML acertam 9 de 14, e os LLMs, 12 e 13.
- **Nos 14 pedidos em que eu (leigo) tive certeza baixa, acertei 3 e o Sonnet acertou 13. É aí que o modelo mais ajuda.**
- **A confiança do Sonnet funciona nesses 50:** quando ele disse "alta", acertou 37 de 37.
- **O resultado do leigo é um limite inferior.** A ferramenta de revisão listava MJSP em vez de PF, e 3 pedidos da PF ficaram como "Outro". A amostra é pequena.
- Fonte: `results/revisao_manual.json` (`make revisao`). Detalhes em DADOS.md §7b.

## 4b. A IA com consulta à estrutura do governo (v2): não ganhou

**A ideia.** No teste de 2025, vários erros vinham de a IA não saber a qual órgão uma unidade pertence (o Arquivo Nacional, por exemplo, é do MGI). A v2 dá ao Sonnet uma ferramenta que consulta a estrutura oficial do governo federal, o SIORG, com 15.971 unidades. Ele pode consultar até 2 vezes por pedido.

**Como foi testada, sem trapaça.**
- O limiar da v2 foi escolhido em janeiro de 2026, com o mesmo critério da v1.
- Antes de rodar fevereiro, prompt, ferramenta, tabela, limiares e o hash dos 500 pedidos foram commitados juntos (`results/marco7_congelado.json`).
- Em fevereiro, v1 e v2 rodaram uma vez, nos mesmos pedidos.

**Resultado em fevereiro de 2026** (500 pedidos novos; `results/marco7_fev.json`):

| | v1 (recomendada) | v2 (com consulta) |
|---|---|---|
| Acurácia | 93,0% [90,4%–94,9%] | 93,6% [91,1%–95,4%] |
| Sem pessoa, na regra de 1% | 85,6% | 89,2% |
| Erro na parte automática [IC 95%] | **1,87%** [0,95%–3,64%] | 2,69% [1,55%–4,64%] |
| Custo por 1.000 pedidos | US$ 2,56 | US$ 2,81 |

- **A v2 empata com a v1.** A diferença é de 0,6 ponto, com IC de -0,6 a 1,8. A v1 continua recomendada, por ser mais simples e mais barata.
- **A ferramenta foi usada em 12 de 500 pedidos** (18 consultas). Corrigiu 2 erros da v1 e não causou nenhum. Em janeiro, foram 4 pedidos, sem efeito.

**Por que a ferramenta quase não foi usada, em linguagem simples.**
1. **Em 2026, poucos erros dependem de sigla de unidade.**
   - Dos 23 erros da v1 em janeiro, só 1 cita uma sigla que a tabela liga ao órgão certo.
   - A conta olha só siglas; nomes por extenso não entram.
   - Em fevereiro, 5 dos 8 erros automáticos foram casos em que a IA estava em dúvida e o ML concordou com ela: os dois erraram juntos.
2. **A busca é estrita.** Ela só acha a unidade se o texto consultado for a sigla exata ou um pedaço exato do nome. O modelo às vezes consultou do jeito que o pedido escrevia: um nome de unidade com a sigla grudada no fim, ou um código de compras. Nesses casos a tabela não achou nada.
   - Em janeiro, 6 das 7 consultas voltaram vazias; em fevereiro, 13 das 18.
   - Fonte: `results/marco7_diagnostico.json` (`python -m triagem.marco7 diagnostico`).

**Próximo passo (não implementado): busca aproximada.** Ela acharia a unidade mesmo com palavras a mais, abreviações ou erros de digitação. Só vale testar se os erros de unidade voltarem a pesar, como no teste de 2025.

## 4c. Monitoramento de março a outubro de 2026 (Marco 8)

**O que foi medido.** Rodei a v1 (Sonnet) uma vez em 150 pedidos por mês, de março a outubro de 2026 (1.200 no total). Duas regras foram aplicadas às mesmas respostas:
- **a regra original**, do Marco 4;
- **a regra corrigida**, escolhida só com janeiro e fevereiro: a maior cobertura com erro ≤ 1% nos 1.000 pedidos dos dois meses.

Amostra, regras e alerta simples foram congelados antes da primeira chamada (`e59c188`). O alerta robusto foi registrado depois disso, mas também antes de qualquer chamada (`d4b71d9`). Resultados: `results/marco8_resultado.json` (`python -m triagem.marco8 avaliar`). Custo: US$ 3,40, ou US$ 2,83 por 1.000 pedidos.

**Os dois alertas**, calculados para cada regra:
- **Simples:** erro acima de 2% em dois meses seguidos.
- **Robusto:** os dois últimos meses somados, com o limite de baixo do IC 95% do erro acima de 1%.

| Mês | Acerto do Sonnet | Sem pessoa | Erro, regra original | Erro, regra corrigida | Alerta simples | Alerta robusto | Pedidos do lote na amostra | Erro sem o lote (original) | Alertas sem o lote |
|---|---|---|---|---|---|---|---|---|---|
| mar | 95,3% | 86,0% | 1,55% (2/129) | 1,56% (2/128) | — | — | 0 | 1,55% (2/129) | — |
| abr | 92,7% | 80,7% | 0,83% (1/121) | 0,83% (1/120) | não | não | 0 | 0,83% (1/121) | nenhum |
| mai | 94,0% | 82,0% | 1,63% (2/123) | 1,63% (2/123) | não | não | 0 | 1,63% (2/123) | nenhum |
| jun | 92,0% | 84,0% | 3,97% (5/126) | 3,28% (4/122) | não | **dispara** | 2 | 2,42% (3/124) | nenhum |
| jul | 93,3% | 88,0% | 3,79% (5/132) | 3,94% (5/127) | **dispara** | **dispara** | 3 | 1,55% (2/129) | nenhum |
| ago | 97,3% | 87,3% | 0,76% (1/131) | 0,77% (1/130) | não | **dispara** | 0 | 0,76% (1/131) | nenhum |
| set | 96,7% | 87,3% | 0,76% (1/131) | 0,77% (1/130) | não | não | 0 | 0,76% (1/131) | nenhum |
| out | 96,0% | 88,7% | 1,50% (2/133) | 1,52% (2/132) | não | não | 0 | 1,50% (2/133) | nenhum |
| **mar–out** | 94,7% | 85,5% | **1,85%** [1,2–2,9] | **1,78%** [1,1–2,8] | | | 5 | 1,37% [0,8–2,3] | |

Os dois alertas dispararam nos mesmos meses nas duas regras. "Sem pessoa" é da regra original; a corrigida cobriu 84,3% no acumulado.

**O que isso diz**
- **A regra corrigida não segurou 1%.** Errou 1,78% (IC 95% 1,1–2,8%), quase o mesmo que a original (1,85%), com um pouco menos de cobertura. Escolher o limiar com mais dados (jan+fev) não resolveu.
- **O alerta simples disparou em julho; o robusto, em junho, julho e agosto.**
  - O robusto dispara um mês antes porque soma dois meses: maio+junho deram 2,81% [1,37–5,69].
  - Em agosto ele ainda dispara por causa de julho (julho+agosto: 2,28% [1,05–4,89]). Agosto sozinho errou 0,76%.

**O lote do INSS.** Quase toda a piora de junho e julho vem de um lote só.
- **O que é:** 155 pedidos quase idênticos ao INSS em junho e julho (57 e 98), mais 3 em agosto, todos do mesmo solicitante. Semelhança média entre pares de 0,974 (`results/marco8_inss.json`, `results/marco8_ml_sem_lote.json`).
- **O que pedem:** dados funcionais de ex-servidores, identificados pela matrícula SIAPE.
- **Para onde a IA mandou:** para o MGI. O Sonnet mandou os 5 que caíram na amostra para lá, com confiança média e o ML concordando. O ML mandou os 158 do volume todo para lá.
- **MGI é uma resposta defensável:** o SIAPE é gerido pelo MGI. O rótulo diz INSS porque foi o INSS que respondeu. **É um rótulo discutível em massa, não um erro claro do modelo.**
- **Peso no resultado:** os 5 pedidos do lote na amostra viraram 5 dos 19 erros da regra original. Só 5 caíram na amostra porque ela aceita no máximo 5 pedidos por solicitante.

**Com e sem o lote:**

| | Com o lote | Sem o lote |
|---|---|---|
| Erro acumulado, regra original | 1,85% [1,2–2,9] | 1,37% [0,8–2,3] |
| Erro acumulado, regra corrigida | 1,78% [1,1–2,8] | 1,29% [0,8–2,2] |
| Alerta simples | dispara em julho | não dispara em nenhum mês |
| Alerta robusto | dispara em junho, julho e agosto | não dispara em nenhum mês (jun: 2,02% [0,87–4,65]) |

Mesmo sem o lote, as duas regras ficaram acima de 1% no ponto. O intervalo inclui 1%.

**Deriva por órgão.** O ML foi medido no volume todo (`results/marco8_ml_mensal.json`, cerca de 2.000 pedidos por mês). O Sonnet tem poucos pedidos por órgão na amostra (5 a 37), então serve só de indício.

| Acerto do ML nos pedidos ao INSS | fev | mar | abr | mai | jun | jul | ago | set | out |
|---|---|---|---|---|---|---|---|---|---|
| Com o lote | 89,2% | 91,7% | 85,8% | 86,9% | 51,8% | 27,0% | 79,4% | 91,7% | 57,9% |
| Sem o lote | 89,2% | 91,7% | 85,8% | 86,9% | 87,8% | 80,0% | 83,3% | 91,7% | 57,9% |
| Pedidos ao INSS no mês | 93 | 121 | 120 | 137 | 139 | 148 | 63 | 60 | 19 |

- **INSS:** sem o lote, junho e julho voltam a perto do normal. A queda de outubro (57,9%) não tem a ver com o lote. Vem de só 19 pedidos e não foi explicada.
- **No Sonnet**, o INSS sem o lote acertou 5 de 5 em junho e 2 de 2 em julho. Com o lote: 5 de 7 e 2 de 5.
- **Fora o INSS,** a maior queda no ML foi a do BACEN: de 94,6% em fevereiro para 81,0% em outubro, com altos e baixos no meio e a maior parte da queda de setembro (88,5%) para outubro. Também houve quedas isoladas em junho: PF 72,1% e ANEEL 79,3%. MGI e MF subiram desde fevereiro (de 68,9% para 83,6% e de 77,9% para 91,1%).
- **O ML no volume todo:** 87,3% em fevereiro; 84,1% e 84,7% em junho e julho; 86,6% e 88,4% nesses dois meses sem o lote; 88,4% em outubro.

**Próximos passos (não implementados):**
1. **Antes de reagir a um alerta, checar a concentração por solicitante.** Se um só solicitante responde por boa parte dos erros do período, o alerta mede esse lote, não o modelo. Recalibrar o limiar por causa dele custaria cobertura nos outros pedidos.
2. **Agrupar pedidos quase idênticos** para o servidor decidir uma vez e aplicar a todos. No lote do INSS, uma decisão teria resolvido 158 pedidos, e o destino ficaria a critério de quem conhece o caso (INSS ou MGI).

## 4d. Numa prefeitura: São Paulo (Marco 9)

**O que foi feito.** Repeti a v1 na Prefeitura de São Paulo, com o mesmo método.
- **Dados:** pedidos do e-SIC municipal aos 10 órgãos que mais recebem pedidos (SMS, CET, SME, SMUL, SPTrans, SF, SMC, SMSUB, SMSU e SVMA). O rótulo é o órgão que respondeu.
- **Prompt:** o da v1, com os órgãos de SP.
- **Dev:** 299 pedidos de 2024, para escolher o limiar.
- **Teste:** 499 pedidos de 2025, congelado antes de qualquer chamada (`d305a99`) e rodado uma vez.
- **As duas regras foram registradas antes do teste.** A principal é a escolhida no dev de SP. A da v1 federal entra como comparação.
- **Fontes:** `results/marco9_teste.json` e `results/marco9_comparacao.json` (`python -m triagem.marco9 avaliar --conjunto teste` e `comparar`).

| | Federal, teste de 2025 | Federal, mar–out/2026 | **São Paulo, teste de 2025** |
|---|---|---|---|
| Hoje: pedidos que trocam de órgão, por 1.000 | 68 (reencaminhados) | 44 (nos mesmos pedidos, Marco 11) | **123** (encaminhamento deferido, 2024) |
| Acerto do Sonnet, sem abstenção | 95,2% | 94,7% | 88,6% [85,5–91,1] |
| Acerto do modelo estatístico | 89,4% | — | 77,6% [73,7–81,0] |
| **Regra principal de SP** (escolhida no dev de SP): sem pessoa | — | — | **67,7%** |
| Regra principal de SP: erro na parte automática | — | — | **2,37%** [1,2–4,6] |
| Regra da v1 federal: sem pessoa | 85,4% | 85,5% | 78,2% |
| Regra da v1 federal: erro na parte automática | 0,94% [0,4–2,4] | 1,85% [1,2–2,9] | 2,05% [1,0–4,0] |
| Erros de destino na parte automática, por 1.000 pedidos | ~8 | ~16 | 16 (nas duas regras) |
| Custo de API por 1.000 pedidos | US$ 2,83 | US$ 2,83 | US$ 2,57 |

O teste federal de 2025 é o equivalente direto do teste de SP: pedidos separados logo depois do período de treino. Ele foi estratificado, com no mínimo 25 pedidos por órgão. Março a outubro é o monitoramento de 2026.

**O que isso diz**
- **A dor municipal é quase o dobro da federal.** Em SP, 123 de cada 1.000 pedidos trocam de órgão. Com a mesa, seriam cerca de 16 erros por 1.000 na parte automática, mais o erro da fila humana, que não foi medido.
- **Na prefeitura, a regra errou mais que no teste federal equivalente.**
  - No teste federal de 2025, a regra da v1 ficou abaixo de 1% (0,94%). Em SP, as duas regras ficaram perto de 2%.
  - No federal, o erro também subiu para perto de 2% de março a outubro.
  - Nenhuma regra segurou 1% em SP.
- **A IA acerta menos na prefeitura, e o modelo estatístico cai mais.** Em relação ao teste federal, o Sonnet perde 7 pontos, e o modelo estatístico, 12. A vantagem do Sonnet sobre ele sobe para 11 pontos [7,6 a 14,2].
  - Hipóteses, não testadas: menos dados de treino (3.424 pedidos, contra 16.778 no federal), secretarias com competências que se cruzam e a máscara apagando nomes de lugar.
- **O limiar de SP veio de um dev pequeno e é instável.**
  - No dev, cobriu 220 pedidos com só 2 erros (0,91%), e o ponto seguinte da curva já tinha o 3º. O intervalo do próprio dev ia de 0,25% a 3,25%: os 2,37% do teste cabem nele. O dev não tinha precisão para garantir 1%.
  - Com 300 pedidos de dev, escolher o limiar é quase sorteio. Numa prefeitura real, ele precisa vir de um piloto em sombra com alguns milhares de pedidos (§9).
  - **Exploratório:** com o limiar de antes da correção da limpeza (0,2669), a regra teria coberto 320 pedidos com 6 erros (1,87%). Os 2 erros a mais entraram porque a correção baixou o limiar (`results/marco9_teste_analise.json`).
- **A regra da v1 cobre tudo o que a de SP cobre, e mais.** As duas têm exatamente os mesmos 8 erros. Os 52 pedidos a mais da v1 estavam todos certos, então o erro dela é menor só porque o denominador é maior. Por 1.000 pedidos, dá 16 nas duas.
- **Os 8 erros automáticos vieram com confiança alta,** e a abstenção não pega esse tipo de erro. Em 6 deles, o modelo estatístico concordou com o Sonnet contra o rótulo, o que reforça a leitura de rótulo ambíguo. **A classificação abaixo é preliminar: foi feita pelo Claude Code e não foi revisada por mim** (`results/marco9_erros_classificacao.json`).
  - **5 têm rótulo discutível ou mais de um órgão possível.** Exemplos: o Bilhete Único Estudante (a SPTrans emite, a SME respondeu) e um pedido de "tapa-buraco" respondido pela Segurança Urbana.
  - **3 são de árvores:** a Secretaria das Subprefeituras respondeu, e o modelo mandou ao Verde e Meio Ambiente.
    - A descrição de uma linha da SVMA no prompt ("manejo e corte de árvores") provavelmente contribuiu. Em pedidos de dados da cidade inteira, a SVMA também é um destino plausível.
    - Dois desses pedidos têm protocolos seguidos e o mesmo formato, provavelmente do mesmo autor.
    - Não corrigi o prompt, porque seria ajustar depois de ver o teste. A lição é a mesma do federal (§7): a estrutura da prefeitura precisa estar no prompt.
- **Os pedidos sem resposta na base não explicam os erros.** Os 55 pedidos do teste sem resposta tiveram 0 erros automáticos (análise exploratória, feita depois de ver o teste).
- **O resultado secundário, ponderado** pela fatia de cada órgão em 2025, quase não muda: 67,1% sem pessoa e 2,36% de erro na regra principal.

**Ressalvas** (detalhes em [DADOS.md §9](DADOS.md)):
- **Outra base:** outro período, outros órgãos e outro sistema.
- **Dor municipal:** conta encaminhamentos deferidos; a federal, reencaminhamentos. A passagem de uma subprefeitura para a Secretaria das Subprefeituras também conta como encaminhamento.
- **Rótulo de 2025:** a base de 2025 não tem status, e "órgão final" é uma suposição por analogia com 2024.
- **Máscara:** apaga nomes de ruas, UBS e escolas com nome de pessoa. Isso tende a prejudicar o modelo, não a favorecê-lo.
- **Sem solicitante na base:** o teto por autor virou teto por modelo de texto, e alguns pedidos do dev têm quase gêmeos no treino.
- **Limpeza corrigida:** a verificação achou textos repetidos que diferiam só por acento ou pontuação. Saíram por uma lista registrada antes do teste (1 pedido do teste e 4 de 2024), e a avaliação ficou com 499.
- **Amostra:** o teste tem menos pedidos da SMUL que a base de 2025. Por isso há o resultado ponderado.

## 5. A decisão

**O Sonnet encaminha sozinho quando declara confiança "alta", ou confiança "média" com o ML clássico concordando (probabilidade ≥ 0,8035). O resto vai para uma pessoa.**

A regra foi congelada no Marco 4 e medida, sem nenhum ajuste, em pedidos novos de 2026:

| Por 1.000 pedidos dos 10 órgãos | Hoje: o cidadão, nos mesmos pedidos | **Com a recomendação, mar–out/2026** | Histórico: jan+fev/2026 |
|---|---|---|---|
| Encaminhados sem pessoa | 0 | **855** | 861 |
| Triados por uma pessoa (erro não medido) | — | **145** | 139 |
| **Destino errado, sem ninguém no circuito** (o incerto fica com a escolha do cidadão) | **44** | **30 (32% a menos)** | — |
| Destino errado, com um servidor revisando o incerto | 44 | de 16 a 53, conforme o erro dele (não medido) | — |
| Destino errado, IA sozinha, sem a regra | 44 | 53 | — |
| Erros de destino só na parte automática | — | 16 (faixa de 10 a 25) | 11 (faixa de 6 a 20) |
| Erro entre os encaminhados sem pessoa | — | **1,85% (pode variar de 1,2% a 2,9%)** | 1,28% (0,7% a 2,3%) |
| Erro sem o lote do INSS | — | 1,37% (0,8% a 2,3%) | — |
| Custo de API | 0 | US$ 2,83 | US$ 2,54 |

Contagem direta nas amostras, sem reponderação: 150 pedidos por mês de março a outubro e 500 por mês em janeiro e fevereiro. As linhas de destino errado no total vêm de `results/marco11_manchete.json` (`python -m triagem.marco11`); as demais, de `results/manchete.json` (`python -m triagem.manchete`).

**Como ler a tabela**
- **"Hoje"** é o cidadão nos mesmos 1.200 pedidos: 44 de cada 1.000 foram reencaminhados porque ele escolheu o órgão errado. Os 68 por 1.000 do §1 são a dor de 2025 inteiro e não entram nesta comparação.
- **A manchete é a linha "sem ninguém no circuito": de 44 para 30.** A IA encaminha 855 sozinha e erra 16; os 145 incertos seguem para o órgão que o cidadão escolheu.
- **Com um servidor revisando os incertos,** o total depende do erro dele, que não foi medido: 16 se ele acertar todos, 53 se ele seguir sempre a IA.
- **Sozinha, sem a regra de abstenção, a IA erraria 53:** mais que o cidadão. O valor está em saber parar.
- **A meta de 1% não foi atingida** nem no acumulado de jan+fev (1,28%) nem no de mar–out (1,85%).

**Por que esse ponto**
- **Medido em dez meses de dados novos.** Em janeiro de 2026, a parte automática teve 0,69% de erro (IC 95% 0,24–2,02%), com 86,6% da fila saindo sem ninguém tocar. A meta de 1% foi cumprida no ponto, mas o intervalo de 95% vai até 2%.
- **Em fevereiro de 2026, a mesma regra não segurou a meta.** Com o limiar congelado, a parte automática errou **1,87%** (IC 95% 0,95%–3,64%), acima de 1%, com 85,6% sem pessoa.
  - Em 5 dos 8 erros, a IA estava em dúvida (confiança média) e o ML concordou com ela: os dois erraram juntos.
  - O resultado de um mês não basta para fixar o limiar. O Marco 8 (§4c) acompanhou o erro de março a outubro: 1,85% no acumulado. Recalibrar com jan+fev não ajudou (1,78%).
- **A abstenção separa os difíceis.** Nos pedidos que sobram para uma pessoa, a máquina acertaria só 70% (janeiro de 2026).
- **Numa prefeitura, a mesma regra errou mais.** Em São Paulo, cobriu 78,2% com 2,05% de erro, contra 0,94% no teste federal equivalente (§4d). O ponto de corte de uma prefeitura tem de sair do piloto em sombra, não do federal nem de um dev pequeno.

**O ML clássico sozinho não segurou a meta.** No holdout, o ML com o limiar de 1% errou 1,49% [0,64–3,44] e cobriu 67%. Se mandar texto para uma API externa não for aceitável, ele ainda reduz o erro de destino, mas com mais erro e menos cobertura que o Sonnet.

**O custo da API é pequeno:** US$ 2,83 por 1.000 pedidos de março a outubro, menos de 1 centavo de dólar por pedido. A escolha é de cobertura, erro e política de dados, mais do que de dinheiro.

## 6. O que deu errado

- **A meta combinada falhou no teste e de novo no holdout.**
  - A meta era 2% de erro. No dev, o Sonnet chegaria a 95,6% de cobertura com 1,88%. No teste, errou **3,1%**; no holdout de 2026, **2,33%**.
  - O limiar ficou na borda da curva, e 500 pedidos de dev não sustentam uma borda tão fina.
  - Passei a recomendar o ponto de 1%, também escolhido no dev, mas **depois de ver o teste**.
  - Para não ficar com um número escolhido a dedo, congelei esse limiar e medi em 500 pedidos novos (janeiro de 2026), com o hash commitado antes (`75ebd4c`, 10/11/2026). Em janeiro ele se manteve: 0,69% de erro (IC 95% 0,24–2,02%), com cobertura de 86,6%. Em fevereiro, não: 1,87% (IC 95% 0,95–3,64%).
- **Nomes de pessoa escaparam da máscara e foram enviados à API.**
  - **Medida:** rodei um detector offline em todos os 1.570 textos enviados:
    - os 1.000 de dev e teste;
    - os 500 do holdout;
    - os 50 da revisão manual;
    - os 20 exemplos do prompt.
  - **Como o detector funciona:** procura três padrões:
    - um prenome da lista do IBGE seguido de sobrenome;
    - uma pista ("Proprietário:", "Sr.", "naturalização de"…) seguida de nome;
    - uma palavra em maiúsculas logo depois de um `[NOME]`.
  - Ele marcou 75 textos, e li todos.
  - **Resultado:** **7 textos (0,45%) tinham nome de pessoa sem máscara**. Os outros 68 eram lugares, ruas, órgãos, cargos e termos técnicos.
    - Em 3, o nome ou prenome inteiro: o de quem fez o pedido, escrito no meio do texto; um prenome estrangeiro, fora da lista do IBGE; um nome depois de "Proprietário:".
    - Em 4, sobrou o sobrenome depois do prenome mascarado (ex.: `[NOME] SOBRENOME`).
  - **É um limite inferior.** Um nome estrangeiro solto, sem pista, passaria pelo detector.
  - Fonte: `results/pii_detector_offline.json`, só com ids. São pedidos que a CGU já publica em dados abertos. Os textos não estão neste repositório, exceto os 29 exemplos da Mesa, que foram revisados à mão.
  - `make varredura` confere que nenhum trecho de 8 palavras de algum pedido aparece nos arquivos versionados. É um passo manual antes de cada commit; não há hook que o force.
- **A recalibração com mais dados não segurou a meta.** A regra corrigida, escolhida com 1.000 pedidos de janeiro e fevereiro, errou 1,78% de março a outubro, contra 1,85% da original (§4c). Com amostras de 150 a 500 pedidos por mês, a borda de 1% não se sustenta. O mais honesto é dizer "entre 1% e 2%".
- **A matrícula SIAPE passou pela máscara em alguns textos.**
  - **Onde:** o lote do INSS (§4c) traz a matrícula SIAPE de cada ex-servidor citado. A máscara pegava "matrícula SIAPE 123…", "matrícula: …" e "matrícula nº …", mas deixava passar "n." e "n.º" (com ponto) e "matrícula funcional".
  - **O que foi enviado:** 4 dos 1.200 textos da amostra do Marco 8 foram à API com a matrícula visível.
  - **Por que a amostra ficou como está:** a amostra estava congelada, com o hash registrado antes das chamadas. A matrícula é um dado que a própria CGU já publica nos dados abertos.
  - **Garantia:** nenhum número de matrícula está neste repositório. A conferência cruzou as matrículas da amostra com todos os arquivos versionados.
  - **Para conjuntos futuros:** a máscara ganhou a opção `pii.mascarar(..., matricula=True)`, que troca o número por `[MATRICULA]`, com ou sem "SIAPE"/"funcional" e com "n.", "nº", "n.º" ou dois-pontos. Exige 5 dígitos ou mais, para não pegar um ano como "SIAPE 2024" (`tests/test_pii.py`). Ela fica desligada por padrão, porque ligá-la mudaria o texto e o hash dos conjuntos já congelados.
- **O teste foi calculado mais de uma vez no Marco 2,** antes de existir o registro de avaliações. Nenhuma escolha mudou por isso. Está documentado em PROGRESSO.md.

## 7. O que a IA errou feio

O Sonnet errou 24 dos 500 pedidos. Li 20 deles, sorteados, ao lado do texto. Revisei comigo 3 classificações que o verificador contestou (`results/erros_classificacao_manual.json`):

| Tipo de erro | Casos | O que significa |
|---|---|---|
| Sem pista no texto | 8 | "Contracheque", "consultar débitos", o número de um pregão, a venda de um imóvel sem dizer de quem é. Nenhum classificador acerta; o certo é passar para uma pessoa. |
| Vinculação institucional | 6 | Não sabia que o Arquivo Nacional é do MGI (mandou 3 pedidos de naturalização para a PF), nem que as cepas da vacina da gripe saem em norma da ANVISA. |
| Mais de um órgão / rótulo discutível | 5 | A resposta é defensável. Dois desses a própria administração reencaminhou. Em "CPF bloqueado com dinheiro retido", o texto aponta para a Receita e para o BACEN. |
| Fato inventado | 1 | Disse que um grupo de destinação de bens da União tratava de armas apreendidas. |

**Três erros vieram com confiança "alta":**
- naturalização para a PF (era do Arquivo Nacional, no MGI);
- uma resolução do Conselho Monetário Nacional para o BACEN (foi reencaminhada ao MF);
- as cepas da vacina para o MS (era da ANVISA).

A abstenção não pega esses erros. Eles são o risco que fica.

Os erros de vinculação seriam fáceis de corrigir no prompt (Arquivo Nacional e SPU no MGI, por exemplo). Não corrigi, porque seria ajustar depois de ver o teste.

## Como trabalhei com IA

- **Divisão do trabalho:**
  - Eu defini o problema, as regras de avaliação e os pontos de parada: quando o Claude Code tinha de parar e me chamar, como antes de gastar com a API ou se aparecesse dado pessoal.
  - O Claude Code implementou o código, rodou os experimentos e escreveu os rascunhos.
  - Um verificador independente, outra instância que não escreveu o código, conferiu cada marco.
  - Eu revisei dados à mão e tomei as decisões.
- **Cinco decisões minhas:**
  1. **Normalizar MJSP → PF e assumir a limitação.** Na revisão manual, a ferramenta listava o Ministério da Justiça no lugar da Polícia Federal. Tratei os dois como PF e escrevi que o resultado humano é um limite inferior.
  2. **Tirar o relato sensível da Mesa.** Mesmo aprovado antes, um dos exemplos era um relato longo de uma pessoa em situação vulnerável. Saiu sem substituto.
  3. **Recusar a Batch API em fevereiro.** Ela custaria até metade, mas mudaria as condições em relação a janeiro. Preferi a comparação limpa.
  4. **Mandar rodar fevereiro mesmo esperando empate.** O resultado de janeiro sugeria que a v2 não ganharia, mas só um teste novo, registrado antes, responde. Ele também mostrou que a regra da v1 errou 1,87% em fevereiro.
  5. **Congelar tudo antes de cada holdout.** Prompt, ferramenta, tabela, limiares e o hash dos pedidos foram commitados antes de qualquer chamada, para que nenhum número fosse escolhido depois de visto.

## 8. Limitações

- **Federal como análogo de municipal: testado numa prefeitura só.**
  - Os órgãos federais são mais especializados que as secretarias de uma prefeitura, e os pedidos LAI são mais formais que os de ouvidoria.
  - O Marco 9 repetiu o método na Prefeitura de São Paulo (§4d), com as ressalvas de DADOS.md §9. É uma capital grande, com base aberta e texto do pedido. A da Ouvidoria de BH só tem categorias.
- **Dez órgãos, não todos.** O sistema não sabe dizer "não é de nenhum destes". Os 2,23% de "sem competência" ficaram fora.
- **O rótulo é o órgão que respondeu.** Pode haver pedido respondido pelo órgão errado sem registro.
- **O teste é pequeno.** São 500 pedidos e só 34 reencaminhados; os intervalos de confiança estão em todas as tabelas.
- **O teste foi estratificado,** com mínimo de 25 por órgão (`MIN_POR_ORGAO_TESTE` em `src/triagem/config.py`). Os números por 1.000 pedidos estão reponderados pela distribuição real; sem abstenção, o erro do Sonnet sobe de 4,8% para 6,3%.
- **O erro da triagem humana não foi medido.** A revisão manual de 50 casos foi feita por um leigo sem treino (§4) e não mede o erro de um servidor.
- **A máscara de dados pessoais não é perfeita** (ver §6).

## 9. O que testar com uma prefeitura real

1. **Medir o erro de destino de hoje** no sistema da prefeitura: quantos pedidos trocam de secretaria e quanto atrasam.
2. **Rodar em sombra por um mês.** A máquina sugere e o servidor decide, sem mudar o fluxo. Isso mede a cobertura e o erro reais, com um limiar escolhido com margem.
3. **Medir o erro do servidor** na mesma amostra. Sem isso, não dá para saber o ganho líquido.
4. **Pôr no prompt a estrutura da prefeitura** (quem cuida de quê, unidades vinculadas). Foi a maior fonte de erro no teste de 2025. Em 2026, pesou pouco (§4b), mas a estrutura de uma prefeitura é menos conhecida pelo modelo que a federal.
5. **Definir a política de dados antes:** mascaramento revisado, contrato com o fornecedor da API, ou o ML local como alternativa.
6. **Incluir a saída "não é da prefeitura"** e medir quantos pedidos caem nela.

## Como reproduzir

```bash
make setup        # .venv com Python 3.11 e dependências
make all          # dados → dor → conjuntos → regras/ML → LLMs → abstenção → testes
make relatorio    # report.html e results/curva_cobertura_erro.png
make varredura    # antes de cada commit: procura dados pessoais reais nos arquivos versionados
```

**Chave da API.** Os LLMs precisam de `ANTHROPIC_API_KEY`, no ambiente ou num arquivo `.env`, que fica fora do git.
- As respostas ficam em cache (`cache/`, fora do git). Rodar de novo não gasta.
- Num clone novo, refazer tudo custa cerca de US$ 4,23: US$ 2,83 de dev e teste, US$ 1,26 do holdout e US$ 0,14 da revisão manual. `make estimar-custo` estima antes, e cada script para ao passar do seu teto.

**Conjunto de teste congelado.** `data/test.jsonl` tem 500 pedidos de novembro e dezembro de 2025, com dados pessoais mascarados.

```
SHA-256: d38c70d75a229b3d2e961b39a5b6d504ad226da644ba0d09d574aa5a9b261956
```

**Holdout de 2026, registrado antes de rodar qualquer modelo** (commit `75ebd4c`, de 10/11/2026 às 16:12 (horário de Brasília), antes da primeira chamada ao modelo no holdout).
- **Composição:** `data/holdout_2026.jsonl` tem 500 pedidos de janeiro de 2026. O recorte, a estratificação e a máscara são os mesmos do teste, e textos iguais a algum pedido de 2025 foram tirados.
- **Por que existe:** para confirmar o limiar do Marco 4, que foi escolhido depois de ver o teste.
- **Regras congeladas:** Sonnet e ML, com os limiares de 1% e de 2% escolhidos no dev (`limiares_congelados` em `results/holdout_2026.json`). Nada é reajustado.
- **O que vale:** o resultado do holdout é o número principal da decisão. Se o erro passar de 1%, isso será dito.
- **Resultado** (rodado depois do registro): `results/holdout_2026_resultado.json`, com `make holdout`.

```
SHA-256: 9c5f39d6569c39cbfd7708475eecc781702cad15cfcd12524362f189a226bc49
```

**Holdout de fevereiro de 2026 (Marco 7), registrado antes de rodar qualquer modelo** (11/11/2026).
- **Composição:** `data/holdout_2026_02.jsonl` tem 500 pedidos de fevereiro de 2026. O recorte, a estratificação e a máscara são os mesmos; foram tirados os textos iguais a algum pedido de 2025 ou de janeiro de 2026.
- **Para que serve:** medir a v1 (limiar congelado do Marco 4) e a v2 (Sonnet com a ferramenta de consulta ao SIORG, com limiar escolhido em janeiro) uma vez, nos mesmos pedidos.
- **O que ficou congelado no mesmo commit** (`results/marco7_congelado.json`):
  - o prompt e a ferramenta;
  - o código do laço;
  - a tabela do SIORG;
  - os dois limiares.
- **Garantia:** `tests/test_marco7.py` confere que nada disso mudou depois.

```
SHA-256: 1f2bd9eb5afcbd494ece8c987ae08ad506598e8c177a9664b6175c92f2995f16
```

**Monitoramento de março a outubro de 2026 (Marco 8), registrado antes de rodar qualquer modelo** (11/11/2026).
- **A amostra:** `data/monitor_2026.jsonl` tem 150 pedidos por mês, de março a outubro (1200 no total). O recorte e a máscara são os mesmos; a amostra é estratificada por órgão e não repete textos de pedidos anteriores.
- **As duas regras congeladas** (`results/marco8_congelado.json`):
  - a original, do Marco 4;
  - a corrigida, escolhida só com janeiro e fevereiro (maior cobertura com erro ≤ 1%).
  - As duas são aplicadas às mesmas respostas do Sonnet.
- **Alertas:**
  - simples: erro acima de 2% em 2 meses seguidos → recalibrar (congelado com a amostra);
  - robusto: os 2 últimos meses somados, com o limite de baixo do IC 95% acima de 1% (`results/marco8_alertas.json`, `d4b71d9`, também antes da primeira chamada; `tests/test_marco8.py` confere a ordem).
- **Resultado:** §4c.

```
SHA-256: 3b2d29c16159092242f78846543baae4b286c9c5420dc9386b1457ff55542ad6
```

**Teste da Prefeitura de São Paulo (Marco 9), registrado antes de rodar qualquer modelo nele** (12/11/2026).
- **Composição:** `data/sp_teste.jsonl` tem 500 pedidos de 2025 aos 10 órgãos com mais pedidos, estratificados por órgão. Foram tirados os textos iguais a algum pedido de 2024. A máscara é a do projeto, com `matricula=True` (DADOS.md §9).
- **Exclusão:** 1 pedido sai da avaliação, porque é igual a um de 2024 a menos de pontuação. Ele foi achado pela verificação (`results/marco9_auditoria.json`). A avaliação fica com 499 pedidos.
- **Escolhido no dev de SP** (2024, `results/marco9_dev.json`), com o mesmo critério do Marco 4, maior cobertura com erro ≤ 1%. A regra: o Sonnet encaminha sozinho quando declara confiança alta; se o modelo estatístico discordar, só quando ele der ao órgão escolhido probabilidade ≥ 0,0541.
- **O que ficou congelado** (`results/marco9_congelado.json`):
  - o hash do teste, do treino, do dev e da auditoria;
  - o prompt, a requisição e o C do modelo estatístico;
  - os limiares; a regra da v1 federal também é aplicada às mesmas respostas, para comparar;
  - a forma de contar: o número principal é a contagem direta; o secundário pondera cada órgão pela sua fatia em 2025.
- **Garantia:** `tests/test_marco9.py` confere que nada mudou e que toda chamada no teste é posterior ao commit do registro.

```
SHA-256: 8aa8ac2c9d9b97e784ff36870bbbc963d08177ddd3608477900f10621d3e87e6
```

**O texto dos pedidos não está neste repositório, com uma exceção.**
- **A exceção:** os 29 exemplos públicos da Mesa, em `mesa/dados/exemplos.json`. São mascarados e foram revisados à mão, um a um, à procura de nomes e de detalhes pessoais (dois foram recusados e um foi retirado depois).
- **A trava:** a `make varredura` só aceita esses textos se o hash de cada um estiver em `results/mesa_exemplos_aprovados.json`.
- `data/*.jsonl`, `data/*.csv` e `cache/` ficam fora do git, mesmo mascarados.
- `make all` refaz os conjuntos a partir do arquivo público da CGU, e `tests/test_conjuntos.py` confere o hash localmente.
- A CGU regera o arquivo todo dia. O hash só se reproduz com a mesma versão, cujo SHA-256 está em `results/manifesto_download.json`.

**Testes:** `make test` (pytest). Cobrem:
- o hash do teste;
- a ausência de dados pessoais no que vai para a API;
- a leitura de JSON malformado;
- métricas com casos conhecidos;
- a curva de abstenção.

| Arquivo | O que tem |
|---|---|
| [DECISAO.md](DECISAO.md) | A decisão em uma página |
| [COMO_FUNCIONA.md](COMO_FUNCIONA.md) | O caminho de um pedido, para quem não é da área técnica |
| [PERGUNTAS.md](PERGUNTAS.md) | 25 perguntas de avaliador, com respostas curtas e fonte |
| `report.html` | Gráficos (abra no navegador) |
| [DADOS.md](DADOS.md) | Dados, rótulos, separação, máscara de dados pessoais |
| [PROGRESSO.md](PROGRESSO.md) | O que foi feito em cada marco, com as decisões e as correções |
| [ROTEIRO_VIDEO.md](ROTEIRO_VIDEO.md) | Roteiro de 2 minutos, com a Mesa |
| `results/*.json` | Todas as métricas citadas aqui |
