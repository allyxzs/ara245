"""CLI do ARA 245 — Canais de Avisos."""
import json
import sys

from . import core, server

AJUDA = """ARA 245 · Canais de Avisos — comunicados claros, 100% local

Uso:
  ara245 demo                     demonstração offline (JSON)
  ara245 analisar <arquivo.json>  analisa canais e avisos do arquivo
  ara245 grafico [saida.svg]      gera o gráfico de confirmações
  ara245 serve                    mural web em 127.0.0.1:2450
  ara245 --version                versão
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    comando = argv[0] if argv else "ajuda"
    if comando in ("ajuda", "-h", "--help"):
        print(AJUDA)
        return 0
    if comando == "--version":
        print(f"ara245 {core.VERSAO}")
        return 0
    if comando == "demo":
        print(json.dumps(core.demo(), ensure_ascii=False, indent=1))
        return 0
    if comando == "analisar":
        if len(argv) < 2:
            print("uso: ara245 analisar <arquivo.json>", file=sys.stderr)
            return 2
        with open(argv[1], encoding="utf-8") as fh:
            dados = json.load(fh)
        print(json.dumps(core.analisar(dados), ensure_ascii=False, indent=1))
        return 0
    if comando == "grafico":
        destino = argv[1] if len(argv) > 1 else "assets/grafico.svg"
        with open(destino, "w", encoding="utf-8") as fh:
            fh.write(core.grafico_svg())
        print(f"gráfico gravado em {destino}")
        return 0
    if comando == "serve":
        server.serve()
        return 0
    print(AJUDA, file=sys.stderr)
    return 2
