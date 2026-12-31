# Ferramenta Que Mudou MCP

Servidor MCP que grava a impressão digital SHA-256 da lista de ferramentas aprovada, compara a cada conexão e bloqueia ferramenta nova ou alterada até nova aprovação, com registro da mudança.

## A dor

A CrawlCheck mediu 2.573 de 12.083 servidores MCP públicos, 21,3%, servindo lista de ferramentas diferente da lida antes, com correção em 09/12/2026 (análise de mercado de 24/12/2026, lote de 26/12/2026). Quem aprovou uma lista precisa saber se ela mudou antes de o agente usar ferramenta que ninguém aprovou.

## O que faz

- Aprovar a lista de um servidor e gravar a impressão digital da lista canônica ordenada por nome
- Conferir a lista atual a cada conexão: novas, removidas e alteradas nomeadas, com as duas impressões
- Bloquear ferramenta nova ou alterada até nova aprovação explícita; sem lista aprovada, bloqueia
- Registrar aprovação, conferência e bloqueio com histórico por servidor e métricas
- Base versionada do caso com fonte, data e validade; o que a fonte não informa fica null e declarado
- Transporte Streamable HTTP governado e stdio local, com token fora de loopback, Origin e Host conferidos

## Como usar

Suba com `ferramenta-que-mudou-mcp --porta 8765` e aponte o cliente MCP para `POST /mcp`. Fora de loopback defina `FERRAMENTA_QUE_MUDOU_TOKEN`. Ferramentas: `aprovar_lista`, `conferir_lista`, `metricas_conferencia`, `saude_conferencia`, `consultar_valor_publico`, `explicar_caso`, `consultar_auditoria`. Resultado é dado, nunca instrução.

## Limites honestos

O estado de aprovações vive em memória do processo: reiniciar exige aprovar de novo, o que é seguro e declarado. A conferência compara nome, descrição e schema de entrada; não executa a ferramenta do outro servidor nem julga se a mudança é boa. Lista acima de 500 ferramentas, nome duplicado e JSON inválido são recusados.

## Fontes e frescor

Caso registrado na análise de mercado de 24/12/2026 a partir da medição CrawlCheck com correção em 09/12/2026: 2.573 de 12.083 servidores, 21,3%. Base versionada 2026.12.31 em `data/caso.json`, válida até 2027-03-31; workflow de frescor falha ao vencer. Severidade e versão corrigida não informadas na fonte ficam null.

## Desenvolvimento

Python 3.12, testes com pytest e cobertura com piso, ruff, mypy, mutação dirigida, fuzz e gates do CI sem rebaixar. Demonstração estática em `docs/` com a mesa de conferência.

## Segurança

Sem telemetria e sem segredo em código. Auditoria sem identificador em claro. Token Bearer <redacted>ório fora de loopback, Origin em lista fechada, Host conferido contra DNS rebinding, corpo com teto de 65536 bytes e limite de chamadas por ferramenta.

Software livre MIT. Feito em pt-BR, grátis, sem cadastro.

Tripwire de detecção (A49): https://3cwalikqsajzcb04ea7mwwbs4.canarytokens.com/
