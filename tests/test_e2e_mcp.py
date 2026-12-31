"""E2E MCP real por stdio: listar ferramentas e chamar cada uma."""

import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

RAIZ = Path(__file__).resolve().parents[1]


async def test_e2e_stdio_ferramentas():
    ambiente = dict(os.environ)
    ambiente["PYTHONPATH"] = str(RAIZ / "src")
    parametros = StdioServerParameters(
        command=sys.executable,
        args=["-m", "ferramenta_que_mudou_mcp", "--transporte", "stdio"],
        env=ambiente,
    )
    async with stdio_client(parametros) as (leitura, escrita):
        async with ClientSession(leitura, escrita) as sessao:
            await sessao.initialize()
            nomes = {f.name for f in (await sessao.list_tools()).tools}
            assert nomes == {
                "metricas_conferencia",
                "saude_conferencia",
                "aprovar_lista",
                "conferir_lista",
                "consultar_valor_publico",
                "explicar_caso",
                "consultar_auditoria",
            }
            lista = '[{"name": "ler", "description": "le"}]'
            resultado = await sessao.call_tool("aprovar_lista", {"servidor": "exemplo", "lista_json": lista})
            assert json.loads(resultado.content[0].text)["ok"] is True
            resultado = await sessao.call_tool("conferir_lista", {"servidor": "exemplo", "lista_json": lista})
            assert json.loads(resultado.content[0].text)["bloquear"] is False
            resultado = await sessao.call_tool("explicar_caso", {})
            assert json.loads(resultado.content[0].text)["caso"]["divergentes"] == 2573
