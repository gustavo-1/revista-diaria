#!/usr/bin/env python3
"""Ferramentas da redação do Compilado.

Rode a partir da pasta que espelha o artefato (onde estão meses.json, edicoes/ e memoria/).

  python3 memoria/redacao.py sortear            # plano do dia: fontes por grupo, ângulo, formato da capa, ênfase
  python3 memoria/redacao.py dedup cand.json    # compara candidatos com o histórico (só sinaliza; não decide)
  python3 memoria/redacao.py validar edicoes/AAAA-MM/AAAA-MM-DD.html
  python3 memoria/redacao.py fechar entrada.json  # atualiza índice, estado, fontes, conceitos e agenda
  python3 memoria/redacao.py imagem <url raw.githubusercontent.com> <nome-curto> [--data AAAA-MM-DD]
                                                 # baixa uma figura de repositório com licença aberta e gera o HTML
  python3 memoria/redacao.py testar edicoes/AAAA-MM/AAAA-MM-DD.html solucao.py
                                                 # roda a solução contra todos os testes do desafio, sem imprimir os dados

Datas no fuso America/Sao_Paulo. Use --data AAAA-MM-DD para simular outro dia.
"""
import datetime as dt
import difflib
import html.parser
import json
import os
import random
import re
import sys
import unicodedata
import zoneinfo

TZ = zoneinfo.ZoneInfo("America/Sao_Paulo")
AREAS = ["salesforce", "ia-modelos", "academia", "tecnica-ml", "nuvem", "web", "arquitetura",
         "dados-viz", "lgpd-seguranca", "ferramentas", "leitura-longa", "logica", "eventos", "carreira",
         "cultura", "video"]
# Cobertura sem grade fixa: poucas metas numa janela móvel de edições e um lembrete de áreas esquecidas.
JANELA_METAS, METAS_JANELA = 5, {"academia": 3, "video": 2, "cultura": 2}
JANELA_ESQUECIDAS = 10
AREAS_FIXAS = {"salesforce", "logica", "expansao", "eventos"}
TERRITORIOS_POR_SEMANA = 2
EPISODIOS = [
    "episódio 1, intuição: o que é e por que funciona, partindo do que o leitor já sabe",
    "episódio 2, mecanismo: como funciona por dentro, com algo para rodar ou experimentar (o desafio do dia pode vir daqui)",
    "episódio 3, fronteira: o paper fundador ou a pesquisa e o projeto recentes que levam o tema adiante",
    "episódio extra (temporada estendida a pedido do leitor): aprofunde o que mais interessou",
]
# "Salesforce na prática" com progressão: do que ele já faz ao nível de desenvolvedor sênior e arquiteto.
TRILHA_SF = [
    "seletividade de consultas e grandes volumes de dados",
    "Apex assíncrono: Queueable, Batch, Future e Schedulable, e quando usar cada um",
    "limites de governador: por que existem (multitenancy) e padrões para respeitá-los",
    "padrões de trigger: handler, recursão e ordem de execução",
    "segurança no Apex: sharing, CRUD e FLS, with sharing e consultas em modo de usuário",
    "testes de verdade: dados de teste, mocks de callout e a Stub API",
    "integração: REST e SOAP, Named Credentials, Platform Events e Change Data Capture",
    "LWC avançado: comunicação entre componentes, wire versus imperativo e cache do LDS",
    "Flow versus Apex: limites, transações e quando cada um vence",
    "camadas de serviço, seletor e domínio (Apex Enterprise Patterns)",
    "modelagem de dados em escala: skinny tables, Big Objects e objetos externos",
    "identidade e acesso: fluxos OAuth, external client apps e SSO",
    "DevOps na plataforma: pacotes desbloqueados, source tracking e CI",
    "observabilidade: logs, Event Monitoring e tratamento de exceções",
    "multitenancy por dentro: como a plataforma executa o seu código",
]
PWL_TEMAS = ["distributed_systems", "datastores", "concurrency", "computer_architecture", "cryptography",
             "machine_learning", "data_structures", "operating_systems", "security", "bioinformatics",
             "information_theory", "garbage_collection"]

# CONFIGURAÇÃO DE EXEMPLO (leitor desenvolvedor Salesforce com formação em Computação): ajuste TERRITORIOS,
# TRILHA_SF, AREAS e METAS_JANELA ao seu leitor.
# Territórios de expansão: campos fora da zona de conforto do leitor. Os exemplos inspiram, não limitam;
# "portas" partem do que ele já sabe; "degraus" dão progressão quando o território volta.
TERRITORIOS = [
    {"id": "distribuida-paralela", "nome": "computação distribuída e paralela", "peso": 3,
     "portas": ["as integrações e os eventos que ele já faz são sistemas distribuídos",
                "processamento em lote (Batch Apex, Bulk API) já é paralelismo de dados",
                "recursão e funções puras em Python como porta para o paralelismo automático"],
     "exemplos": ["consenso (Paxos, Raft)", "relógios, ordem e causalidade", "CRDTs e software local-first",
                  "MapReduce, Spark e dataflow", "GPUs e CUDA: kernels, warps, memória compartilhada",
                  "Bend e HVM: paralelismo automático com interaction nets", "MPI e supercomputação",
                  "testes de sistemas distribuídos (Jepsen, TLA+)", "filas, cauda de latência e metaestabilidade"],
     "degraus": ["tempo, ordem e falhas", "replicação e consenso", "modelos de consistência e CRDTs",
                 "processamento de dados em massa", "paralelismo em GPU com CUDA",
                 "modelos novos de paralelismo (Bend, HVM, interaction nets)",
                 "verificação e testes de sistemas distribuídos", "desempenho em escala: filas, cauda e metaestabilidade"],
     "fontes": ["jepsen", "brooker", "gpu-mode", "nvidia-blog", "higherorderco", "papers-we-love", "distsys-class",
                "wscad-sbac", "arxiv-sistemas", "explicadores-interativos"]},
    {"id": "teoria", "nome": "teoria da computação", "peso": 2,
     "portas": ["a expressão regular que ele escreve é um autômato finito",
                "fórmulas e consultas têm gramática e passam por um parser",
                "regras de status e aprovações são máquinas de estado"],
     "exemplos": ["autômatos finitos e regex", "gramáticas e parsers", "máquinas de estado na prática",
                  "computabilidade e o problema da parada", "complexidade, P vs NP e reduções",
                  "lógica, provas e verificação formal", "sistemas de tipos"],
     "degraus": ["autômatos finitos e expressões regulares", "gramáticas livres de contexto e parsers",
                 "máquinas de Turing e computabilidade", "complexidade e reduções",
                 "lógica e verificação formal", "tipos e provas (Curry-Howard)"],
     "fontes": ["quanta-cs", "complexity-blog", "arxiv-teoria", "lipics", "explicadores-interativos"]},
    {"id": "bio", "nome": "computação e biologia", "peso": 2,
     "portas": ["alinhar sequências é programação dinâmica, como nos desafios",
                "genômica é um problema de dados em escala",
                "os mesmos transformers que ele estudou leem proteínas e DNA"],
     "exemplos": ["alinhamento de sequências (Needleman-Wunsch, BLAST)", "AlphaFold e estrutura de proteínas",
                  "modelos de linguagem de proteínas e DNA", "DNA como armazenamento de dados",
                  "pipelines de bioinformática", "design de proteínas e biologia sintética com IA"],
     "degraus": ["sequências e alinhamento", "genômica como problema de dados", "estrutura de proteínas e AlphaFold",
                 "modelos de linguagem biológicos", "biologia sintética e design com IA"],
     "fontes": ["quanta-bio", "biorxiv-bioinfo", "arxiv-qbio", "papers-we-love"]},
    {"id": "compiladores", "nome": "linguagens e compiladores", "peso": 1.5,
     "portas": ["o Python que ele usa roda numa máquina virtual de pilha",
                "linters e formatadores são meio compilador"],
     "exemplos": ["lexers, parsers e ASTs", "representações intermediárias e LLVM", "JIT e garbage collection",
                  "WebAssembly", "linguagens novas e por que surgem"],
     "degraus": ["do texto à árvore: lexer e parser", "representações intermediárias e otimização",
                 "máquinas virtuais, JIT e garbage collection", "WebAssembly e compilação para a web"],
     "fontes": ["papers-we-love", "arxiv-teoria", "higherorderco"]},
    {"id": "hardware", "nome": "hardware e arquitetura de computadores", "peso": 1.5,
     "portas": ["por que o mesmo laço fica mais rápido com dados contíguos na memória"],
     "exemplos": ["caches e hierarquia de memória", "pipeline e previsão de desvio", "SIMD",
                  "aceleradores de IA (GPU, TPU, NPU)", "RISC-V", "energia e computação"],
     "degraus": ["hierarquia de memória e caches", "paralelismo dentro do núcleo: pipeline e SIMD",
                 "aceleradores (GPU, TPU, NPU)", "arquiteturas abertas (RISC-V)"],
     "fontes": ["nvidia-blog", "hackaday", "gpu-mode"]},
    {"id": "cripto", "nome": "criptografia", "peso": 1,
     "portas": ["o HTTPS e o OAuth que ele usa todo dia"],
     "exemplos": ["funções de hash", "assinaturas digitais", "TLS por dentro", "criptografia pós-quântica",
                  "provas de conhecimento zero"],
     "degraus": ["hash e integridade", "chaves públicas e assinaturas", "TLS por dentro", "o que muda com computadores quânticos"],
     "fontes": ["cloudflare", "quanta-cs"]},
    {"id": "so-redes", "nome": "sistemas operacionais e redes", "peso": 1,
     "portas": ["o que acontece entre um fetch() e a resposta"],
     "exemplos": ["processos, threads e escalonadores", "memória virtual", "TCP, QUIC e HTTP/3", "eBPF", "DNS por dentro"],
     "degraus": ["processos e memória virtual", "concorrência no sistema operacional", "a pilha de rede", "observabilidade com eBPF"],
     "fontes": ["cloudflare", "brooker"]},
    {"id": "grafica", "nome": "computação gráfica e motores de jogos", "peso": 1,
     "portas": ["os jogos que ele joga são simulações em tempo real"],
     "exemplos": ["rasterização e shaders", "ray tracing", "física de jogos", "procedural generation", "netcode de jogos online"],
     "degraus": ["como um quadro é desenhado", "shaders", "ray tracing", "simulação e física"],
     "fontes": ["gamedev-engines", "nvidia-blog"]},
    {"id": "quantica", "nome": "computação quântica", "peso": 1,
     "portas": ["álgebra linear que ele já usou em ML"],
     "exemplos": ["qubits e portas", "algoritmo de Shor e Grover", "correção de erros quânticos", "hardware quântico hoje"],
     "degraus": ["qubits como vetores", "circuitos e portas", "algoritmos que dão vantagem", "correção de erros"],
     "fontes": ["quanta-cs", "arxiv-teoria"]},
    {"id": "livre", "nome": "território livre", "peso": 1.5,
     "portas": ["parta de algo que ele já domina (Python, SQL, ML, integrações) e atravesse para o campo novo"],
     "exemplos": ["um campo vizinho de qualquer território acima, ou de uma ciência próxima (física, linguística, economia, neurociência), que ainda não apareceu"],
     "degraus": [],
     "fontes": ["quanta-cs", "hn-show", "papers-we-love", "explicadores-interativos"]},
]

# Conferências e simpósios por mês típico (confirme datas e prêmios na busca). Servem para descoberta:
# prêmios de melhor artigo, artigos aceitos e palestras gravadas de eventos que acabaram de acontecer.
CONFERENCIAS = [
    ("POPL", "linguagens", [1]), ("PPoPP", "paralelismo", [2, 3]), ("EuroSys", "sistemas", [3, 4]),
    ("ASPLOS", "arquitetura", [3, 4]), ("NSDI", "redes e sistemas distribuídos", [4]), ("ICLR", "ML", [4, 5]),
    ("CHI", "IHC", [4, 5]), ("ICSE", "engenharia de software", [4, 5]), ("RECOMB", "biologia computacional", [4, 5]),
    ("SBRC", "redes (Brasil)", [5]), ("STOC", "teoria", [6]), ("PLDI", "linguagens", [6]), ("CVPR", "visão", [6]),
    ("SIGMOD", "bancos de dados", [6]), ("PODC", "computação distribuída", [6, 7]), ("HPDC", "computação paralela", [6, 7]),
    ("OSDI", "sistemas", [7]), ("ICML", "ML", [7]), ("CSBC", "SBC (Brasil)", [7]), ("ISMB", "bioinformática", [7]),
    ("CAV", "verificação", [7]), ("ICALP", "teoria", [7]), ("ACL", "PLN", [7, 8]), ("KDD", "dados", [8]),
    ("SIGGRAPH", "computação gráfica", [8]), ("VLDB", "bancos de dados", [8, 9]), ("SIGCOMM", "redes", [8, 9]),
    ("SBBD", "bancos de dados (Brasil)", [9, 10]), ("SBES", "engenharia de software (Brasil)", [9, 10]),
    ("SBSeg", "segurança (Brasil)", [9]), ("BRACIS", "IA (Brasil)", [9, 10, 11]), ("DISC", "computação distribuída", [10]),
    ("SOSP", "sistemas", [10]), ("WSCAD/SSCAD", "alto desempenho (Brasil)", [10]), ("SBAC-PAD", "arquitetura e alto desempenho", [10, 11]),
    ("FOCS", "teoria", [10, 11]), ("SBGames", "jogos (Brasil)", [10, 11]), ("ENIAC/KDMiLe", "IA e dados (Brasil)", [10, 11]),
    ("EMNLP", "PLN", [11]), ("SC", "supercomputação", [11]), ("STIL", "PLN (Brasil)", [11]), ("NeurIPS", "ML", [12]),
]

TIPOS_PAPER = [
    "clássico: um artigo fundador, de qualquer ano, que ainda molda a área (ex.: arquiteturas, algoritmos, sistemas)",
    "recente e influente: dos últimos 12 meses, muito citado, discutido ou adotado",
    "recente e pouco visto: dos últimos 6 meses, sólido e com pouco alcance (conferências, workshops, periódicos, inclusive brasileiros)",
]
FORMATOS = [
    "explicador (o que é, como funciona, quando usar)",
    "tutorial passo a passo com código que roda",
    "comparação honesta entre duas ou três abordagens",
    "estudo de caso ou post-mortem de um incidente real",
    "por dentro: como algo funciona internamente",
    "linha do tempo: como chegamos até aqui",
    "perguntas e respostas (entrevista com um paper, release ou ferramenta)",
    "mito vs. fato",
    "anti-padrão → padrão",
    "mini-projeto para o fim de semana",
    "visual primeiro: uma figura ou animação explica, o texto acompanha",
    "debate: dois lados de uma decisão técnica, com os melhores argumentos de cada um",
]
ANGULOS = [
    "um fundamento clássico (paper, ideia ou algoritmo antigo) que continua decisivo hoje",
    "por dentro de algo que ele usa todo dia sem ver",
    "um incidente real e a lição de engenharia que ele deixa",
    "uma pesquisa brasileira que merece mais atenção",
    "um tema da graduação em Computação que mudou bastante desde então",
    "um projeto open source em ascensão e por que está crescendo",
    "ofício e carreira técnica (concreto, sem autoajuda)",
    "segurança no dia a dia de quem desenvolve",
    "a matemática ou a estatística por trás de algo prático",
    "uma ferramenta de linha de comando ou de produtividade que economiza horas",
    "como outra plataforma resolve um problema que o Salesforce também resolve",
    "um pedaço de história da computação com lição atual",
    "algo que é moda agora, examinado com ceticismo",
    "um conceito de outra área (banco de dados, redes, sistemas distribuídos, compiladores) que explica algo do dia a dia",
    "uma ideia bonita da Computação, sem precisar de aplicação imediata",
    "um número surpreendente e de onde ele vem",
    "o lado de quem constrói: como uma equipe de engenharia de fora decidiu algo difícil",
    "um bug ou limite famoso e o que ele ensina sobre o sistema",
]


def hoje(args):
    if "--data" in args:
        return dt.date.fromisoformat(args[args.index("--data") + 1])
    return dt.datetime.now(TZ).date()


def ler(caminho, padrao=None):
    if not os.path.exists(caminho):
        return padrao
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def gravar(caminho, dados):
    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
        f.write("\n")


def semana_iso(d):
    a, s, _ = d.isocalendar()
    return f"{a}-W{s:02d}"


def mes(d):
    return d.strftime("%Y-%m")


def mes_anterior(d):
    return (d.replace(day=1) - dt.timedelta(days=1)).strftime("%Y-%m")


# ---------------------------------------------------------------- sortear
def _classico_pwl(rnd):
    """Sorteia um paper clássico de um tema do Papers We Love (rede do GitHub; falha em silêncio)."""
    import subprocess
    tema = rnd.choice(PWL_TEMAS)
    url = f"https://raw.githubusercontent.com/papers-we-love/papers-we-love/main/{tema}/README.md"
    try:
        r = subprocess.run(["curl", "-sfL", "--max-time", "8", url], capture_output=True, text=True, timeout=12)
        itens = re.findall(r"^\*\s+(?:\[:scroll:\]\([^)]*\)\s*)?\[([^\]]+)\]\((https?://[^)\s]+)\)", r.stdout, flags=re.M)
    except Exception:
        return None
    if not itens:
        return None
    titulo, link = rnd.choice(itens)
    return {"tema": tema, "titulo": titulo, "link_da_lista": link,
            "nota": "sugestão sorteada do Papers We Love: confirme autores, ano e local na fonte; o link da lista pode estar quebrado"}


def _plano_territorio(estado, rnd, por_id):
    campos = ("id", "nome", "area", "acesso", "url", "busca", "tipo", "saude", "nota")
    por_t = {x["id"]: x for x in TERRITORIOS}
    fontes_de = lambda t: [{k: por_id[i].get(k) for k in campos} for i in t["fontes"]
                           if i in por_id and por_id[i].get("saude") != "morta"]
    base = lambda t: {"id": t["id"], "nome": t["nome"], "porta_sugerida": rnd.choice(t["portas"]),
                      "exemplos_para_inspirar_nao_limitar": t["exemplos"], "fontes": fontes_de(t)}
    temp = estado.get("temporada") or {}
    if temp.get("territorio") in por_t and not temp.get("fim"):
        t = por_t[temp["territorio"]]
        ep = temp.get("episodio", 0) + 1
        n = t["degraus"].index(temp["degrau"]) + 1 if temp.get("degrau") in t["degraus"] else 0
        return {"modo": "temporada", **base(t), "degrau": temp.get("degrau"), "degrau_numero": n, "total_degraus": len(t["degraus"]),
                "episodio": ep, "episodios_na_temporada": temp.get("total", 3), "foco_do_episodio": EPISODIOS[min(ep, 4) - 1],
                "episodios_anteriores": temp.get("episodios", [])}
    recentes = estado.get("territorios_recentes", [])[-2:]
    cands = [x for x in TERRITORIOS if x["id"] not in recentes and x["id"] != "livre"]
    if estado.get("proximo_slot") == "excursao":
        t = por_t["livre"] if rnd.random() < 0.25 else rnd.choices(cands, weights=[x["peso"] for x in cands])[0]
        return {"modo": "excursao", **base(t),
                "foco": "peça única e autocontida: uma visita a um tema do território, ou a um campo fora do mapa no território livre"}
    t = rnd.choices(cands, weights=[x["peso"] for x in cands])[0]
    passo = estado.get("trilhas", {}).get(t["id"], 0)
    k = passo % len(t["degraus"])
    return {"modo": "temporada", **base(t), "degrau": t["degraus"][k], "degrau_numero": k + 1, "total_degraus": len(t["degraus"]),
            "degraus_ja_cobertos": t["degraus"][:passo], "episodio": 1, "episodios_na_temporada": 3,
            "foco_do_episodio": EPISODIOS[0], "episodios_anteriores": []}


def sortear(args):
    d = hoje(args)
    rnd = random.Random(d.isoformat())
    fontes = ler("memoria/fontes.json")["fontes"]
    estado = ler("memoria/estado.json", {})
    semana = semana_iso(d)
    areas_semana = estado.get("areas_semana", {}) if estado.get("semana") == semana else {}

    # rotação: conta desde a última varredura (não só desde o último uso); fonte que quase nunca rende dorme
    grupos, por_id = {}, {f["id"]: f for f in fontes}
    for f in fontes:
        if f.get("saude") == "morta" or f.get("grupo") == "territorio":
            continue
        ref = f.get("ultima_varredura") or f.get("ultimo_uso")
        dias = (d - dt.date.fromisoformat(ref)).days if ref else 999
        cad = max(1, f.get("cadencia_dias", 7))
        var, ren = f.get("varreduras", 0), f.get("rendeu", 0)
        if var >= 6 and ren / var < 0.15:
            cad *= 3
        f["_score"] = dias / cad + rnd.random() * 0.3
        grupos.setdefault(f["grupo"], []).append(f)

    plano_fontes = {}
    for g, lst in grupos.items():
        lst.sort(key=lambda f: f["_score"], reverse=True)
        escolhidas = [f for f in lst if f["_score"] >= 1][:5]
        if len(escolhidas) < 3:
            escolhidas = lst[:3]
        resto = [f for f in lst if f not in escolhidas]
        if resto:  # uma fonte coringa, sorteada com peso pelo tempo sem varredura
            escolhidas.append(rnd.choices(resto, weights=[f["_score"] + 0.5 for f in resto])[0])
        plano_fontes[g] = [
            {k: f.get(k) for k in ("id", "nome", "area", "acesso", "url", "busca", "tipo", "saude", "nota")}
            for f in escolhidas
        ]

    recentes_f = estado.get("formatos_capa_recentes", [])[-3:]
    formato = rnd.choice([x for x in FORMATOS if x not in recentes_f] or FORMATOS)
    recentes_a = estado.get("angulos_recentes", [])[-6:]
    angulo = rnd.choice([x for x in ANGULOS if x not in recentes_a] or ANGULOS)

    dia = d.weekday()
    recentes_ed = estado.get("areas_recentes", [])
    cont = {}
    for e in recentes_ed[-JANELA_METAS:]:
        for a in e.get("areas", []):
            cont[a] = cont.get(a, 0) + 1
    faltam = {a: m - cont.get(a, 0) for a, m in METAS_JANELA.items() if cont.get(a, 0) < m}
    vistas = {a for e in recentes_ed[-JANELA_ESQUECIDAS:] for a in e.get("areas", [])}
    ausentes = [a for a in AREAS if a not in AREAS_FIXAS and a not in vistas] if len(recentes_ed) >= 3 else []
    paper = TIPOS_PAPER[estado.get("paper_ciclo", 0) % len(TIPOS_PAPER)]
    # revisão espaçada: um conceito ensinado há 5 dias ou mais, sorteado
    log = (ler("memoria/conceitos.json", {}) or {}).get("conceitos", {}).get("_log", [])
    antigos = [c for c in log if c.get("edicao") and (d - dt.date.fromisoformat(c["edicao"])).days >= 5]
    revisao = rnd.choice(antigos) if antigos else None

    # território de expansão: 2 por semana útil, garantidos até sexta; no fim de semana, às vezes
    falta_t = max(0, TERRITORIOS_POR_SEMANA - areas_semana.get("expansao", 0))
    chance = falta_t / (5 - dia) if dia <= 4 else 0.3
    territorio = _plano_territorio(estado, rnd, por_id) if rnd.random() < chance else None
    if territorio:  # a fonte do território fica só com o repórter de território
        ids_t = {f["id"] for f in territorio["fontes"]}
        plano_fontes = {g: [f for f in lst if f["id"] not in ids_t] for g, lst in plano_fontes.items()}

    # conferências que provavelmente aconteceram nos últimos dois meses (descoberta acadêmica)
    meses_rec = {((d.month - k - 1) % 12) + 1 for k in ((0, 1, 2) if d.day >= 20 else (1, 2))}
    confs = [{"evento": n, "area": a} for n, a, ms in CONFERENCIAS if meses_rec & set(ms)]
    rnd.shuffle(confs)
    classico = _classico_pwl(rnd) if paper.startswith("clássico") else None

    # perfil do leitor: reescrito a cada 7 dias a partir dos sinais
    perfil_at = None
    if os.path.exists("memoria/perfil_leitor.md"):
        m = re.search(r"^atualizado:\s*(\d{4}-\d{2}-\d{2})", open("memoria/perfil_leitor.md", encoding="utf-8").read(), re.M)
        perfil_at = m.group(1) if m else None
    revisar_perfil = perfil_at is None or (d - dt.date.fromisoformat(perfil_at)).days >= 7
    curtas = [x for x in estado.get("edicoes_curtas", []) if (d - dt.date.fromisoformat(x)).days < 7]

    plano = {
        "data": d.isoformat(),
        "dia_da_semana": ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"][dia],
        "proximo_numero": estado.get("ultima_edicao", {}).get("numero", -1) + 1,
        "lembretes_de_cobertura": {"faltam_nas_ultimas_5_edicoes": faltam, "areas_ausentes_ha_10_edicoes": ausentes},
        "formato_sugerido_para_a_capa": formato,
        "angulo_surpresa_do_dia": {"texto": angulo, "reporter": rnd.choice(sorted(plano_fontes))},
        "se_houver_paper_hoje_prefira": paper,
        "classico_sorteado": classico,
        "salesforce_na_pratica_sugestao": TRILHA_SF[estado.get("trilha_sf", 0) % len(TRILHA_SF)],
        "conceito_para_revisao_no_quiz": revisao,
        "territorio_de_expansao_hoje": territorio,
        "conferencias_recentes_para_descoberta": confs[:5],
        "perfil_do_leitor": {"atualizado": perfil_at, "revisar_hoje": revisar_perfil},
        "edicoes_curtas_nos_ultimos_7_dias": len(curtas),
        "fontes_para_varrer_por_grupo": plano_fontes,
    }
    varridas = [f["id"] for lst in plano_fontes.values() for f in lst] + [f["id"] for f in (territorio or {}).get("fontes", [])]
    gravar("plano_do_dia.json", {"data": d.isoformat(), "varridas": varridas})
    print(json.dumps(plano, ensure_ascii=False, indent=1))


# ---------------------------------------------------------------- dedup
STOP = set("""a o as os de da do das dos e em no na nos nas um uma para por com que como sem ao aos
the of and to in on for with a an is are how what why new novo nova sobre entre mais seu sua""".split())


def tokens(txt):
    txt = unicodedata.normalize("NFKD", (txt or "").lower())
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    brutos = re.findall(r"[a-z0-9][a-z0-9.+#'-]*", txt)
    partes = [p for t in brutos if "-" in t for p in t.split("-")]
    return {t for t in brutos + partes if len(t) > 2 and t not in STOP}


def url_norm(u):
    u = (u or "").lower().strip()
    u = re.sub(r"^https?://(www\.)?", "", u)
    u = re.sub(r"[?#].*$", "", u)
    return u.rstrip("/")


def cabeca(txt):
    """Núcleo de um título: o trecho antes de parêntese, dois-pontos, ponto e vírgula ou travessão."""
    return re.split(r"[(:;—–]| - ", txt or "", maxsplit=1)[0]


def parecido(a, b):
    """Semelhança entre o candidato `a` e o item antigo `b` (0 a 1)."""
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    jac = len(ta & tb) / len(ta | tb)
    seq = difflib.SequenceMatcher(None, " ".join(sorted(ta)), " ".join(sorted(tb))).ratio()
    # o núcleo do item antigo inteiro aparece no candidato? (ex.: "Slope chart" em "Slope chart: antes e depois")
    hb = tokens(cabeca(b))
    nucleo = len(hb & ta) / len(hb) if len(hb) >= 2 else 0
    # quase todo o candidato está contido no item antigo?
    contido = len(ta & tb) / len(ta) if len(ta) >= 3 else 0
    return max(jac, seq * 0.9, nucleo * 0.9, contido * 0.75)


RELEASE = re.compile(r"^(winter|spring|summer)-?\d{2}$")


def especificas(tags):
    """Tags que nomeiam uma entidade concreta (modelo, versão, produto numerado): têm dígito
    e não são só o nome de uma release da Salesforce, que serve de contexto e não de assunto."""
    out = set()
    for tg in tags or []:
        tg = tg.strip().lower()
        if re.search(r"\d", tg) and not RELEASE.match(tg):
            out.add(tg)
    return out


def historico(d, n_meses=2):
    itens, m = [], d
    for _ in range(n_meses):
        idx = ler(f"edicoes/{mes(m)}/indice.json", [])
        for e in idx:
            for p in e.get("pauta", []):
                itens.append({"edicao": e["id"], "t": p.get("t", ""), "u": p.get("u", ""), "k": p.get("k", [])})
        m = dt.date.fromisoformat(mes_anterior(m) + "-01")
    return itens


def dedup(args):
    d = hoje(args)
    cands = ler(args[0])
    hist = historico(d)
    conceitos = ler("memoria/conceitos.json", {}).get("conceitos", {})
    saida = []
    for c in cands:
        alvo = c.get("titulo", "") + " " + " ".join(c.get("tags", []))
        achados = []
        for h in hist:
            if c.get("url") and url_norm(c["url"]) == url_norm(h["u"]):
                achados.append({"motivo": "mesma URL", "edicao": h["edicao"], "item": h["t"]})
                continue
            comuns = especificas(c.get("tags", [])) & especificas(h["k"])
            if comuns:
                achados.append({"motivo": "mesma entidade específica (" + ", ".join(sorted(comuns)) + ")",
                                "edicao": h["edicao"], "item": h["t"]})
                continue
            s = parecido(alvo, h["t"] + " " + " ".join(h["k"]))
            if s >= 0.55:
                achados.append({"motivo": f"tema parecido ({s:.2f})", "edicao": h["edicao"], "item": h["t"]})
        for cat, lst in conceitos.items():
            if cat.startswith("_"):
                continue
            for item in lst:
                s = parecido(alvo, item)
                if s >= 0.6:
                    achados.append({"motivo": f"conceito já ensinado em '{cat}' ({s:.2f})", "item": item})
        saida.append({"titulo": c.get("titulo"), "status": "possivel_repeticao" if achados else "novo",
                      "semelhantes": achados[:4]})
    print(json.dumps(saida, ensure_ascii=False, indent=1))



# ---------------------------------------------------------------- forma (vícios de estilo)
def _limpo(s):
    s = re.sub(r"<script.*?</script>|<svg.*?</svg>|<pre.*?</pre>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return html.unescape(re.sub(r"\s+", " ", s)).strip()


def forma_de(txt):
    """Resumo da FORMA de uma edição (não do conteúdo): ordem das seções, molde dos títulos,
    quantidade de quadros de ação, pontes explícitas com CRM, aberturas, canais de vídeo e domínios."""
    secs = re.findall(r'<section[^>]*data-secao="([^"]+)"[^>]*>(.*?)</section>', txt, flags=re.S)
    titulos = [_limpo(x) for x in re.findall(r"<h[12][^>]*>(.*?)</h[12]>", txt, flags=re.S)]
    aberturas, pontes = [], 0
    h1 = _limpo((re.search(r"<h1[^>]*>(.*?)</h1>", txt, flags=re.S) or [None, ""])[1])
    sf = re.compile(r"\bCRM\b|Salesforce")
    for i, (nome, corpo) in enumerate(secs):
        h2 = _limpo((re.search(r"<h2[^>]*>(.*?)</h2>", corpo, flags=re.S) or [None, ""])[1])
        assunto_sf = ("salesforce" in nome.lower() or sf.search(h2) or (i == 0 and sf.search(h1))
                      or re.search(r"teste|quiz|notas", nome.lower()))
        m = re.search(r"</h2>\s*(?:<aside.*?</aside>\s*)?<p>(.*?)</p>", corpo, flags=re.S)
        if m:
            aberturas.append(" ".join(_limpo(m.group(1)).lower().split()[:3]))
        if not assunto_sf and sf.search(_limpo(corpo)):
            pontes += 1
    canais = [c.split(" · ")[0].strip() for c in
              re.findall(r'class="video-meta"><strong>.*?</strong><span>(.*?)</span>', txt, flags=re.S)]
    doms = {}
    for u in re.findall(r'href="https://([^/"]+)', txt):
        u = u.lower().removeprefix("www.")
        doms[u] = doms.get(u, 0) + 1
    return {"ordem": [n for n, _ in secs],
            "titulos_dois_pontos": round(sum(":" in x for x in titulos) / max(1, len(titulos)), 2),
            "acoes": txt.count('class="acao"'), "pontes_crm": pontes,
            "aberturas": aberturas, "canais": canais,
            "dominio_top": max(doms, key=doms.get) if doms else None,
            "dominio_top_parte": round(max(doms.values()) / sum(doms.values()), 2) if doms else 0}


def formas_recentes(ate_id, n=7):
    d = dt.date.fromisoformat(ate_id)
    itens = []
    for m in (mes(d), mes(d.replace(day=1) - dt.timedelta(days=1))):
        for e in ler(f"edicoes/{m}/indice.json", []):
            if e.get("forma") and e["id"] < ate_id:
                itens.append(e)
    itens.sort(key=lambda e: e["id"], reverse=True)
    return [e["forma"] for e in itens[:n]]


def avisos_de_forma(f, antigas):
    av = []
    if f["pontes_crm"] > 2:
        av.append(f"forma: {f['pontes_crm']} seções fora de Salesforce puxam o assunto para CRM/Salesforce (máximo 2; nenhuma nas leves)")
    if f["acoes"] > 5:
        av.append(f"forma: {f['acoes']} quadros 'O que fazer'; use só onde houver ação concreta")
    if not antigas:
        return av
    iguais = sum(1 for a, b in zip(f["ordem"], antigas[0].get("ordem", [])) if a == b)
    if iguais >= 3:
        av.append(f"forma: {iguais} seções na mesma posição da edição anterior; mude a ordem")
    media = sum(a.get("titulos_dois_pontos", 0) for a in antigas) / len(antigas)
    if f["titulos_dois_pontos"] > 0.4 and media > 0.4:
        av.append("forma: muitos títulos no molde 'X: Y' de novo; varie (pergunta, afirmação, número, verbo)")
    velhas = {a for x in antigas for a in x.get("aberturas", [])}
    rep = sorted({a for a in f["aberturas"] if a in velhas})
    if rep:
        av.append(f"forma: aberturas de parágrafo já usadas na última semana: {rep}")
    canais_rec = {c for x in antigas[:2] for c in x.get("canais", [])}
    rep_c = sorted(set(f["canais"]) & canais_rec)
    if rep_c:
        av.append(f"forma: canal de vídeo repetido de uma das duas últimas edições: {rep_c}")
    if f["dominio_top_parte"] > 0.3 and f["dominio_top"] == antigas[0].get("dominio_top"):
        av.append(f"forma: {f['dominio_top']} domina os links pela segunda edição seguida")
    return av


# ---------------------------------------------------------------- validar
VOID = {"br", "hr", "img", "input", "meta", "link", "wbr", "source", "area", "col", "path", "circle",
        "line", "rect", "polyline", "polygon", "ellipse", "use", "stop"}
PROIBIDOS = {"style", "iframe", "object", "embed", "link", "form", "video", "audio"}
IMG_SRC = re.compile(r"^edicoes/\d{4}-\d{2}/img/[a-z0-9-]+\.(webp|png|jpe?g)$")
IMG_MAX_KB, IMG_MAX_N = 300, 4
DADOS_OK = {"runner-dados", "quiz-dados", "grafico-dados"}


class Verificador(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pilha, self.erros, self.avisos = [], [], []
        self.secoes, self.sec_atual, self.texto = [], None, []
        self.dentro_pre, self.article_id = 0, None
        self.script_atual, self.blocos_dados = None, []
        self.componentes = {"runner": 0, "quiz": 0, "grafico": 0, "video": 0, "ficha-paper": 0, "fig-paper": 0,
                            "imagem": 0, "glossario": 0, "linha-tempo": 0, "comparar": 0, "numero": 0, "ficha-tecnica": 0,
                            "diagrama": 0, "passo-a-passo": 0}
        self.figura_img, self.imagens = None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        for c in self.componentes:
            if c in classes:
                self.componentes[c] += 1
        if tag == "script":
            cl = next((c for c in classes if c in DADOS_OK), None)
            if a.get("type") != "application/json" or not cl:
                self.erros.append('<script> só é permitido como dados: type="application/json" e classe runner-dados, quiz-dados ou grafico-dados')
            self.script_atual = {"classe": cl, "texto": ""}
        if tag == "section" and a.get("data-peso") not in (None, "leve", "medio", "denso"):
            self.erros.append(f"data-peso inválido: {a.get('data-peso')} (use leve, medio ou denso)")
        if "runner" in classes and not re.fullmatch(r"[A-Za-z_]\w*", a.get("data-func") or ""):
            self.erros.append("runner sem data-func válido (nome da função que o leitor implementa)")
        if "runner" in classes and a.get("data-testes"):
            arq = a["data-testes"]
            if not re.fullmatch(r"edicoes/\d{4}-\d{2}/\d{4}-\d{2}-\d{2}-testes\.json", arq):
                self.erros.append(f"data-testes fora do padrão edicoes/AAAA-MM/AAAA-MM-DD-testes.json: {arq}")
            elif not os.path.exists(arq):
                self.erros.append(f"arquivo de testes não encontrado: {arq}")
            else:
                try:
                    oc = json.load(open(arq, encoding="utf-8")).get("ocultos")
                    if not isinstance(oc, list) or not oc:
                        self.erros.append(f"{arq} precisa de uma lista 'ocultos' não vazia")
                except Exception as e:
                    self.erros.append(f"JSON inválido em {arq}: {e}")
        if tag in PROIBIDOS:
            self.erros.append(f"<{tag}> não é permitido no fragmento")
        if tag == "figure" and "imagem" in classes:
            self.figura_img = {"img": 0, "legenda": "", "links": 0, "em_legenda": False}
        if tag == "figcaption" and self.figura_img is not None:
            self.figura_img["em_legenda"] = True
        if tag == "a" and self.figura_img is not None and self.figura_img["em_legenda"]:
            self.figura_img["links"] += 1
        if tag == "img":
            self._img(a)
        if self.dentro_pre and tag != "code":
            self.erros.append(f"<{tag}> dentro de <pre>: escape < > & no código")
        if tag == "article" and "ed" in (a.get("class") or ""):
            self.article_id = a.get("data-id")
            self.curta = a.get("data-formato") == "curta"
        if tag == "a":
            h = a.get("href") or ""
            if not (h.startswith("https://") or h.startswith("#e-")):
                self.erros.append(f"link fora do padrão (use https:// ou #e-AAAA-MM-DD): {h[:80]}")
        if tag == "section" and "sec" in (a.get("class") or "").split():
            self.sec_atual = {"id": a.get("id"), "secao": a.get("data-secao"), "h2": False, "fontes": 0, "em_fontes": False}
            self.secoes.append(self.sec_atual)
        if self.sec_atual is not None:
            if tag == "h2":
                self.sec_atual["h2"] = True
            if tag == "p" and "fontes" in (a.get("class") or "").split():
                self.sec_atual["em_fontes"] = True
            if tag == "a" and self.sec_atual.get("em_fontes"):
                self.sec_atual["fontes"] += 1
        if tag == "pre":
            self.dentro_pre += 1
        if tag not in VOID:
            self.pilha.append(tag)

    def handle_startendtag(self, tag, attrs):
        if tag in PROIBIDOS:
            self.erros.append(f"<{tag}> não é permitido no fragmento")
        if tag == "img":
            self._img(dict(attrs))

    def _img(self, a):
        src = a.get("src") or ""
        if self.figura_img is None:
            self.erros.append("<img> só dentro de <figure class=\"imagem\"> (com legenda, crédito e licença)")
            return
        self.figura_img["img"] += 1
        if not IMG_SRC.match(src):
            self.erros.append(f"imagem com src fora do padrão edicoes/AAAA-MM/img/nome.webp: {src[:80]} (imagens remotas não carregam)")
            return
        self.imagens.append(src)
        if not os.path.exists(src):
            self.erros.append(f"arquivo de imagem não encontrado: {src}")
        elif os.path.getsize(src) > IMG_MAX_KB * 1024:
            self.erros.append(f"imagem maior que {IMG_MAX_KB} KB: {src}")
        if len((a.get("alt") or "").strip()) < 10:
            self.erros.append(f"imagem sem texto alternativo descritivo: {src}")
        if not (a.get("width") and a.get("height")):
            self.avisos.append(f"imagem sem width/height (a página pula ao carregar): {src}")

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag == "script" and self.script_atual is not None:
            self.blocos_dados.append(self.script_atual)
            self.script_atual = None
        if tag == "pre":
            self.dentro_pre = max(0, self.dentro_pre - 1)
        if tag == "figcaption" and self.figura_img is not None:
            self.figura_img["em_legenda"] = False
        if tag == "figure" and self.figura_img is not None:
            f = self.figura_img
            leg = f["legenda"].lower()
            if f["img"] and not (("licença" in leg or "domínio público" in leg) and f["links"]):
                self.erros.append("figura com imagem sem crédito, licença e link da fonte na legenda")
            self.figura_img = None
        if tag == "p" and self.sec_atual is not None:
            self.sec_atual["em_fontes"] = False
        if tag == "section":
            self.sec_atual = None
        if self.pilha and self.pilha[-1] == tag:
            self.pilha.pop()
        elif tag in self.pilha:
            while self.pilha and self.pilha[-1] != tag:
                self.erros.append(f"<{self.pilha.pop()}> não foi fechada antes de </{tag}>")
            self.pilha.pop()
        else:
            self.erros.append(f"</{tag}> sem abertura correspondente")

    def handle_data(self, data):
        if self.script_atual is not None:
            self.script_atual["texto"] += data
            return
        self.texto.append(data)
        if self.figura_img is not None and self.figura_img["em_legenda"]:
            self.figura_img["legenda"] += data


def validar(args):
    caminho = args[0]
    v = Verificador()
    v.feed(open(caminho, encoding="utf-8").read())
    v.close()
    if v.pilha:
        v.erros.append(f"tags não fechadas: {v.pilha}")
    esperado = os.path.basename(caminho).replace(".html", "")
    if v.article_id != esperado:
        v.erros.append(f"<article class=\"ed\" data-id> deveria ser {esperado}, está {v.article_id}")
    ids = [s["id"] for s in v.secoes]
    if len(ids) != len(set(ids)) or None in ids:
        v.erros.append(f"ids de seção ausentes ou repetidos: {ids}")
    for s in v.secoes:
        if not s["secao"]:
            v.erros.append(f"seção {s['id']} sem data-secao")
        if not s["h2"]:
            v.erros.append(f"seção {s['id']} sem <h2>")
        if s["fontes"] == 0:
            v.erros.append(f"seção {s['id']} sem <p class=\"fontes\"> com link")
    for b in v.blocos_dados:
        try:
            dados = json.loads(b["texto"])
        except Exception as e:
            v.erros.append(f"JSON inválido em {b['classe']}: {e}")
            continue
        if b["classe"] == "runner-dados":
            if not dados.get("exemplos"):
                v.erros.append("runner-dados sem 'exemplos'")
            for c in dados.get("exemplos", []) + dados.get("ocultos", []):
                if "args" not in c or "esperado" not in c or not isinstance(c["args"], list):
                    v.erros.append("caso de teste precisa de 'args' (lista) e 'esperado'")
            if len(b["texto"]) > 20000:
                v.erros.append("runner-dados com mais de 20 KB no fragmento: mova os testes grandes para o arquivo data-testes")
            if len(dados.get("ocultos", [])) < 2:
                v.avisos.append("desafio com menos de 2 testes ocultos (inclua casos de borda)")
        elif b["classe"] == "quiz-dados":
            for i, q in enumerate(dados.get("perguntas", [])):
                if not (isinstance(q.get("certa"), int) and 0 <= q["certa"] < len(q.get("opcoes", []))):
                    v.erros.append(f"quiz: pergunta {i + 1} com 'certa' fora das opções")
                if not q.get("explica"):
                    v.avisos.append(f"quiz: pergunta {i + 1} sem explicação")
        elif b["classe"] == "grafico-dados":
            if dados.get("tipo") not in ("linha", "barras", "dispersao"):
                v.erros.append(f"gráfico com tipo inválido: {dados.get('tipo')}")
            if not dados.get("series"):
                v.erros.append("gráfico sem séries")
    if v.componentes["runner"] == 0:
        v.avisos.append("nenhum desafio executável (.runner) nesta edição")
    if v.componentes["quiz"] == 0:
        v.avisos.append("nenhum quiz nesta edição")
    palavras = len(" ".join(v.texto).split())
    if getattr(v, "curta", False):
        if not 4 <= len(v.secoes) <= 6:
            v.avisos.append(f"{len(v.secoes)} seções (edição curta: 4 a 6)")
        if not 1100 <= palavras <= 2300:
            v.avisos.append(f"{palavras} palavras (edição curta: 1.200 a 2.000)")
    else:
        if not 6 <= len(v.secoes) <= 10:
            v.avisos.append(f"{len(v.secoes)} seções (alvo: 6 a 8, mais fundas)")
        if not 2300 <= palavras <= 4000:
            v.avisos.append(f"{palavras} palavras (alvo: 2.500 a 3.500)")
    if len(v.imagens) > IMG_MAX_N:
        v.erros.append(f"{len(v.imagens)} imagens (máximo {IMG_MAX_N} por edição)")
    forma = forma_de(open(caminho, encoding="utf-8").read())
    v.avisos.extend(avisos_de_forma(forma, formas_recentes(esperado)))
    print(json.dumps({"ok": not v.erros, "erros": v.erros, "avisos": v.avisos, "secoes": len(v.secoes), "componentes": v.componentes,
                      "palavras": palavras, "leitura_min": round(palavras / 210), "forma": forma}, ensure_ascii=False, indent=1))
    sys.exit(0 if not v.erros else 1)


# ---------------------------------------------------------------- fechar
def fechar(args):
    ent = ler(args[0])
    d = dt.date.fromisoformat(ent["id"])
    estado = ler("memoria/estado.json", {})
    numero = estado.get("ultima_edicao", {}).get("numero", -1) + 1
    alterados = []

    # índice do mês
    cam_idx = f"edicoes/{mes(d)}/indice.json"
    idx = [e for e in ler(cam_idx, []) if e["id"] != ent["id"]]
    entrada = {k: ent.get(k) for k in ("id", "titulo", "resumo", "formato_capa", "angulo", "paper_tipo", "territorio",
                                       "secoes", "areas", "tags", "pauta")}
    entrada["numero"] = numero
    frag = f"edicoes/{mes(d)}/{ent['id']}.html"
    if os.path.exists(frag):
        entrada["forma"] = forma_de(open(frag, encoding="utf-8").read())
    idx.insert(0, entrada)
    gravar(cam_idx, idx); alterados.append(cam_idx)

    meses = ler("meses.json", [])
    if mes(d) not in meses:
        meses.insert(0, mes(d)); gravar("meses.json", sorted(meses, reverse=True)); alterados.append("meses.json")

    # estado estrutural
    semana = semana_iso(d)
    areas = estado.get("areas_semana", {}) if estado.get("semana") == semana else {}
    for a in ent.get("areas", []):
        areas[a] = areas.get(a, 0) + 1
    estado.update({
        "ultima_edicao": {"id": ent["id"], "numero": numero},
        "semana": semana, "areas_semana": areas,
        "formatos_capa_recentes": (estado.get("formatos_capa_recentes", []) + [ent.get("formato_capa")])[-6:],
        "angulos_recentes": (estado.get("angulos_recentes", []) + [ent.get("angulo")])[-10:],
        "paper_ciclo": estado.get("paper_ciclo", 0) + (1 if ent.get("paper_tipo") else 0),
    })
    estado["areas_recentes"] = (estado.get("areas_recentes", []) + [{"id": ent["id"], "areas": ent.get("areas", [])}])[-12:]
    sf = ent.get("salesforce_trilha")
    if sf in TRILHA_SF:
        estado["trilha_sf"] = max(estado.get("trilha_sf", 0), TRILHA_SF.index(sf) + 1)
    terr = ent.get("territorio") or {}
    if terr.get("id"):
        if terr.get("modo") == "excursao":
            estado["territorios_recentes"] = (estado.get("territorios_recentes", []) + [terr["id"]])[-6:]
            estado["proximo_slot"] = "temporada"
        else:
            temp = estado.get("temporada") or {}
            if not temp or temp.get("fim") or temp.get("territorio") != terr["id"]:
                temp = {"territorio": terr["id"], "degrau": terr.get("degrau"), "episodio": 0, "total": 3, "episodios": []}
            temp["episodio"] = int(terr.get("episodio") or temp["episodio"] + 1)
            temp["episodios"].append({"edicao": ent["id"], "titulo": terr.get("titulo") or ent.get("titulo")})
            if terr.get("estender") and temp.get("total", 3) < 4:
                temp["total"] = 4
            if terr.get("encerrar") or temp["episodio"] >= temp.get("total", 3):
                temp["fim"] = ent["id"]
                estado["territorios_recentes"] = (estado.get("territorios_recentes", []) + [terr["id"]])[-6:]
                estado["proximo_slot"] = "excursao"
                trilhas = estado.get("trilhas", {})
                t = next((x for x in TERRITORIOS if x["id"] == terr["id"]), None)
                if t and temp.get("degrau") in t["degraus"]:
                    trilhas[terr["id"]] = max(trilhas.get(terr["id"], 0), t["degraus"].index(temp["degrau"]) + 1)
                estado["trilhas"] = trilhas
            estado["temporada"] = temp
    if ent.get("formato") == "curta":
        estado["edicoes_curtas"] = (estado.get("edicoes_curtas", []) + [ent["id"]])[-10:]
    gravar("memoria/estado.json", estado); alterados.append("memoria/estado.json")

    # saúde e uso das fontes
    fj = ler("memoria/fontes.json")
    usadas = set(ent.get("fontes_usadas", []))
    saude = ent.get("fontes_saude", {})
    plano = ler("plano_do_dia.json", {}) or {}
    varridas = set(plano.get("varridas", [])) if plano.get("data") == ent["id"] else set()
    for f in fj["fontes"]:
        if f["id"] in varridas:
            f["ultima_varredura"] = ent["id"]
            f["varreduras"] = f.get("varreduras", 0) + 1
        if f["id"] in usadas:
            f["ultimo_uso"] = ent["id"]
            f["rendeu"] = f.get("rendeu", 0) + 1
        if f["id"] in saude:
            f["saude"] = saude[f["id"]].get("saude", f["saude"])
            f["verificado"] = ent["id"]
            if saude[f["id"]].get("nota"):
                f["nota"] = saude[f["id"]]["nota"]
    existentes = {f["id"] for f in fj["fontes"]}
    for nova in ent.get("fontes_novas", []):
        if nova.get("id") and nova["id"] not in existentes:
            nova.setdefault("saude", "nao_testada"); nova.setdefault("ultimo_uso", None)
            nova.setdefault("cadencia_dias", 14); nova.setdefault("tipo", "descoberta")
            fj["fontes"].append(nova)
    gravar("memoria/fontes.json", fj); alterados.append("memoria/fontes.json")

    # conceitos atemporais ensinados
    cj = ler("memoria/conceitos.json", {"conceitos": {}})
    for cat, lst in (ent.get("conceitos_novos") or {}).items():
        if cat.startswith("_"):
            continue
        atual = cj["conceitos"].setdefault(cat, [])
        for x in lst:
            if x not in atual:
                atual.append(x)
                cj["conceitos"].setdefault("_log", []).append({"c": x, "cat": cat, "edicao": ent["id"]})
    if ent.get("conceitos_novos"):
        gravar("memoria/conceitos.json", cj); alterados.append("memoria/conceitos.json")

    # agenda: adiciona compromissos e remove os que já passaram há mais de 7 dias
    ag = ler("memoria/agenda.json", {"itens": []})
    ag["itens"].extend(ent.get("agenda_add", []))
    lim = (d - dt.timedelta(days=7)).isoformat()
    ag["itens"] = [i for i in ag["itens"] if (i.get("fim") or i.get("inicio") or "9999") >= lim]
    ag["itens"].sort(key=lambda i: i.get("inicio") or "9999")
    gravar("memoria/agenda.json", ag); alterados.append("memoria/agenda.json")

    if ent.get("perfil_atualizado") and os.path.exists("memoria/perfil_leitor.md"):
        alterados.append("memoria/perfil_leitor.md")

    diario = f"memoria/execucoes/{ent['id']}.json"
    if os.path.exists(diario):
        alterados.append(diario)
    if os.path.exists(frag):
        for arq in sorted(set(re.findall(r'data-testes="(edicoes/\d{4}-\d{2}/\d{4}-\d{2}-\d{2}-testes\.json)"', open(frag, encoding="utf-8").read()))):
            if os.path.exists(arq):
                alterados.append(arq)
        for src in sorted(set(re.findall(r'src="(edicoes/\d{4}-\d{2}/img/[a-z0-9-]+\.(?:webp|png|jpe?g))"', open(frag, encoding="utf-8").read()))):
            if os.path.exists(src):
                alterados.append(src)
    print(json.dumps({"numero": numero, "publicar": [f"edicoes/{mes(d)}/{ent['id']}.html"] + alterados},
                     ensure_ascii=False, indent=1))


# ---------------------------------------------------------------- testar
def testar(args):
    """Roda uma solução contra todos os testes do desafio (exemplos, ocultos e arquivo data-testes) sem imprimir os dados."""
    import copy, importlib.util, time
    if len(args) < 2:
        print("uso: testar edicoes/AAAA-MM/AAAA-MM-DD.html solucao.py"); sys.exit(2)
    html_txt = open(args[0], encoding="utf-8").read()
    spec = importlib.util.spec_from_file_location("solucao", args[1])
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    saida, ok_geral = [], True
    for m in re.finditer(r'<div class="runner"([^>]*)>(.*?)</div>', html_txt, flags=re.S):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        func = attrs.get("data-func")
        bloco = re.search(r'<script type="application/json" class="runner-dados">(.*?)</script>', m.group(2), flags=re.S)
        dados = json.loads(bloco.group(1)) if bloco else {}
        casos = [("exemplo", c) for c in dados.get("exemplos", [])] + [("oculto", c) for c in dados.get("ocultos", [])]
        if attrs.get("data-testes"):
            casos += [("arquivo", c) for c in json.load(open(attrs["data-testes"], encoding="utf-8")).get("ocultos", [])]
        f = getattr(mod, func or "", None)
        if not callable(f):
            saida.append({"funcao": func, "erro": "a solução não define essa função"}); ok_geral = False; continue
        falhas, pior = [], 0.0
        for i, (tipo, c) in enumerate(casos):
            t0 = time.perf_counter()
            try:
                r = json.loads(json.dumps(f(*copy.deepcopy(c["args"])), default=list))
                tol = c.get("tol")
                ok = abs(r - c["esperado"]) <= tol if tol is not None and isinstance(r, (int, float)) else r == c["esperado"]
                det = None if ok else f"obtido {str(r)[:80]}, esperado {str(c['esperado'])[:80]}"
            except Exception as e:
                ok, det = False, f"{type(e).__name__}: {str(e)[:120]}"
            pior = max(pior, (time.perf_counter() - t0) * 1000)
            if not ok:
                falhas.append({"caso": i + 1, "tipo": tipo, "detalhe": det})
        ok_geral &= not falhas
        saida.append({"funcao": func, "casos": len(casos), "passaram": len(casos) - len(falhas),
                      "falhas": falhas[:5], "pior_tempo_ms": round(pior, 1)})
    print(json.dumps({"ok": ok_geral, "runners": saida}, ensure_ascii=False, indent=1))
    sys.exit(0 if ok_geral else 1)


# ---------------------------------------------------------------- imagem
LICENCAS = [  # (rótulo, padrão no texto da licença); a ordem importa
    ("CC-BY-NC/ND (recusada)", r"NonCommercial|NoDerivatives|NoDerivs"),
    ("GPL/AGPL/LGPL (recusada)", r"GNU (AFFERO |LESSER )?GENERAL PUBLIC LICENSE"),
    ("CC-BY-SA-4.0", r"Attribution-ShareAlike 4\.0"),
    ("CC-BY-4.0", r"Attribution 4\.0 International"),
    ("CC0-1.0", r"CC0 1\.0|Creative Commons Zero"),
    ("Apache-2.0", r"Apache License,?\s+Version 2\.0"),
    ("MPL-2.0", r"Mozilla Public License,? (Version|v\.) ?2\.0"),
    ("BSD-3-Clause", r"Redistribution and use in source and binary forms[\s\S]*Neither the name"),
    ("BSD-2-Clause", r"Redistribution and use in source and binary forms"),
    ("MIT", r"Permission is hereby granted, free of charge"),
    ("ISC", r"Permission to use, copy, modify, and/?or distribute this software for any purpose"),
    ("Unlicense", r"free and unencumbered software released into the public domain"),
]


def _baixar(url, destino, limite_mb=15):
    import subprocess
    r = subprocess.run(["curl", "-sfL", "--max-time", "40", "--max-filesize", str(limite_mb * 1024 * 1024),
                        "-o", destino, url], capture_output=True)
    return r.returncode == 0 and os.path.exists(destino) and os.path.getsize(destino) > 0


def imagem(args):
    """Baixa uma figura de um repositório do GitHub com licença aberta, converte para WebP e imprime o HTML."""
    import tempfile
    if len(args) < 2:
        print("uso: imagem <url raw.githubusercontent.com> <nome-curto> [--data AAAA-MM-DD]"); sys.exit(2)
    url, nome = args[0], re.sub(r"[^a-z0-9-]+", "-", args[1].lower()).strip("-")[:40]
    d = hoje(args)
    m = re.match(r"^https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.+)$", url)
    if not m:
        print(json.dumps({"ok": False, "erro": "só dá para baixar de raw.githubusercontent.com; para outras fontes, redesenhe a figura"}, ensure_ascii=False)); sys.exit(1)
    dono, repo, ref, caminho = m.groups()
    tmp = tempfile.mkdtemp()
    licenca, arq_lic = None, None
    for n in ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "COPYING", "LICENSE-MIT", "license", "LICENSE.rst"):
        alvo = os.path.join(tmp, "lic")
        if _baixar(f"https://raw.githubusercontent.com/{dono}/{repo}/{ref}/{n}", alvo, 1):
            txt = open(alvo, encoding="utf-8", errors="ignore").read()
            licenca = next((rot for rot, pad in LICENCAS if re.search(pad, txt, re.I)), None)
            arq_lic = n
            break
    if not licenca or "recusada" in licenca:
        print(json.dumps({"ok": False, "erro": f"licença {'ausente' if not licenca else licenca} em {dono}/{repo}: redesenhe a figura em vez de copiar"}, ensure_ascii=False)); sys.exit(1)
    bruto = os.path.join(tmp, "bruto")
    if not _baixar(url, bruto):
        print(json.dumps({"ok": False, "erro": "não consegui baixar a imagem"}, ensure_ascii=False)); sys.exit(1)
    from PIL import Image
    try:
        im = Image.open(bruto); im.seek(0)
    except Exception as e:
        print(json.dumps({"ok": False, "erro": f"arquivo não é imagem raster legível ({e}); SVG e vídeo não servem"}, ensure_ascii=False)); sys.exit(1)
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    im.thumbnail((1400, 1600))
    saida = f"edicoes/{mes(d)}/img/{d.isoformat()}-{nome}.webp"
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    for q in (82, 74, 66, 58):
        im.save(saida, "WEBP", quality=q, method=6)
        if os.path.getsize(saida) <= 250 * 1024:
            break
    while os.path.getsize(saida) > IMG_MAX_KB * 1024 and im.width > 600:
        im.thumbnail((int(im.width * 0.8), int(im.height * 0.8)))
        im.save(saida, "WEBP", quality=66, method=6)
    w, h = im.size
    repo_url = f"https://github.com/{dono}/{repo}"
    meta = {"fonte": url, "repositorio": repo_url, "licenca": licenca, "arquivo_licenca": arq_lic,
            "largura": w, "altura": h, "kb": round(os.path.getsize(saida) / 1024), "baixado_em": d.isoformat()}
    gravar(saida.replace(".webp", ".json"), meta)
    snippet = (f'<figure class="imagem"><div class="moldura"><img src="{saida}" alt="DESCREVA O QUE A IMAGEM MOSTRA" '
               f'width="{w}" height="{h}" loading="lazy"></div>'
               f'<figcaption>O QUE O LEITOR DEVE NOTAR. Imagem: CRÉDITO (ex.: Figura 1 de Autor et al., ano), do repositório '
               f'<a href="{repo_url}">{dono}/{repo}</a>, licença {licenca}.</figcaption></figure>')
    print(json.dumps({"ok": True, **meta, "arquivo": saida, "html": snippet}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    cmd, resto = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    {"sortear": sortear, "dedup": dedup, "validar": validar, "fechar": fechar, "imagem": imagem, "testar": testar}.get(
        cmd, lambda a: print(__doc__))(resto)
