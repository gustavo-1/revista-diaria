# Revista diária personalizada

Uma revista de tecnologia feita por agentes de IA para **um leitor só**, publicada todo dia útil numa página interativa. Não é um noticiário: cada edição escolhe poucas coisas, explica direito e conecta com o que o leitor já sabe.

Este repositório tem tudo o que a rotina usa: a página leitora, o script determinístico da redação, o registro de fontes testadas, o prompt do editor e uma edição de exemplo. A configuração de exemplo foi feita para um desenvolvedor Salesforce com formação em Ciência da Computação; ajuste ao seu leitor.

## Como funciona

```
sortear ──► 4 repórteres em paralelo (cegos ao histórico) ──► seleção em portfólio
   │            + repórter de território nos dias de expansão          │
   │                                                                   ▼
plano_do_dia.json                                   dedup (só agora o histórico)
                                                                       │
publicar ◄── fechar ◄── verificador independente ◄── validar + testar ◄┘
```

- **Descoberta cega ao histórico.** Os repórteres não veem edições antigas; o passado só entra no filtro de repetição, via script, para cortar o mesmo item.
- **Sem grade fixa.** Poucas metas numa janela móvel de edições e um lembrete de áreas esquecidas.
- **Territórios de expansão.** Duas vezes por semana, um campo fora da zona de conforto, em temporadas de três episódios (intuição → mecanismo com código → paper ou fronteira) e excursões avulsas.
- **Checagem de forma.** O validador compara a estrutura de cada edição com a das últimas sete, para a revista não virar fórmula.
- **Verificação independente.** Um segundo agente confere fatos, figuras, quiz e o desafio antes de publicar.

## Estrutura

| Caminho | O que é |
|---|---|
| `pagina/index.html` | Página leitora: capa em faixa, sumário, desafio em Python no navegador (Pyodide), quiz, gráficos, diagramas Mermaid, passo a passo, notas de margem, retorno do leitor e pedidos de pauta. |
| `memoria/redacao.py` | Script da redação: `sortear`, `dedup`, `validar`, `testar`, `imagem`, `fechar`. |
| `memoria/fontes.json` | Registro de fontes com método de acesso testado, cadência e saúde. |
| `memoria/estado.json`, `agenda.json`, `conceitos.json`, `meses.json` | Estado inicial vazio. |
| `prompt/prompt-editor.md` | Prompt da tarefa agendada, com marcadores `{...}` para preencher. |
| `exemplo/edicoes/` | Uma edição completa de exemplo, com os testes do desafio. |

## Como montar a sua

1. **Personalize.** No prompt, preencha `{NOME_DO_LEITOR}` e `{DESCRICAO_DO_LEITOR}` e revise as partes específicas do exemplo (a seção "Salesforce na prática" e os briefings). No script, ajuste `TERRITORIOS`, `TRILHA_SF`, `AREAS` e `METAS_JANELA`. No registro, troque as fontes da área principal pelas do seu leitor e teste cada uma.
2. **Publique a página** como artefato no Claude a partir de arquivos, com esta estrutura:
   `index.html`, `meses.json`, `edicoes/AAAA-MM/...` e `memoria/` (o script vai como `memoria/redacao.py.txt`, porque o artefato não serve `.py`). Declare um banco com as coleções `sinais` e `pedidos` (leitura para quem vê, escrita só para o dono).
3. **Preencha** `{SLUG_DO_ARTEFATO}` e `{URL_DO_ARTEFATO}` no prompt.
4. **Teste uma edição** numa conversa, seguindo o prompt, e peça uma revisão a um subagente que não participou.
5. **Crie a tarefa agendada** com o prompt (por exemplo, dias úteis de manhã) e confira se a primeira execução publicou.

Se você tem a skill `revista-diaria-personalizada`, peça ao Claude para montar a revista a partir deste repositório: ela conduz a entrevista e os passos acima.

## Comandos do script

Rode a partir da pasta que espelha o artefato:

```bash
python3 memoria/redacao.py sortear [--data AAAA-MM-DD]       # plano do dia
python3 memoria/redacao.py dedup cand.json                    # compara candidatos com o histórico
python3 memoria/redacao.py validar edicoes/AAAA-MM/AAAA-MM-DD.html
python3 memoria/redacao.py testar edicoes/AAAA-MM/AAAA-MM-DD.html solucao.py
python3 memoria/redacao.py imagem <url raw.githubusercontent.com> <nome-curto>
python3 memoria/redacao.py fechar entrada.json                # índice, estado, fontes e agenda
```

## Limites conhecidos

- No ambiente da rotina, o shell só alcança npm, PyPI e raw.githubusercontent.com. Por isso imagens reais só vêm de repositórios do GitHub com licença aberta (o script confere); o resto é redesenhado.
- O YouTube não é legível por agentes: vídeos são confirmados pelo site do canal ou por busca.
- Cada edição usa um editor (Opus) e de 5 a 6 subagentes (Sonnet). O caderno de bordo de cada execução registra o consumo de tokens.
- Página pública: nada pessoal no texto, e a publicação precisa de `shared_live` e `artifact_title`.

## Licença

MIT. Veja `LICENSE`.
