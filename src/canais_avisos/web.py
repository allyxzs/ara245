"""Página do ARA 245: mural azul-vidro de avisos por urgência."""
import html
import json

from . import core

_COR = {"critica": "#fb7185", "alta": "#fbbf24", "media": "#38bdf8",
        "baixa": "#34d399"}


def _cartao(a):
    cor = _COR[a["urgencia"]]
    return f"""<article class="aviso" data-urgencia="{a['urgencia']}"
  style="--cor:{cor}">
  <header><span class="selo">{a['rotulo_urgencia']}</span>
  <span class="canal">{html.escape(a['canal'])}</span>
  <span class="expira">expira em {a['dias_restantes']}d</span></header>
  <h3>{html.escape(a['titulo'])}</h3>
  <p>{html.escape(a['texto'])}</p>
  <div class="barra"><i style="width:{a['taxa_confirmacao']}%"></i></div>
  <footer><b>{a['taxa_confirmacao']}%</b> confirmaram ·
  {a['confirmados']}/{a['publico_total']} · faltam {a['pendentes']} ·
  clareza {a['clareza']}</footer></article>"""


def pagina(resultado=None):
    r = resultado or core.demo()
    canais = "".join(
        f"""<div class="canal-card"><span>{html.escape(c['nome'])}</span>
        <strong>{c['taxa_confirmacao']}%</strong>
        <small>{c['ativos']} ativo(s) · {html.escape(c['publico'])}</small>
        </div>""" for c in r["canais"])
    mural = "".join(_cartao(a) for a in r["mural"])
    recs = "".join(f"<li>{html.escape(x)}</li>"
                   for x in r["recomendacoes"]) or "<li>Tudo confirmado.</li>"
    exemplo = html.escape(json.dumps(core.demo_dados(), ensure_ascii=False,
                                     indent=1))
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 245 · Canais de Avisos</title><style>
*{{box-sizing:border-box}}body{{margin:0;font-family:system-ui,sans-serif;
color:#e0f2fe;background:radial-gradient(900px 500px at 15% -10%,#0c4a6e,
transparent),radial-gradient(800px 480px at 95% 0,#082f49,transparent),
#04121f;min-height:100vh;padding:28px}}
.wrap{{max-width:1180px;margin:auto}}header.top{{display:flex;gap:18px;
align-items:center;flex-wrap:wrap}}h1{{margin:0;font-size:34px}}
.sub{{color:#7dd3fc}}.pill{{border:1px solid #38bdf866;border-radius:999px;
padding:6px 14px;color:#bae6fd;background:#38bdf814}}
.grade{{display:grid;grid-template-columns:300px 1fr;gap:18px;margin-top:20px}}
@media(max-width:820px){{.grade{{grid-template-columns:1fr}}}}
.vidro{{background:rgba(125,211,252,.08);border:1px solid rgba(125,211,252,.25);
border-radius:24px;padding:20px;backdrop-filter:blur(10px)}}
.grande{{font-size:76px;font-weight:800;line-height:1;color:#38bdf8}}
.canal-card{{display:flex;flex-direction:column;gap:2px;padding:12px 0;
border-bottom:1px solid #ffffff1a}}.canal-card strong{{font-size:30px}}
small,.expira,footer{{color:#93c5fd}}nav{{display:flex;gap:8px;flex-wrap:wrap;
margin-bottom:14px}}nav button{{cursor:pointer;border-radius:999px;
border:1px solid #38bdf866;background:transparent;color:#e0f2fe;
padding:7px 16px;font:inherit}}nav button.on{{background:#0284c7}}
.mural{{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));
gap:14px}}.aviso{{background:rgba(255,255,255,.06);border:1px solid #ffffff22;
border-top:4px solid var(--cor);border-radius:20px;padding:16px}}
.aviso header{{display:flex;gap:8px;align-items:center;font-size:13px}}
.selo{{background:var(--cor);color:#04121f;font-weight:700;border-radius:999px;
padding:2px 10px}}.canal{{color:#bae6fd}}.expira{{margin-left:auto}}
.aviso h3{{margin:10px 0 6px;font-size:19px}}.aviso p{{color:#cbd5e1;
margin:0 0 12px}}.barra{{height:10px;border-radius:99px;background:#0f2c47;
overflow:hidden}}.barra i{{display:block;height:100%;background:var(--cor)}}
footer{{margin-top:8px;font-size:14px}}footer b{{color:#fff;font-size:17px}}
textarea{{width:100%;min-height:150px;border-radius:16px;border:1px solid
#38bdf855;background:#020b14;color:#e0f2fe;padding:12px;font-family:monospace}}
.acao{{margin-top:10px;background:#0284c7;color:#fff;border:0;border-radius:999px;
padding:10px 22px;font:inherit;font-weight:700;cursor:pointer}}
li{{margin:6px 0;color:#dbeafe}}pre{{white-space:pre-wrap;color:#bae6fd}}
</style></head><body><div class="wrap">
<header class="top"><div><h1>📣 ARA 245 · Canais de Avisos</h1>
<div class="sub">Comunicados claros para turmas e equipes — quem confirmou,
quem falta, o que reforçar.</div></div>
<span class="pill">local · 127.0.0.1:2450</span>
<span class="pill">{r['ativos']} avisos ativos</span></header>
<div class="grade"><aside class="vidro">
<div>SAÚDE DO MURAL</div><div class="grande">{r['saude']}</div>
<p>{r['taxa_confirmacao_geral']}% de confirmação geral ·
clareza média {r['clareza_media']}</p>{canais}
<h3>Próximas ações</h3><ul>{recs}</ul></aside>
<main><nav id="filtros">
<button class="on" data-f="todas">Todas</button>
<button data-f="critica">Crítica</button><button data-f="alta">Alta</button>
<button data-f="media">Média</button><button data-f="baixa">Baixa</button>
</nav><section class="mural" id="mural">{mural}</section>
<section class="vidro" style="margin-top:18px"><h3>Analisar seus avisos</h3>
<p>Cole um JSON com <code>canais</code> e <code>avisos</code>. Nada sai
desta máquina; segredos no texto são mascarados.</p>
<textarea id="entrada">{exemplo}</textarea>
<button class="acao" id="enviar">Analisar</button><pre id="saida"></pre>
</section></main></div></div>
<script>
document.querySelectorAll('#filtros button').forEach(b=>b.onclick=()=>{{
document.querySelectorAll('#filtros button').forEach(x=>x.classList.remove('on'));
b.classList.add('on');
document.querySelectorAll('.aviso').forEach(a=>a.style.display=
(b.dataset.f==='todas'||a.dataset.urgencia===b.dataset.f)?'':'none');}});
document.getElementById('enviar').onclick=async()=>{{
const r=await fetch('/api/analisar',{{method:'POST',
headers:{{'Content-Type':'application/json'}},
body:document.getElementById('entrada').value}});
document.getElementById('saida').textContent=
JSON.stringify(await r.json(),null,1);}};
</script></body></html>"""
