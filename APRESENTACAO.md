# Roteiro da Vitrine de IA (15/12/2026)

Dez slides e uma demo. A fala soma 14 min 30 s, pelos tempos pedidos para cada parte. Sobram 5 min 30 s para perguntas. Se precisar cortar 30 s, corte o segundo parágrafo do slide 4.

Cada número traz o arquivo de origem em `results/`. O que é novo está em [`results/marco11_manchete.json`](results/marco11_manchete.json).

| Parte | Critério do e-mail | Slides | Tempo |
|---|---|---|---|
| O problema | — | 1 e 2 | 0:00–2:00 |
| Como construí e por que cada modelo | 1 | 3 e 4 | 2:00–5:00 |
| Decisões, trade-offs e o que corrigi | 2 | 5, 6 e 7 | 5:00–9:00 |
| O impacto e como medi | 3 | 8 e 9 | 9:00–12:00 |
| Demo da Mesa | 1 e 3 | — | 12:00–13:30 |
| O que aprendi e o próximo passo | 2 | 10 | 13:30–14:30 |

**Antes de começar, deixe abertas três abas:**
1. a Mesa: https://mesa-triagem.vercel.app/
2. o commit de congelamento: https://github.com/luigiferrim/triagem-pedidos-publicos/commit/e59c188
3. o arquivo com o hash: https://github.com/luigiferrim/triagem-pedidos-publicos/blob/main/results/marco8_congelado.json

---

## Slide 1. O problema (0:00–0:45)

**No slide:** "Triagem de pedidos públicos: quando a IA pode encaminhar sozinha". Número: **8,52%**.

**Fala:**
"Quem pede uma informação ao governo escolhe para qual órgão mandar. Às vezes erra. Em 2025, 8,52% dos pedidos de acesso à informação federais chegaram ao órgão errado: 11.111 de 130.407. O pedido reencaminhado leva 4 dias a mais e sempre tem o prazo prorrogado.

A minha pergunta tem duas partes. A máquina consegue escolher o órgão pelo texto do pedido? E, a parte que importa mais: dá para saber quando ela não deve escolher sozinha?"

*Origem: `dor.json`.*

## Slide 2. Por que este problema (0:45–2:00)

**No slide:** "A LAI é o banco de provas, não o mercado". Número: **123 por 1.000** em São Paulo (99 sem a Secretaria das Subprefeituras).

**Fala:**
"Vou ser direto: pedido de acesso à informação é uma fila pequena. Eu não escolhi essa fila pelo tamanho. Escolhi porque é a base pública que achei com três coisas juntas: o texto do pedido, o órgão que respondeu no fim e o histórico mês a mês. Sem as três, não dá para medir erro de encaminhamento.

O problema maior é o mesmo em qualquer prefeitura: chega uma demanda em texto livre, e alguém precisa ler e escolher o setor. Numa prefeitura a troca de órgão é mais comum. Em São Paulo, 123 de cada 1.000 pedidos de 2024 foram encaminhados a outro órgão. Sem a Secretaria das Subprefeituras, que recebe pedidos das subprefeituras, são 99.

Então trato a LAI como banco de provas. O que eu quero mostrar hoje é o método: como decidi, como testei e onde errei."

*Origem: `marco9_dor.json`; `marco11_manchete.json` (`sao_paulo`).*

## Slide 3. Como construí, de ponta a ponta (2:00–3:30)

**No slide:** o caminho em uma linha: dados abertos → máscara de dados pessoais → separação por data → quatro abordagens → abstenção → congelar → medir em meses novos → Mesa. Número: **17.778 pedidos, 10 órgãos**.

**Fala:**
"O caminho inteiro é este. Os dados são do Fala.BR, da CGU: 17.778 pedidos dos 10 órgãos federais com mais pedidos com texto. O rótulo é o órgão que respondeu. No pedido reencaminhado, é o órgão final.

Antes de qualquer uso, o texto passa por uma máscara de dados pessoais. Separei treino, ajuste e teste por data, e não por sorteio. O motivo: 140 solicitantes fizeram 10 pedidos ou mais, e são 15,6% da base. Num sorteio, o mesmo modelo de pedido cairia no treino e no teste, e o resultado pareceria melhor do que é.

Trabalhei com o Claude Code. Eu defini o problema, as regras de avaliação e os pontos de parada: ele parava antes de qualquer gasto com API e antes de qualquer teste novo. Ele escreveu o código. No fim de cada etapa, outra instância, que não escreveu o código, conferia os números. Ela reprovou várias rodadas. O projeto inteiro custou cerca de 13,80 dólares de API."

*Origem: README §2; `preparacao.json` (DADOS.md §6); custo: US$ 4,23 da fase 1 (README, "Como reproduzir") + US$ 9,59 da fase 2 (`marco9_comparacao.json`).*

## Slide 4. Por que cada modelo (3:30–5:00)

**No slide:** a tabela do teste de 2025 (500 pedidos). Número: **95,2%**.

| Abordagem | Acerto | Custo por 1.000 |
|---|---|---|
| Regras (sigla e palavras-chave) | 74,0% | ≈ 0 |
| Modelo estatístico (TF-IDF + regressão logística) | 89,4% | ≈ 0 |
| Claude Haiku | 90,8% | US$ 0,15 |
| **Claude Sonnet** | **95,2%** | US$ 2,83 |

**Fala:**
"Comecei pelo mais barato, de propósito, para saber quanto a IA acrescenta. As regras acertam 74%, e só funcionam quando o pedido cita a sigla do órgão: 97% com sigla, 64% sem. O modelo estatístico clássico chega a 89,4%, de graça e rodando local. O Haiku empata com ele, 90,8%, custa mais e é mais lento. Descartei. O Sonnet acerta 95,2%, 5,8 pontos acima do estatístico nos mesmos pedidos, por menos de 1 centavo de dólar por pedido.

Testei também uma versão mais sofisticada: o Sonnet com uma ferramenta para consultar a estrutura oficial do governo. Empatou: 93,6% contra 93,0%, e a ferramenta foi usada em 12 de 500 pedidos. Fiquei com a versão simples.

O modelo estatístico não foi jogado fora. Ele virou a segunda opinião da regra de segurança."

*Origem: `marco2.json`, `marco3.json`, `marco7_fev.json`.*

## Slide 5. Decisão 1: abstenção, e congelar antes de medir (5:00–6:15)

**No slide:** a regra em uma frase: "O Sonnet encaminha sozinho com confiança alta, ou com confiança média se o modelo estatístico concordar. O resto vai para uma pessoa." Número: **85,5% sem pessoa**.

**Fala:**
"Acurácia não é a decisão. A decisão é quanto a máquina faz sozinha. A regra é esta: o Sonnet encaminha sozinho quando declara confiança alta, ou confiança média com o modelo estatístico concordando. O resto vai para um servidor. De março a outubro de 2026, 85,5% dos pedidos saíram sem pessoa.

O risco aqui é escolher o número depois de ver o resultado. Então, antes de cada teste novo, eu commito o hash da amostra, o prompt e o limiar."

> **ABRIR NO GITHUB AGORA (20 segundos).**
> 1. Aba do commit `e59c188`: mostre a data (11/11/2026, 14:56) e o título, "congelamento antes das chamadas".
> 2. Aba do `results/marco8_congelado.json`: mostre `sha256_amostra` (começa com `3b2d29c1`), `regra_original` (`[1, 1, 0.8035]`) e `n_total` (1200).

"Este é o commit, de antes da primeira chamada. Aqui estão o hash dos 1.200 pedidos e a regra. Depois disso rodei uma vez. Um teste automático confere que nada mudou. Uma ressalva honesta: a hora é a do meu commit local. Daqui para a frente, dou push no congelamento antes de rodar, para a hora ficar registrada fora da minha máquina."

*Origem: `marco8_resultado.json`, `marco8_congelado.json`, `tests/test_marco8.py`.*

## Slide 6. Decisão 2: o que falhou (6:15–7:30)

**No slide:** a linha do tempo da meta. Número: **1,85%** (a meta era 1%).

| Onde | Erro na parte automática |
|---|---|
| Meta de 2%, no teste de 2025 | 3,1% (falhou) |
| Meta de 1%, janeiro de 2026 | 0,69% |
| Meta de 1%, fevereiro de 2026 | 1,87% |
| Meta de 1%, março a outubro de 2026 | **1,85%** |
| Limiar recalibrado com janeiro e fevereiro | 1,78% |
| São Paulo, limiar próprio | 2,37% |

**Fala:**
"Agora o que deu errado. A primeira meta era 2% de erro. No ajuste, o limiar dava 1,9%. No teste, deu 3,1%. Passei para o ponto de 1%, mas escolhi esse ponto depois de ver o teste. Por isso congelei e medi de novo em pedidos de 2026.

Em janeiro deu 0,69%. Em fevereiro, 1,87%. De março a outubro, 1,85%, com intervalo de 1,2% a 2,9%. A meta de 1% não foi atingida. Recalibrei o limiar com mais dados, e não resolveu: 1,78%. Em São Paulo, com um limiar escolhido em 299 pedidos, deu 2,37%.

O que eu tiro disso: escolher o limiar no ponto exato da meta, com 500 pedidos, não se sustenta em dados novos. E eu só sei disso porque congelei antes."

*Origem: `marco4.json`, `holdout_2026_resultado.json`, `marco7_fev.json`, `marco8_resultado.json`, `marco9_comparacao.json`.*

## Slide 7. Decisão 3: uma banca contra o meu projeto (7:30–9:00)

**No slide:** "O que a banca achou, e o que mudou". Número: **9,1%**.

| Furo | O que mudou |
|---|---|
| A manchete comparava 2026 com a base de 2025 | Mesma população: os mesmos 1.200 pedidos |
| A IA sozinha parecia ganhar do cidadão | Não ganha: 64 erros contra 53 |
| Um lote de 158 pedidos era "rótulo discutível" | Conta como erro, a leitura conservadora |
| Setembro e outubro entravam sem ressalva | Marcados: menos reencaminhados, causa desconhecida |
| A regra tinha um ramo fraco | Ramo "média": 9,1% de erro; "alta": 0,76% |

**Fala:**
"A terceira decisão é a mais recente. Ontem rodei uma banca contra o meu próprio projeto: três avaliadores de IA, sem acesso às minhas conclusões. Um no papel de diretor, um no de gestor de ouvidoria e um no de engenheiro cético. Pedi nota e as perguntas mais difíceis. Depois conferi cada acusação nos meus dados.

O engenheiro achou furos na minha manchete, e ele tinha razão. Eu dizia: 16 erros por 1.000 com a mesa, contra 68 hoje. Mas os 68 eram de 2025, da base completa, e os 16 eram de uma amostra de 2026. Eu tratava um lote de 158 pedidos de um só solicitante como rótulo discutível e mostrava o erro sem ele. Passei a contar como erro, que é a leitura conservadora. E a regra tem dois ramos. Fora do ajuste, o ramo de confiança alta errou 0,76%. O ramo de confiança média errou 9,1%.

Refiz a conta num script versionado, sem gastar com API. Um verificador independente refez os números e derrubou três frases minhas, que eu troquei. Pus um aviso no topo do README. Os números antigos continuam lá, como histórico."

*Origem: `marco11_manchete.json` (`ramos_da_regra`, `lote_do_inss`, `outubro_incompleto`, `regua_de_hoje`).*

## Slide 8. O impacto, na conta honesta (9:00–10:30)

**No slide:** "Nos mesmos 1.200 pedidos, de março a outubro de 2026". Número: **44 → 16 ou 30**.

| Por 1.000 pedidos | Destino errado |
|---|---|
| Hoje: o cidadão escolhe | **44** |
| A IA sozinha, sem abstenção | **53** |
| Com a mesa, se o servidor acertar tudo o que sobra | **16** |
| Com a mesa, se o servidor mantiver a escolha do cidadão | **30** |
| Com a mesa, se o servidor seguir sempre a IA | **53** |

**Fala:**
"Esta é a conta honesta, nos mesmos 1.200 pedidos. 53 foram reencaminhados, porque o cidadão escolheu o órgão errado: 44 de cada 1.000. O Sonnet sozinho, decidindo tudo, errou 64: 53 de cada 1.000. Na amostra é mais que o cidadão. A diferença cabe no acaso, então o que eu afirmo é isto:

**Sozinha, a IA não ganha do cidadão. O valor está na abstenção.**

Com a regra, a mesa encaminha 855 de cada 1.000 sozinha e erra em 16. Nessa parte, ela conserta 34 erros do cidadão e cria 17 novos. Os outros 145 vão para um servidor, e o erro dele eu não medi. Por isso mostro cenários, e não um número só. Se ele acertar todos, o total fica em 16. Se ele mantiver o órgão que o cidadão escolheu, 30. Se ele seguir sempre a IA, 53.

Dito de outro jeito: a mesa empata com o cidadão se o servidor errar 34 dos 174 pedidos que recebe, quase 1 em cada 5. Abaixo disso, ela ganha."

*Origem: `marco11_manchete.json` (`mesma_populacao_mar_out`, `resumo`).*

## Slide 9. Como medi, e o que ainda não sei (10:30–12:00)

**No slide:** "1.200 pedidos novos, 150 por mês, regra congelada antes". Número: **34 de 174** (o quanto o servidor pode errar).

**Fala:**
"Como medi. São 150 pedidos por mês, de março a outubro. A amostra e a regra foram congeladas antes da primeira chamada, e rodei uma vez. Cada erro tem intervalo de confiança. O custo foi de 2,83 dólares por 1.000 pedidos.

Três ressalvas.

Primeira: a amostra aceita no máximo 5 pedidos por solicitante. Aquele lote de 158 pedidos pesa 1% do volume, mas só 0,4% da amostra. Num cenário pessimista, em que todos os 158 saem errados, a mesa fica em 21 ou 35 erros por 1.000, contra 44 do cidadão.

Segunda: setembro e outubro. A base só traz pedidos concluídos, e outubro tem menos pedidos. Além disso, a taxa de reencaminhados cai nos dois meses: 3,4% e 1,9%, contra 4% a 6% de março a agosto. Eu não sei a causa. Só com março a agosto, a conta fica em 51 do cidadão, e 18 ou 32 da mesa.

Terceira: o que eu não medi. O erro do servidor. Quanto isso vale em horas. E medi pedidos de acesso à informação, não demandas de ouvidoria."

*Origem: `marco8_resultado.json`; `marco11_manchete.json` (`lote_no_peso_do_volume`, `outubro_incompleto`).*

## Demo da Mesa (12:00–13:30)

Sem slide. Aba da Mesa aberta.

1. **Um pedido claro (25 s).** Clique no primeiro da fila. "A mesa mostra o órgão sugerido, o trecho do pedido que motivou a sugestão e uma linha de motivo. Este saiu sozinho: confiança alta."
2. **Um pedido para pessoa (25 s).** Filtro "Aguardando servidor"; clique em um. "Aqui a IA ficou em dúvida, ou o modelo estatístico discordou. O servidor decide, com a sugestão ao lado."
3. **Um erro (15 s).** Volte para "Todos" e clique num pedido marcado "erro da IA". "Deixei erros de propósito na demonstração. Este saiu sozinho e foi para o órgão errado."
4. **O painel (25 s).** Aba "Painel"; arraste o controle. "Cada posição é uma regra. Indo para a direita, a máquina faz mais sozinha e erra mais. Embaixo, o erro mês a mês de março a outubro."

**Diga em voz alta:** "O topo da Mesa ainda mostra a conta antiga, 68 contra 16. A conta nova está no README. Atualizo a Mesa depois da Vitrine."

## Slide 10. O que aprendi e o próximo passo (13:30–14:30)

**No slide:** três lições e um passo. Número: **0,76% contra 9,1%**.

**Fala:**
"Três coisas que aprendi. Acurácia não é a decisão: a decisão é onde a máquina para. Um limiar escolhido no ponto exato da meta não se sustenta em dados novos. E vale rodar uma banca contra o próprio trabalho antes que alguém rode.

O próximo passo é uma régua de autonomia. O limiar passa a ser escolhido com margem estatística, e por ramo: no federal, um ramo errou 0,76% e o outro 9,1%. Em São Paulo foi o contrário: os 8 erros vieram com confiança alta. Então a regra nova é registrada antes e medida uma vez, em pedidos novos, em cada lugar. Não faço isso com os dados de hoje, porque seria escolher depois de ver.

Numa prefeitura, o passo seguinte é um piloto em sombra: a IA sugere, o servidor decide, e pela primeira vez se mede o erro do servidor. É esse o número que me falta. Obrigado."

*Origem: `marco11_manchete.json` (`ramos_da_regra.fora_do_dev` e `ramos_da_regra.sao_paulo_teste_de_2025`).*

---

## Se sobrar tempo ou se perguntarem

- **Sobre o artigo "Narrow Decision Models", da Softplan (arXiv 2610.25553).** Só fale se você tiver lido. O que o artigo diz, nas palavras dele: "The selective thresholds are empirical. Risk-controlling alternatives with finite-sample guarantees need exchangeable calibration data, which only real data can supply." O que você pode dizer: "No meu problema, com dados reais, o limiar empírico prometia 1% e deu 1,85%. É um dado pequeno, de outro domínio, sobre essa mesma questão." Não diga que o seu trabalho completa ou corrige o artigo.
- **Sobre a CGU.** A CGU anunciou em 10/12/2026 que o Fala.BR passa a sugerir o órgão de destino a partir de 21/12/2026. Fonte: notícia no site da CGU, "CGU inicia testes para registro de manifestações no Fala.BR pelo WhatsApp e anuncia novas funcionalidades da plataforma". O que você pode dizer: "Sugerir o órgão está virando o básico. O que eu medi é outra coisa: quanto se erra depois de ligar."
- **As perguntas prováveis** estão em [PERGUNTAS_TIME.md](PERGUNTAS_TIME.md).
