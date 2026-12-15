"""CLI do ARA 563: demo, analisar, grafico, serve."""

import json
import sys

from . import core
from .server import PORTA, servir

USO = """ARA 563 — ONGs & Voluntariado (local e privado)
Uso:
  ara563 demo                     demonstração determinística offline
  ara563 analisar arquivo.json [AAAA-MM-DD]
                                  resume uma ONG JSON (exemplo/ong.json)
  ara563 grafico [arquivo.svg]    gera o gráfico SVG (padrão: stdout)
  ara563 serve                    interface web em http://127.0.0.1:5630
  ara563 --version | --help
Só organiza os registros; não emite recibo fiscal nem substitui a contabilidade.
"""


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    comando = args[0] if args else "demo"
    try:
        if comando in ("--help", "-h", "help"):
            print(USO, end="")
        elif comando in ("--version", "version"):
            print("ara563", core.VERSAO)
        elif comando == "demo":
            print(core.demo(), end="")
        elif comando == "grafico":
            if len(args) > 1:
                with open(args[1], "w", encoding="utf-8") as f:
                    f.write(core.grafico_svg())
                print("gráfico escrito em", args[1])
            else:
                print(core.grafico_svg(), end="")
        elif comando == "analisar":
            if len(args) < 2:
                raise ValueError("uso: ara563 analisar arquivo.json [AAAA-MM-DD]")
            with open(args[1], encoding="utf-8") as f:
                dados = json.load(f)
            referencia = args[2] if len(args) > 2 else core.HOJE_DEMO
            print(json.dumps(core.analisar(dados, referencia),
                             ensure_ascii=False, indent=2))
        elif comando == "serve":
            servir(int(args[1]) if len(args) > 1 else PORTA)
        else:
            print(USO, end="")
            return 2
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as e:
        print("erro:", e, file=sys.stderr)
        return 1
    return 0
