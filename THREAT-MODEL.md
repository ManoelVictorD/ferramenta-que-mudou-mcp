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

Canário de detecção do mantenedor (A49, nunca acessado por nós): https://3cwalikqsajzcb04ea7mwwbs4.canarytokens.com/
