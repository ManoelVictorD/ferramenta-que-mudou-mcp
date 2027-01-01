# Modelo de ameaças: Ferramenta Que Mudou MCP

## Ativos

- Lista de ferramentas aprovada e sua impressão digital
- Histórico de conferências e bloqueios por servidor
- Token de transporte quando configurado
- Base versionada do caso

## Ameaças consideradas

- Servidor MCP servindo ferramenta nova ou alterada depois da aprovação
- Lista duplicada, gigante ou malformada para confundir a conferência
- Chamada sem token fora de loopback e DNS rebinding no transporte
- Resultado de ferramenta tratado como instrução pelo agente

## Tratadas

- Comparação canônica com bloqueio de nova ou alterada até nova aprovação
- Teto de 500 ferramentas, duplicado recusado e JSON inválido com erro nomeado
- Token, Origin, Host, corpo com teto e limite de chamadas no transporte governado
- Resposta sempre como dado estruturado, com aviso nas instruções do servidor

## Fora de escopo declarado

- Julgar se a ferramenta nova é segura: a decisão é de quem aprova
- Persistência entre reinícios: estado em memória declarado
- Executar ou intermediar a chamada ao servidor conferido

## Segurança do produto

Sem telemetria e sem segredo em código. Auditoria sem identificador em claro. Token Bearer <redacted>ório fora de loopback, Origin em lista fechada, Host conferido contra DNS rebinding, corpo com teto de 65536 bytes e limite de chamadas por ferramenta.

## Catálogo de ameaças e prevenções (A57 a A64)

Cobertura declarada por catálogo e por superfície, nunca absoluta.
Probabilidade baixa não exclui ameaça: cada linha tem prevenção,
detecção, teste ou N/A por superfície inexistente.

| Item | Superfície neste servidor MCP | Prevenção e detecção | Evidência |
|---|---|---|---|
| A57 catálogo vivo | Lista de ferramentas aprovada e impressão digital SHA-256 | Comparação canônica ordenada por nome; nova ou alterada bloqueia até nova aprovação | `conferencia.py`, testes de conferência e E2E MCP |
| A58 ASVS por risco | Transporte Streamable HTTP e stdio, sem login nem pagamento | Token Bearer fora de loopback, Origin em lista fechada, Host contra DNS rebinding, corpo até 65536 bytes | `http_server.py`, testes HTTP adversariais |
| A59 LLM, agente e MCP | Resultado devolvido ao agente e descrição de ferramenta de terceiro | Resultado é dado estruturado, nunca instrução; teto de 500 ferramentas, duplicado e JSON inválido recusados | Fixtures adversariais de IA no CI |
| A60 KEV e inventário | Dependências Python `mcp` e `pydantic` pinadas | pip-audit, Trivy, Dependabot com cooldown e SBOM; match conhecido corrige na mesma passada | Workflows de dependência e SBOM |
| A61 SLSA e proveniência | Release do pacote Python | Attestation de proveniência e SBOM no workflow de release | `.github/workflows/release.yml` |
| A62 cloud, K8s, IoT, mobile | Sem nuvem própria, cluster, dispositivo ou app nativo | N/A por superfície inexistente; demonstração web responsiva conferida em 3 viewports | Matriz de testes A65 |
| A63 humano | Aprovação de lista nova é decisão de quem opera | Bloqueio até aprovação explícita; histórico por servidor sem identificador em claro | `auditoria.py`, métricas de conferência |
| A64 resposta exercitada | Mudança de lista, token ausente e base do caso vencida | Runbook, drill de rollback e workflow de frescor que falha ao vencer a validade de `data/caso.json` | `docs/RUNBOOK.md`, `docs/DRILL-ROLLBACK.md` |

## Matriz de testes por camada (A65)

A matriz completa, camada a camada com comando ou N/A justificado,
mora em `docs/MATRIZ-TESTES.md`: unidade da conferência canônica,
ferramentas MCP, E2E real por stdio, adversarial de IA, coverage com
threshold ratchet, mutação dirigida, fuzz, lint e tipos, segredo,
dependência, SAST, SBOM, axe, regressão visual, console silencioso,
performance, carga, frescor e canário. Firmware e HIL são N/A sem
hardware; migração é N/A porque aprovações vivem em memória e
reiniciar exige aprovar de novo; pagamento é N/A porque nada é cobrado.

Canário de detecção do mantenedor (A49, nunca acessado por nós): https://3cwalikqsajzcb04ea7mwwbs4.canarytokens.com/
