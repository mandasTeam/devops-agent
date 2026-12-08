#!/usr/bin/env python3
"""Guarda de delegação do time: só deixa criar subagente pelo caminho PO → DevOps → executores.

Roda como hook `PreToolUse` no Claude Code (ferramenta `Agent`) e no Codex (ferramenta
`spawn_agent`). Lê do stdin o JSON do hook: `agent_type` é quem chama (ausente na sessão principal
sem agente) e `tool_input.subagent_type` (Claude Code) ou `tool_input.agent_type` (Codex) é quem
seria criado. Permite só os pares de `fluxo.json`, ao lado deste arquivo. Nega com código 2 e o
motivo no stderr, a forma que as duas ferramentas tratam como bloqueio. Qualquer erro também nega:
uma guarda que falha aberta não garante nada.

    echo '{"agent_type":"devops","tool_name":"Agent","tool_input":{"subagent_type":"qa"}}' | python3 guarda_delegacao.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

PRINCIPAL = "(sessão principal)"


def decidir(evento: dict, fluxo: dict[str, list[str]]) -> tuple[bool, str]:
    entrada = evento.get("tool_input") or {}
    pedido = entrada.get("subagent_type") or entrada.get("agent_type")
    quem = evento.get("agent_type") or PRINCIPAL
    if not pedido:
        return False, f"{quem} tentou criar um subagente sem tipo; o fluxo do time exige um agente nomeado."
    permitidos = fluxo.get(quem, [])
    if pedido in permitidos:
        return True, ""
    if permitidos:
        alvo = ", ".join(permitidos)
        return False, (f"Fluxo do time: {quem} só delega para {alvo}, não para {pedido}. "
                       f"Mande o pedido para {alvo}, que distribui o trabalho.")
    return False, (f"Fluxo do time: {quem} não delega para outros agentes. Devolva a pendência no "
                   f"seu JSON de saída, com `destino`, e quem chamou você encaminha.")


def main() -> int:
    try:
        fluxo = json.loads((Path(__file__).resolve().parent / "fluxo.json").read_text(encoding="utf-8"))["delega"]
        evento = json.load(sys.stdin)
        ok, motivo = decidir(evento, fluxo)
    except Exception as erro:  # falha fechada
        ok, motivo = False, f"guarda de delegação não conseguiu decidir ({erro}); criação de subagente negada."
    if ok:
        return 0
    print(motivo, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
