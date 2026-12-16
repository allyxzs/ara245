# ARA 245 — Canais de Avisos

![Demonstração do ARA 245](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo: megafone azul em mural de vidro com pontos de urgência">

> **Comunicados claros para turmas e equipes — quem confirmou, quem falta,
> o que reforçar antes do prazo.**

O ARA 245 organiza os avisos dos seus canais (turma, equipe, clube) num
mural por urgência, mede as **confirmações de leitura**, aponta os avisos
críticos que ainda não chegaram a todo mundo e avalia a **clareza** de cada
comunicado. Tudo roda na sua máquina: nenhum aviso é enviado, nenhuma lista
de pessoas sai daqui.

![Mural azul-vidro do ARA 245](assets/print.png)

## O que ele faz

- **Mural por urgência** — crítica, alta, média e baixa, com filtro por
  pílulas na página; dentro de cada nível, quem expira antes vem primeiro.
- **Confirmações de leitura** — taxa por aviso e por canal, quantos faltam
  confirmar e quais críticos estão abaixo de 80%.
- **Clareza do comunicado** — nota 0–100 com motivos: título direto, texto
  enxuto, ação ou prazo explícito, sem gritar em caixa alta.
- **Próximas ações** — recomendações concretas: reforçar, reescrever ou
  tirar do mural o que já expirou.
- **Privacidade** — segredos (`token=...`, `senha=...`) e e-mails que
  aparecerem no texto são mascarados na saída, nunca ecoados por inteiro.

## Demo conferida (offline, dados fictícios)

```console
$ ./bin/ara245 demo
{
 "agente": "ara245",
 "referencia": "2026-12-16",
 "total_avisos": 6,
 "ativos": 5,
 "expirados": 1,
 "taxa_confirmacao_geral": 77,
 "clareza_media": 91,
 "saude": 67,
 "criticos_pendentes": [
  "Prova de matemática mudou para sexta",
  "Troca de turno no feriado"
 ],
 ...
}
```

Na demo, a prova mudou de data mas só 70% da Turma 3B confirmaram — é o
primeiro item do mural e a primeira recomendação de reforço.

![Confirmações por canal](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só biblioteca padrão, zero dependências).

```bash
./bin/ara245 demo                                  # demonstração
./bin/ara245 analisar exemplo/avisos-exemplo.json  # seus canais e avisos
./bin/ara245 grafico assets/grafico.svg            # regenera o gráfico
./bin/ara245 serve                                 # http://127.0.0.1:2450
make check                                         # testes + diff do gráfico
```

## Formato de entrada

```json
{
  "referencia": "2026-12-16",
  "canais": [{"nome": "Turma 3B", "publico": "alunos e responsáveis"}],
  "avisos": [{
    "id": "a1", "titulo": "Prova de matemática mudou para sexta",
    "canal": "Turma 3B", "urgencia": "critica", "expira_em": "2026-12-18",
    "publico_total": 30, "confirmacoes": ["Aluno 01", "Aluno 02"],
    "texto": "A prova será sexta às 9h. Confirme a leitura até quinta."
  }]
}
```

## API local

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara245", "porta": 2450}` |
| `GET /api/demo` | análise da demonstração |
| `POST /api/analisar` | análise do JSON enviado no corpo |

O servidor escuta só em `127.0.0.1:2450`.

## Testes

```bash
python3 -m unittest discover -s tests -v   # 11 testes
```

Cobrem núcleo (mural, taxas, clareza, mascaramento), gráfico
determinístico e servidor (health, demo, POST, página).

## Privacidade

Local e privado por desenho: sem rede externa, sem CDN, sem telemetria.
O agente **não envia** avisos para ninguém — ele analisa o que você colar
ou o arquivo que indicar, e mascara segredos na saída.

## Licença

MIT © 2026 allyxzs
