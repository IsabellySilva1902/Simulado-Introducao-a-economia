# Simulado de Introdução à Economia

Simulado interativo com 200 questões comentadas de múltipla escolha (a–e), no estilo das provas da disciplina. Cada questão tem uma ficha de caderno de erros.

Na página inicial há dois botões: **Prova 2** (Microeconomia) e **Prova 3** (Macroeconomia). Cada prova guarda o seu progresso.

### Prova 2 · Microeconomia

| Assunto | Questões |
|---|---|
| Teoria do consumo (cestas, restrição orçamentária, preferências, curvas de indiferença, TMS) | 32 |
| Teoria da produção (função de produção, curto e longo prazo, PT, Pme, Pmg, lei dos rendimentos, rendimentos de escala) | 31 |
| Teoria dos custos (CFT, CVT, custos médios, CMg, curto e longo prazo) | 24 |
| Maximização de lucros (LT, RT, RMg, condição RMg = CMg) | 13 |

### Prova 3 · Macroeconomia

| Assunto | Questões |
|---|---|
| Fluxo circular da renda | 28 |
| Fluxo real e fluxo nominal | 20 |
| Agregados macroeconômicos (produto, renda, despesa) | 32 |
| Investimento e poupança agregada | 20 |

Fontes: Vasconcellos, *Economia Micro e Macro* (caps. 5 a 10) e as provas antigas usadas como modelo de estilo.

## Atualizar

As questões ficam em `data/<assunto>.json` (1º lote) e `data/<assunto>-b.json` (2º lote) para a Prova 2; `data/p3-*.json` para a Prova 3 (figura do fluxo circular em `data/p3-figuras.json`). As provas e seus arquivos ficam em `PROVAS`, no `tools/build.py`. Todas foram conferidas no NotebookLM. Depois de editar, rode na raiz:

    python3 tools/build.py

Isso gera `index.html` e `data/questoes.json`.
