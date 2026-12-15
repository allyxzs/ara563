# <img src="assets/logo.svg" width="44" align="left" alt="logo"> ARA 563 · ONGs & Voluntariado

![demo](assets/demo.gif)

**O cartaz da campanha, com a caixa de doações embaixo.**

Agente local para ONGs acompanharem projetos sociais e suas metas, doadores recorrentes, escalas e horas voluntárias.

> **Ressalva honesta:** este agente só organiza os registros da ONG; não emite recibo fiscal nem substitui a contabilidade.

## O que faz

- Projetos com meta, arrecadado, progresso, falta, prazo e situação (em captação, meta atingida, prazo vencido)
- Doadores recorrentes e receita mensal recorrente
- Horas voluntárias por pessoa e por projeto, e próximas escalas
- CLI (`demo`, `analisar`, `grafico`, `serve`), API JSON local e interface web

Tudo roda **na sua máquina**: o servidor escuta só em `127.0.0.1:5630`,
não há rede externa, CDN, telemetria nem dependências — só a biblioteca
padrão de Python. Seus dados ficam nos seus arquivos JSON.

## Demonstração (saída real, determinística e offline)

```console
$ ./bin/ara563 demo
ARA 563 — ONGs & Voluntariado · demo (referência 2026-12-15, dados fictícios)
meta geral: R$ 38.440,00 de R$ 45.000,00 (85,4%)
projetos:
  mutirão de moradia: R$ 25.000,00 de R$ 25.000,00 (100,0%) — meta atingida, prazo 2026-12-31
  horta comunitária: R$ 9.840,00 de R$ 12.000,00 (82,0%) — em captação, prazo 2027-02-28
  biblioteca do bairro: R$ 3.600,00 de R$ 8.000,00 (45,0%) — em captação, prazo 2027-03-31
doadores recorrentes: 4 · receita recorrente R$ 1.030,00/mês
horas voluntárias registradas: 46 h
  Ana: 12 h
  Lúcia: 8 h
  Marcos: 8 h
próximas escalas:
  2026-12-19 · Lúcia — mutirão de moradia (8 h)
  2026-12-19 · Marcos — mutirão de moradia (8 h)
  2026-12-20 · Ana — horta comunitária (4 h)
  2026-12-20 · Sara — horta comunitária (4 h)
  2026-12-21 · João — biblioteca do bairro (6 h)
```

## A interface — o cartaz de campanha e a caixa de doações

![print da interface](assets/print.png)

Cartaz de papel colado com fita adesiva nos cantos, faixa verde de campanha, termômetros de meta listrados e a caixa de doações de papelão com abas abertas e fenda.

## Gráfico gerado pelo próprio código

![gráfico](assets/grafico.svg)

Gerado pelo comando `grafico`, byte a byte determinístico (o `make check`
confere com `diff`).

## Como rodar

```console
./bin/ara563 demo
./bin/ara563 analisar exemplo/ong.json
./bin/ara563 serve   # http://127.0.0.1:5630
```

Requer Python 3.11+ (só biblioteca padrão). Sem instalar nada além disso.

## API local (JSON)

- `GET /api/health` → `{"ok": true, "agente": "ara563", "porta": 5630}`
- `GET /api/demo` → resumo da demo (projetos, doadores, horas, escalas)
- `POST /api/analisar` com `{"dados": {...}, "referencia": "AAAA-MM-DD"}` → mesmo resumo para os seus dados

## Testes

```console
make check   # unittest + demo + gráfico byte a byte + exemplo
```

Cobrem o núcleo de cálculo/organização, a demo e o gráfico determinísticos
e o servidor (health, demo, POST principal e a página).

## Privacidade

Nada sai da máquina: sem contas, sem nuvem, sem rastreamento. Os dados de
exemplo são fictícios.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE). Família ARA 5xx ·
Agentes de Domínio.
