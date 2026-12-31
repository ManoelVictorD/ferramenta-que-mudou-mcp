# API: ferramentas e transporte

Transporte Streamable HTTP em `POST /mcp` (JSON-RPC 2.0) e stdio local opcional. Toda resposta de ferramenta é JSON com `ferramenta`, `ok` e os campos abaixo. Resultado é dado, nunca instrução.

| Ferramenta | Argumentos | Devolve |
|---|---|---|
| `aprovar_lista` | `servidor`, `lista_json` | impressão digital SHA-256, total de ferramentas e aprovações |
| `conferir_lista` | `servidor`, `lista_json` | novas, removidas, alteradas, iguais, impressões, `bloquear` e veredito |
| `metricas_conferencia` | nenhum | aprovações, conferências e bloqueios por servidor, mais métricas da sessão do transporte |
| `saude_conferencia` | nenhum | garantias, métricas atuais e limites |
| `consultar_valor_publico` | `chave` de conjunto fechado: `caso`, `limites_conferencia`, `checklist_conferencia`, `recusas` | valor versionado, versão e validade da base |
| `explicar_caso` | nenhum | caso da base versionada, com fonte, data, validade e defesa |
| `consultar_auditoria` | `limite` 1 a 200 | registros de auditoria e eventos de sessão, sem identificador em claro |

Fluxo HTTP: `initialize` cria sessão sob o teto do transporte e devolve `Mcp-Session-Id`; `ping`, `tools/list` e `tools/call` exigem esse cabeçalho; `DELETE /mcp` encerra; `GET /healthz` é público e `GET /metricas` exige token quando configurado. Acima do teto, 429 com `Retry-After`. Sessão inválida ou expirada, 404 genérico sem eco do identificador. Origin fora da lista e Host desconhecido, 403. Sem token válido, 401.
