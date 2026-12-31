"""Conferencia de lista de ferramentas MCP contra a lista aprovada.

Dor: a CrawlCheck mediu 2.573 de 12.083 servidores MCP publicos
(21,3%) servindo lista de ferramentas diferente da lida antes, com
correcao em 09/12/2026 (analise de mercado de 24/12/2026). Quem
aprova uma lista precisa saber se ela mudou: impressao digital
SHA-256 da lista canonica, comparacao a cada conexao e bloqueio de
ferramenta nova ou alterada ate nova aprovacao, com registro.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any

MAX_FERRAMENTAS = 500
MAX_NOME = 128


def _canonico(valor: Any) -> Any:
    if isinstance(valor, dict):
        return {str(k): _canonico(valor[k]) for k in sorted(valor, key=str)}
    if isinstance(valor, (list, tuple)):
        return [_canonico(item) for item in valor]
    if isinstance(valor, (str, int, float, bool)) or valor is None:
        return valor
    return str(valor)


def normalizar_ferramenta(bruta: Any) -> dict[str, Any]:
    if not isinstance(bruta, dict):
        raise ValueError("ferramenta deve ser objeto com nome")
    nome = str(bruta.get("name") or bruta.get("nome") or "").strip()
    if not nome or len(nome) > MAX_NOME:
        raise ValueError("nome de ferramenta vazio ou longo demais")
    return {
        "name": nome,
        "description": str(bruta.get("description") or bruta.get("descricao") or ""),
        "inputSchema": _canonico(bruta.get("inputSchema") or bruta.get("schema") or {}),
    }


def normalizar_lista(bruta: Any) -> list[dict[str, Any]]:
    if isinstance(bruta, str):
        try:
            bruta = json.loads(bruta)
        except json.JSONDecodeError as exc:
            raise ValueError("lista de ferramentas nao e JSON valido") from exc
    if isinstance(bruta, dict):
        bruta = bruta.get("tools") or bruta.get("ferramentas") or []
    if not isinstance(bruta, list):
        raise ValueError("lista de ferramentas deve ser lista")
    if len(bruta) > MAX_FERRAMENTAS:
        raise ValueError(f"lista acima de {MAX_FERRAMENTAS} ferramentas recusada")
    ferramentas = [normalizar_ferramenta(item) for item in bruta]
    nomes = [f["name"] for f in ferramentas]
    if len(set(nomes)) != len(nomes):
        raise ValueError("nome de ferramenta duplicado na lista")
    return sorted(ferramentas, key=lambda f: f["name"])


def impressao_digital(lista: Any) -> str:
    canonica = json.dumps(normalizar_lista(lista), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonica.encode("utf-8")).hexdigest()


def impressao_ferramenta(ferramenta: dict[str, Any]) -> str:
    canonica = json.dumps(normalizar_ferramenta(ferramenta), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonica.encode("utf-8")).hexdigest()


def comparar(aprovada: Any, atual: Any) -> dict[str, Any]:
    lista_aprovada = normalizar_lista(aprovada)
    lista_atual = normalizar_lista(atual)
    mapa_aprovada = {f["name"]: impressao_ferramenta(f) for f in lista_aprovada}
    mapa_atual = {f["name"]: impressao_ferramenta(f) for f in lista_atual}
    novas = sorted(set(mapa_atual) - set(mapa_aprovada))
    removidas = sorted(set(mapa_aprovada) - set(mapa_atual))
    alteradas = sorted(
        nome for nome in set(mapa_aprovada) & set(mapa_atual) if mapa_aprovada[nome] != mapa_atual[nome]
    )
    iguais = sorted(
        nome for nome in set(mapa_aprovada) & set(mapa_atual) if mapa_aprovada[nome] == mapa_atual[nome]
    )
    mudou = bool(novas or removidas or alteradas)
    return {
        "mudou": mudou,
        "bloquear": bool(novas or alteradas),
        "novas": novas,
        "removidas": removidas,
        "alteradas": alteradas,
        "iguais": iguais,
        "impressao_aprovada": impressao_digital(lista_aprovada),
        "impressao_atual": impressao_digital(lista_atual),
        "veredito": (
            "bloquear ferramenta nova ou alterada ate nova aprovacao"
            if novas or alteradas
            else "lista igual a aprovada" if not removidas else "ferramenta removida: conferir se era esperada"
        ),
    }


@dataclass
class RegistroAprovacao:
    servidor: str
    impressao: str
    ferramentas: list[dict[str, Any]]
    aprovacoes: int = 1
    conferencias: int = 0
    bloqueios: int = 0
    historico: list[dict[str, Any]] = field(default_factory=list)


class Conferencia:
    """Estado local de aprovacoes por servidor, sem rede."""

    def __init__(self) -> None:
        self._registros: dict[str, RegistroAprovacao] = {}

    def aprovar(self, servidor: str, lista: Any) -> dict[str, Any]:
        nome = str(servidor or "").strip()[:MAX_NOME]
        if not nome:
            raise ValueError("servidor vazio")
        ferramentas = normalizar_lista(lista)
        impressao = impressao_digital(ferramentas)
        anterior = self._registros.get(nome)
        registro = RegistroAprovacao(
            servidor=nome,
            impressao=impressao,
            ferramentas=ferramentas,
            aprovacoes=(anterior.aprovacoes + 1) if anterior else 1,
            conferencias=anterior.conferencias if anterior else 0,
            bloqueios=anterior.bloqueios if anterior else 0,
            historico=list(anterior.historico) if anterior else [],
        )
        registro.historico.append({"acao": "aprovacao", "impressao": impressao, "total": len(ferramentas)})
        self._registros[nome] = registro
        return {
            "servidor": nome,
            "impressao": impressao,
            "total_ferramentas": len(ferramentas),
            "aprovacoes": registro.aprovacoes,
        }

    def conferir(self, servidor: str, lista: Any) -> dict[str, Any]:
        nome = str(servidor or "").strip()[:MAX_NOME]
        registro = self._registros.get(nome)
        if registro is None:
            return {
                "servidor": nome,
                "mudou": True,
                "bloquear": True,
                "veredito": "sem lista aprovada: aprovar antes de usar",
                "novas": [f["name"] for f in normalizar_lista(lista)],
                "removidas": [],
                "alteradas": [],
            }
        resultado = comparar(registro.ferramentas, lista)
        registro.conferencias += 1
        if resultado["bloquear"]:
            registro.bloqueios += 1
        registro.historico.append(
            {
                "acao": "conferencia",
                "mudou": resultado["mudou"],
                "bloquear": resultado["bloquear"],
                "novas": resultado["novas"],
                "alteradas": resultado["alteradas"],
                "removidas": resultado["removidas"],
            }
        )
        return {"servidor": nome, **resultado}

    def metricas(self) -> dict[str, Any]:
        return {
            "servidores_aprovados": len(self._registros),
            "aprovacoes": sum(r.aprovacoes for r in self._registros.values()),
            "conferencias": sum(r.conferencias for r in self._registros.values()),
            "bloqueios": sum(r.bloqueios for r in self._registros.values()),
            "servidores": [
                {
                    "servidor": r.servidor,
                    "impressao": r.impressao,
                    "total_ferramentas": len(r.ferramentas),
                    "conferencias": r.conferencias,
                    "bloqueios": r.bloqueios,
                }
                for r in sorted(self._registros.values(), key=lambda item: item.servidor)
            ],
        }

    def historico(self, servidor: str, limite: int = 20) -> list[dict[str, Any]]:
        registro = self._registros.get(str(servidor or "").strip()[:MAX_NOME])
        if registro is None:
            return []
        limite_ok = max(1, min(200, int(limite)))
        return registro.historico[-limite_ok:]
