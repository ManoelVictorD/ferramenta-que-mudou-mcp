# Produto: Ferramenta Que Mudou MCP

Servidor MCP que grava a impressão digital SHA-256 da lista de ferramentas aprovada, compara a cada conexão e bloqueia ferramenta nova ou alterada até nova aprovação, com registro da mudança.

## Dor validada

A CrawlCheck mediu 2.573 de 12.083 servidores MCP públicos, 21,3%, servindo lista de ferramentas diferente da lida antes, com correção em 09/12/2026 (análise de mercado de 24/12/2026, lote de 26/12/2026). Quem aprovou uma lista precisa saber se ela mudou antes de o agente usar ferramenta que ninguém aprovou.

## Entrega

- Aprovar a lista de um servidor e gravar a impressão digital da lista canônica ordenada por nome
- Conferir a lista atual a cada conexão: novas, removidas e alteradas nomeadas, com as duas impressões
- Bloquear ferramenta nova ou alterada até nova aprovação explícita; sem lista aprovada, bloqueia
- Registrar aprovação, conferência e bloqueio com histórico por servidor e métricas
- Base versionada do caso com fonte, data e validade; o que a fonte não informa fica null e declarado
- Transporte Streamable HTTP governado e stdio local, com token fora de loopback, Origin e Host conferidos

## Limites

O estado de aprovações vive em memória do processo: reiniciar exige aprovar de novo, o que é seguro e declarado. A conferência compara nome, descrição e schema de entrada; não executa a ferramenta do outro servidor nem julga se a mudança é boa. Lista acima de 500 ferramentas, nome duplicado e JSON inválido são recusados.

## Critérios de aceite

- Lista igual libera, nova ou alterada bloqueia, removida avisa
- Sem aprovação bloqueia
- Impressão muda com conteúdo e não muda com ordem
- Caso com fonte e data, campo sem fonte em null

## Práticas de produto (ESP-01 a ESP-06)

Árvore de oportunidade: resolver a dor declarada sem coletar dado desnecessário. Classes de Kano: Obrigatória (resultado correto com fonte), Unidimensional (mais conferência, mais confiança), Atrativa (texto e exportação prontos), Indiferente (tema), Reversa (pedir dado sensível, que nunca entra). CD3: atrasar custa a dor repetida. Pré-mortem: se falhar, foi por fonte vencida sem aviso. Hipótese registrada sem amostra: quem confere antes decide melhor.
