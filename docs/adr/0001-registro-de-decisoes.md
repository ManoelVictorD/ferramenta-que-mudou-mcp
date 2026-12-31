# ADR 0001: sessão com teto e prazo por construção

Contexto: confiar na lista lida uma vez é a falha do caso CrawlCheck: 2.573 de 12.083 servidores servindo lista diferente da lida antes. Sem impressão digital e comparação a cada conexão, ferramenta nova ou alterada entra sem aprovação.

Decisão: governador único com teto global e por cliente, expiração por ociosidade, vida máxima absoluta e política declarada de recusa ou despejo auditado da mais ociosa. Sessão em memória, relógio injetável, trava sob concorrência, erro genérico e auditoria sem identificador em claro.

Consequência: acima do teto o cliente recebe 429 e tenta depois, ou perde a sessão mais ociosa com registro. Em troca, o limite é provado em carga no CI e nenhuma sessão fica retida até reiniciar.
