# Matriz de testes: ferramenta-que-mudou-mcp (A65)

Ferramenta real com comando, nunca só menção. Threshold e orçamento
são ratchet medido: sobem em passadas seguintes, nunca descem abaixo
do já alcançado. O produto confere a lista de ferramentas aprovada:
impressão digital SHA-256 da lista canônica, bloqueio de ferramenta
nova ou alterada e histórico por servidor.

| Camada | Ferramenta real | Comando | O que prova |
|---|---|---|---|
| Unidade da conferência | pytest | `pytest -q tests/test_tools.py` | Aprovar, conferir igual, nova bloqueia, alterada bloqueia, removida nomeada, duplicado e lista acima de 500 recusados |
| Transporte HTTP | pytest | `pytest -q tests/test_http.py` | Token fora de loopback, Origin, Host, corpo com teto, erro sem eco |
| E2E MCP real | cliente MCP por stdio | `pytest -q tests/test_e2e_mcp.py` | Lista as ferramentas, aprova e confere de ponta a ponta |
| Adversarial de IA | fixtures de injeção | `python scripts/ia_adversarial_check.py` | Descrição hostil não vira instrução nem libera ferramenta nova |
| Coverage com threshold | pytest-cov e coverage | `pytest -q --cov=ferramenta_que_mudou_mcp` | `fail_under` ratchet em `pyproject.toml` |
| Mutação com break | mutação dirigida da conferência | `python scripts/mutation_check.py` | Mutante que libera alterada precisa morrer |
| Fuzz | atheris | `python fuzz/fuzz_validate.py` | Lista arbitrária nunca passa sem conferência |
| Lint, formato e tipos | ruff, mypy, bandit | comandos no CI | Bloqueante |
| Segredo | Gitleaks e TruffleHog | workflows no CI | Histórico completo |
| Dependência | pip-audit, Trivy, Dependabot com cooldown | workflows no CI | Bloqueante |
| SAST | CodeQL e Semgrep | workflows no CI | SARIF no code scanning |
| SBOM | Syft SPDX | workflow no CI | Artefato de 30 dias |
| Axe | axe-core | `node scripts/axe-check.mjs` | Zero critical e serious na demonstração |
| Regressão visual | Playwright, 3 viewports | `python scripts/visual_regression.py` | Baselines versionadas |
| Console silencioso | Playwright ouvindo console e pageerror | `python scripts/check_console.py` | Zero mensagens nos 3 viewports |
| Performance | orçamento de bytes da demonstração | `node scripts/perf-budget.mjs` | Teto em `scripts/perf-budget.json` |
| Carga | k6 contra o servidor local | `k6 run tests/carga.k6.js` | Conferência repetida sem 5xx |
| Frescor de dados | validade da base e workflow agendado | `python scripts/check_frescor.py` | Base 2026.12.31 válida até 2027-03-31 |
| Canário A49 | trava por sessão de arquivo | workflow `canary-trava` | URL no README e no THREAT-MODEL, nunca acessada |

Camadas sem superfície: firmware e HIL são N/A, não há hardware.
Migração é N/A: aprovações vivem em memória e reiniciar exige aprovar
de novo, seguro e declarado. Mobile nativo é N/A, a demonstração é web
responsiva. Pagamento é N/A, nada é cobrado. GAP aberto conhecido:
nenhum nesta matriz; camada nova entra com teste ou N/A justificado.

## Confirmacao e regressao apos correcao (ESP-14, 2026-12-23)

Criterio do catalogo inserido em 2026-12-22. Fonte: ISTQB Certified
Tester Foundation Level Syllabus v4.0, secao 2.2.3. Toda correcao de
defeito reexecuta o caso que falhou nas mesmas condicoes, provando a
correcao, e roda a regressao por analise de impacto do entorno
afetado, provando que a mudanca nao quebrou o resto. O caso que
provou a correcao fica guardado na suite, nunca so no relatorio.
Conferencia desta passada: nenhum GAP aberto real nesta matriz; cada
camada tem teste com comando ou N/A por superficie inexistente.
