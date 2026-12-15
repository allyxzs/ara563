"""Núcleo do ARA 563: projetos e metas, doadores recorrentes, escalas e
horas voluntárias. Só organiza os registros da ONG; não emite recibo
fiscal nem substitui a contabilidade."""

import datetime

VERSAO = "1.0.0"
HOJE_DEMO = datetime.date(2026, 12, 15)


def brl(v):
    s = f"{v:,.2f}"  # 1,234.56 -> troca para pt-BR
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def _data(s, contexto):
    try:
        return datetime.date.fromisoformat(s)
    except (ValueError, TypeError):
        raise ValueError(f"{contexto} com data inválida {s!r} (use AAAA-MM-DD)")


def analisar(dados, referencia=HOJE_DEMO):
    if isinstance(referencia, str):
        referencia = _data(referencia, "referência")
    projetos = dados.get("projetos", [])
    doadores = dados.get("doadores", [])
    escalas = dados.get("escalas", [])

    projetos_resumo = []
    for p in projetos:
        if p["meta"] < 0 or p["arrecadado"] < 0:
            raise ValueError(f"projeto {p['nome']!r} com meta/arrecadado negativo")
        prazo = _data(p["prazo"], f"projeto {p['nome']!r}")
        progresso = round(p["arrecadado"] / p["meta"] * 100, 1) if p["meta"] > 0 else 0.0
        projetos_resumo.append({
            "nome": p["nome"], "meta": p["meta"], "arrecadado": p["arrecadado"],
            "falta": max(0.0, p["meta"] - p["arrecadado"]),
            "progresso": progresso, "prazo": p["prazo"],
            "diasParaPrazo": (prazo - referencia).days,
            "situacao": "meta atingida" if p["arrecadado"] >= p["meta"] and p["meta"] > 0
                        else ("prazo vencido" if prazo < referencia else "em captação"),
        })
    projetos_resumo.sort(key=lambda p: (-p["progresso"], p["nome"]))

    receita_recorrente = 0.0
    for d in doadores:
        if d["valorMensal"] < 0:
            raise ValueError(f"doador {d['nome']!r} com valor mensal negativo")
        _data(d["desde"], f"doador {d['nome']!r}")
        receita_recorrente += d["valorMensal"]

    horas_por_voluntario = {}
    horas_por_projeto = {}
    proximas_escalas = []
    for e in escalas:
        if e["horas"] < 0:
            raise ValueError(f"escala de {e['voluntario']!r} com horas negativas")
        data = _data(e["data"], f"escala de {e['voluntario']!r}")
        horas_por_voluntario[e["voluntario"]] = \
            horas_por_voluntario.get(e["voluntario"], 0) + e["horas"]
        horas_por_projeto[e["projeto"]] = \
            horas_por_projeto.get(e["projeto"], 0) + e["horas"]
        if data >= referencia:
            proximas_escalas.append(e)
    proximas_escalas.sort(key=lambda e: (e["data"], e["voluntario"]))

    def ordenado(mapa):
        return [{"nome": k, "horas": v} for k, v in
                sorted(mapa.items(), key=lambda kv: (-kv[1], kv[0]))]

    meta_total = sum(p["meta"] for p in projetos)
    arrecadado_total = sum(p["arrecadado"] for p in projetos)
    return {
        "referencia": referencia.isoformat(),
        "projetos": projetos_resumo,
        "metaTotal": meta_total,
        "arrecadadoTotal": arrecadado_total,
        "progressoGeral": round(arrecadado_total / meta_total * 100, 1) if meta_total else 0.0,
        "doadoresRecorrentes": len(doadores),
        "receitaRecorrenteMensal": receita_recorrente,
        "horasTotais": sum(horas_por_voluntario.values()),
        "horasPorVoluntario": ordenado(horas_por_voluntario),
        "horasPorProjeto": ordenado(horas_por_projeto),
        "proximasEscalas": proximas_escalas,
    }


def dados_demo():
    """ONG fictícia, referência fixa — demo determinística offline."""
    return {
        "projetos": [
            {"nome": "horta comunitária", "meta": 12000, "arrecadado": 9840, "prazo": "2027-02-28"},
            {"nome": "biblioteca do bairro", "meta": 8000, "arrecadado": 3600, "prazo": "2027-03-31"},
            {"nome": "mutirão de moradia", "meta": 25000, "arrecadado": 25000, "prazo": "2026-12-31"},
        ],
        "doadores": [
            {"nome": "família Lima", "valorMensal": 150, "desde": "2026-03-01"},
            {"nome": "padaria do Zé", "valorMensal": 300, "desde": "2026-06-15"},
            {"nome": "Marina", "valorMensal": 80, "desde": "2026-09-01"},
            {"nome": "oficina central", "valorMensal": 500, "desde": "2026-01-10"},
        ],
        "escalas": [
            {"voluntario": "Ana", "projeto": "horta comunitária", "data": "2026-12-13", "horas": 4},
            {"voluntario": "Ana", "projeto": "horta comunitária", "data": "2026-12-20", "horas": 4},
            {"voluntario": "Pedro", "projeto": "biblioteca do bairro", "data": "2026-12-14", "horas": 3},
            {"voluntario": "Lúcia", "projeto": "mutirão de moradia", "data": "2026-12-19", "horas": 8},
            {"voluntario": "Marcos", "projeto": "mutirão de moradia", "data": "2026-12-19", "horas": 8},
            {"voluntario": "Rute", "projeto": "horta comunitária", "data": "2026-12-06", "horas": 5},
            {"voluntario": "João", "projeto": "biblioteca do bairro", "data": "2026-12-21", "horas": 6},
            {"voluntario": "Sara", "projeto": "horta comunitária", "data": "2026-12-20", "horas": 4},
            {"voluntario": "Ana", "projeto": "biblioteca do bairro", "data": "2026-12-07", "horas": 4},
        ],
    }


def demo():
    r = analisar(dados_demo())
    linhas = [
        f"ARA 563 — ONGs & Voluntariado · demo (referência {r['referencia']}, dados fictícios)",
        f"meta geral: {brl(r['arrecadadoTotal'])} de {brl(r['metaTotal'])} "
        f"({str(r['progressoGeral']).replace('.', ',')}%)",
        "projetos:",
    ]
    for p in r["projetos"]:
        linhas.append(
            f"  {p['nome']}: {brl(p['arrecadado'])} de {brl(p['meta'])} "
            f"({str(p['progresso']).replace('.', ',')}%) — {p['situacao']}, prazo {p['prazo']}")
    linhas.append(
        f"doadores recorrentes: {r['doadoresRecorrentes']} · "
        f"receita recorrente {brl(r['receitaRecorrenteMensal'])}/mês")
    linhas.append(f"horas voluntárias registradas: {r['horasTotais']} h")
    for h in r["horasPorVoluntario"][:3]:
        linhas.append(f"  {h['nome']}: {h['horas']} h")
    linhas.append("próximas escalas:")
    for e in r["proximasEscalas"]:
        linhas.append(f"  {e['data']} · {e['voluntario']} — {e['projeto']} ({e['horas']} h)")
    return "\n".join(linhas) + "\n"


def grafico_svg():
    """SVG determinístico gerado pelo próprio código: progresso dos projetos
    e horas por projeto, da demo."""
    r = analisar(dados_demo())
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="460" viewBox="0 0 820 460" role="img" aria-label="Projetos da demo do ARA 563">',
        '<rect width="820" height="460" fill="#fdfaf0"/>',
        '<text x="40" y="48" font-family="Georgia,serif" font-size="26" fill="#462c1a">ARA 563 — ONGs &amp; Voluntariado</text>',
        '<text x="40" y="74" font-family="Georgia,serif" font-size="14" fill="#927454">Progresso de cada projeto rumo à meta · dados fictícios da demo</text>',
    ]
    y = 104
    for p in r["projetos"]:
        largura = int(min(100.0, p["progresso"]) / 100 * 380)
        partes.append(f'<text x="40" y="{y + 14}" font-family="Georgia,serif" font-size="15" fill="#462c1a">{p["nome"]}</text>')
        partes.append(f'<rect x="270" y="{y}" width="380" height="16" rx="8" fill="#eedfc4"/>')
        partes.append(f'<rect x="270" y="{y}" width="{largura}" height="16" rx="8" fill="#2e7d5b"/>')
        pct = str(p["progresso"]).replace(".", ",")
        partes.append(f'<text x="665" y="{y + 14}" font-family="Georgia,serif" font-size="13" fill="#462c1a">{pct}%</text>')
        y += 38
    y += 14
    partes.append(f'<text x="40" y="{y}" font-family="Georgia,serif" font-size="17" fill="#462c1a">Horas voluntárias por projeto</text>')
    y += 14
    maior = max((h["horas"] for h in r["horasPorProjeto"]), default=1)
    for h in r["horasPorProjeto"]:
        largura = int(h["horas"] / maior * 380)
        partes.append(f'<text x="40" y="{y + 14}" font-family="Georgia,serif" font-size="15" fill="#462c1a">{h["nome"]}</text>')
        partes.append(f'<rect x="270" y="{y}" width="380" height="16" rx="4" fill="#eedfc4"/>')
        partes.append(f'<rect x="270" y="{y}" width="{largura}" height="16" rx="4" fill="#963c5a"/>')
        partes.append(f'<text x="665" y="{y + 14}" font-family="Georgia,serif" font-size="13" fill="#462c1a">{h["horas"]} h</text>')
        y += 38
    partes.append('<text x="40" y="440" font-family="Georgia,serif" font-size="12" fill="#927454">Gráfico gerado pelo próprio ARA 563 (comando grafico).</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
