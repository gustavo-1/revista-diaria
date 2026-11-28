# Componentes e convenções do fragmento HTML do Compilado

Leia este arquivo só no passo 6 (redação), uma vez.

## Convenções do fragmento HTML

Sem `<style>`, `<iframe>`, `<video>` ou formulários. `<script>` só como dados (`type="application/json"`, classe `runner-dados`, `quiz-dados` ou `grafico-dados`). `<img>` só dentro de `<figure class="imagem">`, gerado pelo script de imagem. Links só `https://` ou `#e-AAAA-MM-DD`. Dentro de `<pre>`, escape `<`, `>` e `&`. SVG inline é permitido: `viewBox`, texto com `font-size` de pelo menos 18 em unidades do viewBox, cores `var(--c1)` a `var(--c4)`, `var(--ink)` e `var(--rule)`, `<title>` nos grupos.

```
<article class="ed" data-id="AAAA-MM-DD">
<header class="capa">
  <p class="rubrica">Rubrica · tema</p>
  <h1>Manchete</h1>
  <p class="linha-fina">Uma ou duas frases.</p>
  [opcional: <aside class="nota"> de prazo; figura de capa]
</header>
<section class="sec" id="id-unico" data-secao="Nome da seção" data-peso="leve|medio|denso" [atributos de território]>
  <p class="rubrica">Nome da seção</p>
  <h2>Título que afirma algo</h2>
  … <p>, <h3>, <ul>/<ol>, <pre><code>…</code></pre>, componentes …
  [só com ação concreta: <div class="acao"><strong>O que fazer com isso:</strong> …</div>]
  <p class="fontes">Fontes: <a href="https://…">Nome</a> · <a href="https://…">Nome</a></p>
</section>
…
</article>
```

A página põe a capa numa faixa larga com chamadas para três seções, recolhe as fontes, marca a leitura pela rolagem e acrescenta sumário, minutos, botões de copiar, de retorno e a caixa de pedidos. Componentes básicos: `<span class="st ga|beta|preview|anuncio">`; `<aside class="nota">`; `<p class="obs">`; tabelas `<div class="scroll"><table class="dados stack">` (números em `<td class="n">`); `<ul class="agenda"><li><time>…</time><div>…</div></li></ul>`; `<ul class="check">`; `<ul class="notas">`; `<details class="dica">`; `<details class="solucao">`.

## Componentes

**Desafio executável (todo dia).** O leitor escreve a solução e roda contra os testes (Python por padrão; `data-lang="javascript"` também funciona). O código inicial traz a assinatura e um esqueleto, nunca a solução. No fragmento ficam 1 a 3 exemplos e os testes ocultos pequenos (casos de borda); os testes grandes, inclusive pelo menos um no tamanho máximo das restrições, vão para `edicoes/AAAA-MM/AAAA-MM-DD-testes.json` (`{"ocultos": [...]}`), ligado por `data-testes`. As restrições do enunciado são honestas: só prometa o tamanho que os testes cobrem. `esperado` é JSON (tuplas viram listas); `"tol"` para números reais. A solução comentada fica num `<details class="solucao">` logo depois.
```
<div class="runner" data-lang="python" data-func="nome_da_funcao" data-testes="edicoes/AAAA-MM/AAAA-MM-DD-testes.json">
  <script type="application/json" class="runner-dados">{"exemplos":[{"args":[[3,1,2],4],"esperado":2}],"ocultos":[{"args":[[],4],"esperado":0},{"args":[[5],4],"esperado":0}]}</script>
  <pre class="runner-inicial"><code>def nome_da_funcao(a, k):
    # escreva sua solução
    return 0</code></pre>
</div>
```

**Quiz (todo dia, 3 ou 4 perguntas).** Testa compreensão, não memória de detalhe: pelo menos uma pergunta de cenário ("o que acontece se…"), perguntas de seções diferentes, distratores que são erros plausíveis, opções de tamanho parecido e a certa nem sempre a mais longa. Com `conceito_para_revisao_no_quiz`, inclua uma pergunta sobre ele com `"revisao": true`.
```
<div class="quiz"><script type="application/json" class="quiz-dados">{"titulo":"Teste rápido","perguntas":[{"p":"Pergunta?","opcoes":["A","B","C"],"certa":1,"explica":"Por que B está certa.","revisao":false}]}</script></div>
```

**Gráfico interativo** (tooltip, legenda e "ver os dados"). Tipos: `linha` (pontos `[x, y]`), `dispersao` (pontos `[x, y, "rótulo"]`) e `barras` (`categorias` + `valores`). Até 4 séries, dados reais e citados, sem misturar no mesmo eixo grandezas de escalas muito diferentes.
```
<figure class="grafico"><script type="application/json" class="grafico-dados">{"tipo":"barras","titulo":"Título que diz o achado","x":{"rotulo":"Categoria"},"y":{"rotulo":"Métrica","unidade":""},"categorias":["A","B"],"series":[{"nome":"Série","valores":[1.0,2.0]}]}</script><figcaption>Refeito a partir da Tabela N de Autor et al. (ano). Fonte: <a href="https://…">…</a></figcaption></figure>
```

**Paper** (3 por semana, densidade variada). Ficha, problema, ideia central com o momento de intuição, resultado, limitações e "se for ler só uma parte, leia…". Mostre a figura que **mais explica** (não a mais famosa) e faça o gráfico do **resultado central**. Paper recente sempre traz sua tabela ou gráfico de resultados. Varie entre clássico, recente e influente, e recente e pouco visto.
```
<aside class="ficha-paper"><p class="ficha-tipo">Tipo · ano</p><h3>Título do paper</h3><p class="autores">Autor et al. · Local ano</p>
  <ul class="ficha-links"><li><a href="https://…">Resumo</a></li><li><a href="https://…">HTML com figuras</a></li><li><a href="https://…">Código</a></li></ul>
  <p class="ficha-meta"><span>Leitura densa</span><span>~40 min para ler o paper</span></p></aside>
<figure class="fig-paper"> …redesenho em HTML (fp-grade, fp-caixa, fp-caixa ac, fp-seta) ou SVG… <figcaption>Redesenho didático da Figura N de Autor et al. (ano). <a href="https://…">Ver a figura original</a></figcaption></figure>
```
Redesenhe para explicar, simplificando e com rótulos em português; nunca copie traço a traço e sempre credite e linke a original.

**Imagem real.** Quando um paper ou projeto tem repositório oficial no GitHub com a figura certa, rode `python3 memoria/redacao.py imagem <url raw.githubusercontent.com> <nome-curto>`. O script confere a licença do repositório (só abertas: MIT, Apache-2.0, BSD, ISC, MPL-2.0, CC-BY, CC0), baixa, converte e imprime o HTML com crédito e licença; complete o texto alternativo e a legenda (o que notar). Nunca fotos de pessoas, logos, capas ou capturas de jogos e filmes. No máximo 3 por edição.

**Diagrama a partir de texto** (Mermaid: `flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `timeline`; ótimo para protocolos, autômatos e fluxos). Rótulos curtos, sem links nem cliques; escape `>` como `&gt;`.
```
<figure class="diagrama"><pre class="mermaid-src">stateDiagram-v2
  [*] --&gt; A
  A --&gt; B: evento</pre><figcaption>O que o diagrama mostra.</figcaption></figure>
```

**Passo a passo** (um mecanismo em quadros que o leitor avança): `<div class="passo-a-passo"><div class="quadro">…</div><div class="quadro">…</div></div>` (de 3 a 8 quadros, cada um com texto curto e, se ajudar, uma tabela ou SVG pequeno).

**Vídeo** (2 por semana, de canais diferentes; prefira os que aprofundam algo da edição). Não dá para embutir.
```
<div class="video"><a class="video-link" href="https://www.youtube.com/watch?v=ID"><span class="video-play" aria-hidden="true"></span><span class="video-meta"><strong>Título do vídeo</strong><span>Canal · 18 min · ano</span></span></a>
  <p>Por que assistir, em uma ou duas frases.</p></div>
```

**Componentes visuais** (use onde explicam melhor que um parágrafo):
```
<aside class="glossario"><b>Termo</b>Definição em uma ou duas frases.</aside>   ← antes do parágrafo que usa o termo; vai para a margem no desktop; até 4 por edição
<ol class="linha-tempo"><li><time>ano</time><b>Marco</b><span>Uma frase.</span></li>…</ol>   ← 3 a 6 marcos
<div class="comparar"><div><h4>Opção A</h4><ul><li>…</li></ul></div><div><h4>Opção B</h4><ul><li>…</li></ul><p class="veredito">Quando usar cada uma.</p></div></div>
<div class="numero"><strong>12×</strong><span>O que o número mede e de onde vem.</span></div>   ← no máximo um por edição
<dl class="ficha-tecnica"><div><dt>Rótulo</dt><dd>Valor</dd></div>…</dl>   ← especificações de ferramenta, linguagem ou hardware
<blockquote class="destaque"><p>Uma frase da própria matéria que resume a ideia.</p></blockquote>   ← nunca citação de terceiros
```
Acrescente `larga` à classe de uma figura, gráfico ou comparação que precise de mais largura: no desktop ela ocupa também a margem.
