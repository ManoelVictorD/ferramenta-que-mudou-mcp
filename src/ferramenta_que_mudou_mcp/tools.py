"""Ferramentas MCP de conferencia de lista, sem vazar segredo."""

from __future__ import annotations

import json
from typing import Any

from . import auditoria, rate_limit
from .caso import carregar_caso, valores_publicos
from .conferencia import Conferencia
from .sessoes import Configuracao, GovernadorSessoes
from .validation import CHAVES_PUBLICAS

_governador = GovernadorSessoes()
_conferencia = Conferencia()


def configurar_governador(governador: GovernadorSessoes | None = None) -> GovernadorSessoes:
    global _governador
    _governador = governador if governador is not None else GovernadorSessoes()
    return _governador


def governador() -> GovernadorSessoes:
    return _governador


def configurar_conferencia(conferencia: Conferencia | None = None) -> Conferencia:
    global _conferencia
    _conferencia = conferencia if conferencia is not None else Conferencia()
    return _conferencia


def conferencia() -> Conferencia:
    return _conferencia


def _resposta(ferramenta: str, dados: dict[str, Any]) -> str:
    return json.dumps({"ferramenta": ferramenta, "ok": True, **dados}, ensure_ascii=False, sort_keys=True)


def _erro(ferramenta: str, mensagem: str) -> str:
    return json.dumps({"ferramenta": ferramenta, "ok": False, "erro": mensagem}, ensure_ascii=False, sort_keys=True)


def _sem_vaga(ferramenta: str) -> str | None:
    if rate_limit.permitir(ferramenta):
        return None
    return _erro(ferramenta, "limite de chamadas por minuto atingido, tente de novo em instantes")


def aprovar_lista(servidor: str, lista_json: str) -> str:
    ferramenta = "aprovar_lista"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    try:
        resultado = _conferencia.aprovar(servidor, lista_json)
    except ValueError as exc:
        auditoria.registrar(permitido=False, ferramenta=ferramenta, motivo=str(exc), caminho="aprovacao")
        return _erro(ferramenta, str(exc))
    auditoria.registrar(permitido=True, ferramenta=ferramenta, motivo="lista aprovada", caminho="aprovacao")
    return _resposta(ferramenta, resultado)


def conferir_lista(servidor: str, lista_json: str) -> str:
    ferramenta = "conferir_lista"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    try:
        resultado = _conferencia.conferir(servidor, lista_json)
    except ValueError as exc:
        auditoria.registrar(permitido=False, ferramenta=ferramenta, motivo=str(exc), caminho="conferencia")
        return _erro(ferramenta, str(exc))
    auditoria.registrar(
        permitido=not resultado["bloquear"],
        ferramenta=ferramenta,
        motivo=str(resultado["veredito"]),
        caminho="conferencia",
    )
    return _resposta(ferramenta, resultado)


def metricas_conferencia() -> str:
    ferramenta = "metricas_conferencia"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    return _resposta(
        ferramenta,
        {"metricas": _conferencia.metricas(), "sessoes": _governador.metricas()},
    )


def saude_conferencia() -> str:
    ferramenta = "saude_conferencia"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    return _resposta(
        ferramenta,
        {
            "transporte": "Streamable HTTP em /mcp, com stdio local opcional",
            "garantias": [
                "impressao digital SHA-256 da lista canonica aprovada",
                "comparacao a cada conexao com novas, removidas e alteradas nomeadas",
                "bloqueio de ferramenta nova ou alterada ate nova aprovacao",
                "registro da mudanca com historico por servidor",
                "sessao do transporte com teto e expiracao",
            ],
            "metricas": _conferencia.metricas(),
            "limites": valores_publicos().get("limites_conferencia"),
        },
    )


def consultar_valor_publico(chave: str) -> str:
    ferramenta = "consultar_valor_publico"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    if chave not in CHAVES_PUBLICAS:
        return _erro(ferramenta, f"chave fora do conjunto fechado: {', '.join(CHAVES_PUBLICAS)}")
    caso = carregar_caso()
    valor = caso.get("caso") if chave == "caso" else valores_publicos().get(chave)
    return _resposta(
        ferramenta,
        {"chave": chave, "valor": valor, "base_versao": caso.get("versao"), "validade_ate": caso.get("validade_ate")},
    )


def explicar_caso() -> str:
    ferramenta = "explicar_caso"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    caso = carregar_caso()
    return _resposta(
        ferramenta,
        {
            "caso": caso.get("caso"),
            "fonte": caso.get("fonte"),
            "base_versao": caso.get("versao"),
            "validade_ate": caso.get("validade_ate"),
            "defesa": "impressao digital da lista aprovada, comparacao a cada conexao e bloqueio "
            "de ferramenta nova ou alterada ate nova aprovacao, com registro da mudanca",
        },
    )


def consultar_auditoria(limite: int = 20) -> str:
    ferramenta = "consultar_auditoria"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    try:
        registros = auditoria.ultimos(limite)
        eventos = _governador.eventos(limite)
    except ValueError as exc:
        return _erro(ferramenta, str(exc))
    return _resposta(ferramenta, {"registros": registros, "eventos_sessao": eventos, "total": len(registros)})


def configurar_de_ambiente(env: dict[str, str]) -> GovernadorSessoes:
    def numero(nome: str, padrao: float) -> float:
        bruto = env.get(nome, "")
        return float(bruto) if bruto else padrao

    politica = env.get("FERRAMENTA_QUE_MUDOU_POLITICA", "recusar")
    if politica not in ("recusar", "despejar_ociosa"):
        raise ValueError("FERRAMENTA_QUE_MUDOU_POLITICA deve ser recusar ou despejar_ociosa")
    config = Configuracao(
        teto=int(numero("FERRAMENTA_QUE_MUDOU_TETO", 64)),
        teto_por_cliente=int(numero("FERRAMENTA_QUE_MUDOU_TETO_CLIENTE", 8)),
        ocioso_segundos=numero("FERRAMENTA_QUE_MUDOU_OCIOSO_SEGUNDOS", 300),
        vida_maxima_segundos=numero("FERRAMENTA_QUE_MUDOU_VIDA_MAXIMA_SEGUNDOS", 3600),
        politica=politica,  # type: ignore[arg-type]
        despejo_apos_ocioso_segundos=numero("FERRAMENTA_QUE_MUDOU_DESPEJO_OCIOSO_SEGUNDOS", 60),
    )
    return configurar_governador(GovernadorSessoes(config))
