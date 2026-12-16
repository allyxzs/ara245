"""Núcleo do ARA 245 — Canais de Avisos.

Comunicados claros para turmas e equipes, 100% local: organiza avisos por
urgência, mede confirmações de leitura, aponta críticos mal confirmados e
avalia a clareza do texto. Nenhum aviso é enviado de verdade — o agente só
analisa o que você colar ou o arquivo JSON que indicar. Segredos que
aparecerem no texto são mascarados na saída.
"""
import re
from datetime import date

VERSAO = "1.0.0"
PORTA = 2450
REFERENCIA = date(2026, 12, 16)
URGENCIAS = ("critica", "alta", "media", "baixa")
PESO = {"critica": 4, "alta": 3, "media": 2, "baixa": 1}
ROTULO = {"critica": "Crítica", "alta": "Alta", "media": "Média", "baixa": "Baixa"}

_RE_SEGREDO = re.compile(
    r"(?i)\b(senha|token|chave|api[_-]?key|segredo|password)\s*[:=]\s*\S+")
_RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def mascarar(texto):
    """Mascara segredos e e-mails: nunca ecoa o valor inteiro."""
    texto = _RE_SEGREDO.sub(lambda m: m.group(1) + "=•••", str(texto))
    return _RE_EMAIL.sub(lambda m: m.group(0)[0] + "•••@" +
                         m.group(0).split("@", 1)[1], texto)


def _data(valor, padrao=REFERENCIA):
    try:
        return date.fromisoformat(str(valor)[:10])
    except (ValueError, TypeError):
        return padrao


def clareza(titulo, texto):
    """Nota 0–100 de clareza: título direto, texto enxuto, ação explícita."""
    nota, motivos = 100, []
    if not (8 <= len(titulo) <= 70):
        nota -= 25
        motivos.append("título fora de 8–70 caracteres")
    palavras = len(texto.split())
    if palavras < 5:
        nota -= 25
        motivos.append("texto curto demais para explicar o quê")
    elif palavras > 90:
        nota -= 20
        motivos.append("texto longo: quem lê no celular desiste")
    if not re.search(r"(?i)\b(até|antes|confirm|responda|traga|venha|"
                     r"inscreva|verifique|não esqueça|prazo)\b", texto):
        nota -= 20
        motivos.append("sem ação ou prazo explícito para o leitor")
    if titulo.isupper() and len(titulo) > 12:
        nota -= 10
        motivos.append("título todo em caixa alta parece grito")
    return max(0, nota), motivos


def analisar(dados):
    """Analisa canais e avisos. Entrada: dict com 'canais' e 'avisos'."""
    if not isinstance(dados, dict):
        raise ValueError("entrada deve ser um objeto JSON")
    referencia = _data(dados.get("referencia"))
    canais = {}
    for c in dados.get("canais") or []:
        nome = str(c.get("nome") or "sem nome")
        canais[nome] = {"nome": nome, "publico": str(c.get("publico") or ""),
                        "avisos": 0, "ativos": 0, "confirmados": 0,
                        "esperados": 0}
    avisos, por_urgencia = [], {u: 0 for u in URGENCIAS}
    for bruto in dados.get("avisos") or []:
        urgencia = str(bruto.get("urgencia") or "media").lower()
        if urgencia not in PESO:
            urgencia = "media"
        canal = str(bruto.get("canal") or "geral")
        canais.setdefault(canal, {"nome": canal, "publico": "", "avisos": 0,
                                  "ativos": 0, "confirmados": 0,
                                  "esperados": 0})
        total = max(0, int(bruto.get("publico_total") or 0))
        confirmacoes = sorted({str(x) for x in
                               (bruto.get("confirmacoes") or [])})
        confirmados = min(len(confirmacoes), total) if total else len(confirmacoes)
        expira = _data(bruto.get("expira_em"), referencia)
        ativo = expira >= referencia
        titulo = mascarar(bruto.get("titulo") or "Sem título")
        texto = mascarar(bruto.get("texto") or "")
        nota, motivos = clareza(titulo, texto)
        taxa = round(100 * confirmados / total) if total else 0
        aviso = {
            "id": str(bruto.get("id") or titulo), "titulo": titulo,
            "canal": canal, "urgencia": urgencia,
            "rotulo_urgencia": ROTULO[urgencia], "ativo": ativo,
            "expira_em": expira.isoformat(),
            "dias_restantes": (expira - referencia).days,
            "publico_total": total, "confirmados": confirmados,
            "pendentes": max(0, total - confirmados), "taxa_confirmacao": taxa,
            "clareza": nota, "motivos_clareza": motivos, "texto": texto,
            "confirmacoes": [mascarar(c) for c in confirmacoes],
        }
        avisos.append(aviso)
        por_urgencia[urgencia] += 1
        c = canais[canal]
        c["avisos"] += 1
        c["ativos"] += 1 if ativo else 0
        if ativo:
            c["confirmados"] += confirmados
            c["esperados"] += total
    # Mural: urgência primeiro, depois quem expira antes.
    mural = sorted([a for a in avisos if a["ativo"]],
                   key=lambda a: (-PESO[a["urgencia"]], a["dias_restantes"],
                                  a["titulo"]))
    lista_canais = []
    for c in sorted(canais.values(), key=lambda x: x["nome"]):
        c = dict(c)
        c["taxa_confirmacao"] = (round(100 * c["confirmados"] / c["esperados"])
                                 if c["esperados"] else 0)
        lista_canais.append(c)
    criticos = [a for a in mural if a["urgencia"] in ("critica", "alta")
                and a["taxa_confirmacao"] < 80]
    esperados = sum(c["esperados"] for c in lista_canais)
    confirmados = sum(c["confirmados"] for c in lista_canais)
    taxa_geral = round(100 * confirmados / esperados) if esperados else 0
    clareza_media = (round(sum(a["clareza"] for a in avisos) / len(avisos))
                     if avisos else 0)
    saude = round(0.6 * taxa_geral + 0.4 * clareza_media
                  - 8 * len(criticos))
    recomendacoes = []
    for a in criticos:
        recomendacoes.append(
            f"Reforce “{a['titulo']}” ({a['canal']}): só "
            f"{a['taxa_confirmacao']}% confirmaram e faltam "
            f"{a['pendentes']} pessoas.")
    for a in avisos:
        if a["clareza"] < 70:
            recomendacoes.append(
                f"Reescreva “{a['titulo']}” (clareza {a['clareza']}): "
                + "; ".join(a["motivos_clareza"]) + ".")
    expirados = [a for a in avisos if not a["ativo"]]
    if expirados:
        recomendacoes.append(
            f"{len(expirados)} aviso(s) expirado(s) podem sair do mural "
            "para não competir com os vigentes.")
    return {
        "agente": "ara245", "referencia": referencia.isoformat(),
        "total_avisos": len(avisos), "ativos": len(mural),
        "expirados": len(expirados), "por_urgencia": por_urgencia,
        "canais": lista_canais, "mural": mural, "avisos": avisos,
        "criticos_pendentes": [a["titulo"] for a in criticos],
        "taxa_confirmacao_geral": taxa_geral,
        "clareza_media": clareza_media,
        "saude": max(0, min(100, saude)),
        "recomendacoes": recomendacoes,
    }


def demo_dados():
    """Dados fictícios fixos da demonstração offline."""
    turma = [f"Aluno {i:02d}" for i in range(1, 31)]
    equipe = [f"Colega {i:02d}" for i in range(1, 13)]
    return {
        "referencia": "2026-12-16",
        "canais": [
            {"nome": "Turma 3B", "publico": "alunos e responsáveis"},
            {"nome": "Equipe da cantina", "publico": "funcionários"},
            {"nome": "Clube de leitura", "publico": "membros"},
        ],
        "avisos": [
            {"id": "a1", "titulo": "Prova de matemática mudou para sexta",
             "canal": "Turma 3B", "urgencia": "critica",
             "expira_em": "2026-12-18", "publico_total": 30,
             "confirmacoes": turma[:21],
             "texto": "A prova será sexta às 9h na sala 12. "
                      "Confirme a leitura até quinta."},
            {"id": "a2", "titulo": "Reunião de responsáveis remarcada",
             "canal": "Turma 3B", "urgencia": "alta",
             "expira_em": "2026-12-20", "publico_total": 30,
             "confirmacoes": turma[:27],
             "texto": "Nova data: segunda às 19h no auditório. "
                      "Responda confirmando presença."},
            {"id": "a3", "titulo": "Cardápio da semana publicado",
             "canal": "Equipe da cantina", "urgencia": "media",
             "expira_em": "2026-12-21", "publico_total": 12,
             "confirmacoes": equipe[:11],
             "texto": "Confira o cardápio e verifique os itens "
                      "sem lactose até amanhã."},
            {"id": "a4", "titulo": "Troca de turno no feriado",
             "canal": "Equipe da cantina", "urgencia": "alta",
             "expira_em": "2026-12-17", "publico_total": 12,
             "confirmacoes": equipe[:6],
             "texto": "Quem trabalha no feriado precisa confirmar "
                      "o turno até hoje às 18h."},
            {"id": "a5", "titulo": "Encontro de dezembro do clube",
             "canal": "Clube de leitura", "urgencia": "baixa",
             "expira_em": "2026-12-28", "publico_total": 18,
             "confirmacoes": [f"Membro {i:02d}" for i in range(1, 15)],
             "texto": "Vamos discutir o capítulo final. "
                      "Traga suas anotações e venha às 17h."},
            {"id": "a6", "titulo": "AVISO IMPORTANTE LEIAM",
             "canal": "Turma 3B", "urgencia": "media",
             "expira_em": "2026-12-10", "publico_total": 30,
             "confirmacoes": turma[:9],
             "texto": "Coisas da semana passada."},
        ],
    }


def demo():
    return analisar(demo_dados())


def grafico_svg(resultado=None):
    """SVG determinístico: confirmação de leitura por canal."""
    r = resultado or demo()
    linhas = []
    y = 92
    for c in r["canais"]:
        largura = int(420 * c["taxa_confirmacao"] / 100)
        linhas.append(
            f'<text x="36" y="{y}" class="rot">{c["nome"]}</text>'
            f'<rect x="36" y="{y + 10}" width="420" height="18" rx="9" '
            f'fill="#12304d"/>'
            f'<rect x="36" y="{y + 10}" width="{largura}" height="18" '
            f'rx="9" fill="#38bdf8"/>'
            f'<text x="470" y="{y + 25}" class="num">'
            f'{c["taxa_confirmacao"]}%</text>')
        y += 64
    altura = y + 30
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="640" '
        f'height="{altura}" viewBox="0 0 640 {altura}">'
        '<style>.tit{font:700 24px sans-serif;fill:#e0f2fe}'
        '.sub{font:14px sans-serif;fill:#7dd3fc}'
        '.rot{font:600 16px sans-serif;fill:#e0f2fe}'
        '.num{font:700 18px sans-serif;fill:#38bdf8}</style>'
        f'<rect width="640" height="{altura}" rx="24" fill="#04121f"/>'
        '<text x="36" y="44" class="tit">ARA 245 · Canais de Avisos</text>'
        '<text x="36" y="68" class="sub">Confirmações de leitura por '
        'canal (avisos ativos)</text>'
        + "".join(linhas) + "</svg>\n")
