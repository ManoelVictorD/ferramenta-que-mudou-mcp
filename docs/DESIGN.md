# Design: Ferramenta Que Mudou MCP

## Identidade

Mesa de conferência de lista: tinta verde escura #17201c, papel claro #eef2e4, selo dourado #b7791f para bloqueio e verde #276749 para igual, Georgia nos títulos e Verdana no corpo. Estrutura própria: topo de tinta, painel de conferência com selo comparador, fichas de ferramenta marcadas nova, alterada ou igual, grade de garantias e uso. Sem paleta da consultoria e sem travessão.

## Referências de direção

Arsenal aplicado: modelcontextprotocol/typescript-sdk sustenta falar o protocolo MCP com ferramentas nomeadas e resultado estruturado, evidência em `src/ferramenta_que_mudou_mcp/server.py` e no teste E2E por stdio. ChromeDevTools/chrome-devtools-mcp sustenta expor capacidade como ferramenta conferível e nomeada, decisão de nomear novas, removidas e alteradas em vez de um sim ou não opaco, evidência em `src/ferramenta_que_mudou_mcp/conferencia.py` e `tests/test_tools.py`.

## Estados da interface

Aguardando conferência, lista aprovada, igual libera, nova ou alterada bloqueia, removida avisa, sem aprovação bloqueia, carregando a base, erro com tentar de novo e vazio antes da primeira conferência.

## Práticas de UX (ESP)

Jornada da tarefa principal: entrada guiada até o resultado com fonte. Blueprint de serviço: interface local, núcleo puro, saída exportável. Percurso cognitivo: perguntas fechadas, sem campo de dado sensível. Divulgação progressiva: ajuda contextual e detalhe no resultado. Validação por tree testing registrada como hipótese.
