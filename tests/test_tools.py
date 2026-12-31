"""Ferramentas: conferencia, caso e auditoria sem segredo em claro."""

import json
import os
import stat

import pytest

from ferramenta_que_mudou_mcp import auditoria, rate_limit, server, tools
from ferramenta_que_mudou_mcp.conferencia import Conferencia, comparar, impressao_digital
from ferramenta_que_mudou_mcp.sanitize import validar_texto
from ferramenta_que_mudou_mcp.sessoes import Configuracao, GovernadorSessoes

LISTA = json.dumps([{"name": "ler", "description": "le", "inputSchema": {"type": "object"}}])
LISTA_NOVA = json.dumps(
    [
        {"name": "ler", "description": "le", "inputSchema": {"type": "object"}},
        {"name": "apagar", "description": "apaga", "inputSchema": {"type": "object"}},
    ]
)
LISTA_ALTERADA = json.dumps([{"name": "ler", "description": "le e escreve", "inputSchema": {"type": "object"}}])


@pytest.fixture(autouse=True)
def limpar():
    rate_limit.limpar()
    auditoria.limpar()
    tools.configurar_governador(GovernadorSessoes(Configuracao(teto=4, teto_por_cliente=4)))
    tools.configurar_conferencia(Conferencia())
    yield


def test_aprovar_e_conferir_igual():
    aprovacao = json.loads(tools.aprovar_lista("exemplo", LISTA))
    assert aprovacao["ok"] and len(aprovacao["impressao"]) == 64
    conferencia = json.loads(tools.conferir_lista("exemplo", LISTA))
    assert conferencia["mudou"] is False and conferencia["bloquear"] is False


def test_nova_e_alterada_bloqueiam():
    tools.aprovar_lista("exemplo", LISTA)
    nova = json.loads(tools.conferir_lista("exemplo", LISTA_NOVA))
    assert nova["bloquear"] is True and nova["novas"] == ["apagar"]
    alterada = json.loads(tools.conferir_lista("exemplo", LISTA_ALTERADA))
    assert alterada["bloquear"] is True and alterada["alteradas"] == ["ler"]
    metricas = json.loads(tools.metricas_conferencia())
    assert metricas["metricas"]["bloqueios"] == 2


def test_sem_aprovacao_bloqueia_e_removida_avisa():
    sem = json.loads(tools.conferir_lista("desconhecido", LISTA))
    assert sem["bloquear"] is True
    tools.aprovar_lista("exemplo", LISTA_NOVA)
    removida = json.loads(tools.conferir_lista("exemplo", LISTA))
    assert removida["removidas"] == ["apagar"] and removida["bloquear"] is False


def test_lista_invalida_e_erro_nomeado():
    assert not json.loads(tools.aprovar_lista("exemplo", "nao json"))["ok"]
    assert not json.loads(tools.aprovar_lista("", LISTA))["ok"]
    duplicada = json.dumps([{"name": "ler"}, {"name": "ler"}])
    assert not json.loads(tools.aprovar_lista("exemplo", duplicada))["ok"]
    with pytest.raises(ValueError):
        impressao_digital([{"description": "sem nome"}])
    assert comparar(LISTA, LISTA)["mudou"] is False


def test_valores_publicos_e_caso():
    caso = json.loads(tools.explicar_caso())
    assert caso["caso"]["divergentes"] == 2573
    assert caso["caso"]["medidos"] == 12083
    assert caso["caso"]["severidade"] is None
    assert caso["base_versao"] == "2026.12.31"
    assert json.loads(tools.consultar_valor_publico("checklist_conferencia"))["ok"]
    assert not json.loads(tools.consultar_valor_publico("../../etc/passwd"))["ok"]
    saude = json.loads(tools.saude_conferencia())
    assert saude["ok"] and len(saude["garantias"]) == 5
    assert saude["limites"]["max_ferramentas"] == 500


def test_auditoria_sem_sessao_em_claro():
    sid = tools.governador().abrir("cliente")
    tools.metricas_conferencia()
    resposta = json.loads(tools.consultar_auditoria())
    assert sid not in json.dumps(resposta)
    assert not json.loads(tools.consultar_auditoria(0))["ok"]


def test_ferramentas_do_servidor():
    assert json.loads(server.aprovar_lista("exemplo", LISTA))["ok"]
    assert json.loads(server.conferir_lista("exemplo", LISTA))["ok"]
    assert json.loads(server.metricas_conferencia())["ok"]
    assert json.loads(server.saude_conferencia())["ok"]
    assert json.loads(server.consultar_valor_publico("recusas"))["ok"]
    assert json.loads(server.explicar_caso())["ok"]
    assert json.loads(server.consultar_auditoria(5))["ok"]


def test_configurar_de_ambiente():
    gov = tools.configurar_de_ambiente(
        {
            "FERRAMENTA_QUE_MUDOU_TETO": "9",
            "FERRAMENTA_QUE_MUDOU_TETO_CLIENTE": "3",
            "FERRAMENTA_QUE_MUDOU_POLITICA": "despejar_ociosa",
        }
    )
    assert gov.configuracao.teto == 9 and gov.configuracao.politica == "despejar_ociosa"
    with pytest.raises(ValueError):
        tools.configurar_de_ambiente({"FERRAMENTA_QUE_MUDOU_POLITICA": "outra"})


def test_auditoria_em_arquivo_0600(tmp_path, monkeypatch):
    destino = tmp_path / "auditoria.log"
    monkeypatch.setenv("FERRAMENTA_QUE_MUDOU_AUDITORIA", str(destino))
    auditoria.registrar(
        permitido=True, ferramenta="metricas_conferencia", motivo="ok", caminho="segredo", bytes_lidos=1
    )
    assert stat.S_IMODE(os.stat(destino).st_mode) == 0o600
    assert "segredo" not in destino.read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        auditoria.ultimos(0)


def test_limite_de_chamadas_e_texto():
    for _ in range(120):
        assert rate_limit.permitir("x", agora=1000.0)
    assert not rate_limit.permitir("x", agora=1000.0)
    assert rate_limit.permitir("x", agora=1061.0)
    with pytest.raises(ValueError):
        validar_texto("a" * 501)
    with pytest.raises(ValueError):
        validar_texto("invisível\u200b")
    with pytest.raises(ValueError):
        validar_texto(123)  # type: ignore[arg-type]


def test_conferencia_ramos_restantes():
    from ferramenta_que_mudou_mcp.conferencia import impressao_ferramenta, normalizar_lista

    assert normalizar_lista({"tools": [{"nome": "b"}, {"nome": "a"}]})[0]["name"] == "a"
    assert normalizar_lista({"ferramentas": [{"name": "x", "schema": {"type": "object"}}]})[0]["inputSchema"]
    assert len(impressao_ferramenta({"name": "x"})) == 64
    conf = Conferencia()
    conf.aprovar("s", LISTA)
    conf.aprovar("s", LISTA_NOVA)
    assert conf.historico("s", 1)[-1]["acao"] == "aprovacao"
    assert conf.historico("nada") == []
    with pytest.raises(ValueError):
        normalizar_lista(123)
    with pytest.raises(ValueError):
        normalizar_lista([{"name": "x"}] * 501)
    with pytest.raises(ValueError):
        normalizar_lista(["nao-objeto"])


def test_ferramentas_limite_e_erros():
    for _ in range(120):
        rate_limit.permitir("aprovar_lista")
    assert not json.loads(tools.aprovar_lista("s", LISTA))["ok"]
    rate_limit.limpar()
    assert not json.loads(tools.conferir_lista("s", "nao json"))["ok"]
