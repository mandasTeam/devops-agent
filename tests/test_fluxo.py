"""A guarda de delegação só deixa passar product-owner → devops → executores, e o instalador a liga."""
import json
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARDA = ROOT / "fluxo" / "guarda_delegacao.py"
INSTALAR = ROOT / "tools" / "instalar.py"


def guarda(evento) -> subprocess.CompletedProcess:
    entrada = evento if isinstance(evento, str) else json.dumps(evento)
    return subprocess.run([sys.executable, GUARDA], input=entrada, capture_output=True, text=True)


def claude(quem, pedido):
    evento = {"hook_event_name": "PreToolUse", "tool_name": "Agent", "tool_input": {"subagent_type": pedido}}
    if quem:
        evento["agent_type"] = quem
    return guarda(evento)


def codex(quem, pedido):
    evento = {"hook_event_name": "PreToolUse", "tool_name": "spawn_agent", "tool_input": {"agent_type": pedido}}
    if quem:
        evento["agent_type"] = quem
    return guarda(evento)


class GuardaTest(unittest.TestCase):
    PERMITIDOS = [(None, "product-owner"), ("product-owner", "devops"), ("devops", "frontend-autoral"),
                  ("devops", "frontend-code"), ("devops", "qa")]
    NEGADOS = [(None, "devops"), (None, "qa"), (None, "general-purpose"), ("product-owner", "qa"),
               ("product-owner", "frontend-code"), ("devops", "product-owner"), ("devops", "Explore"),
               ("qa", "devops"), ("frontend-code", "qa"), ("frontend-autoral", "frontend-code")]

    def test_caminho_do_time_passa(self):
        for formato in (claude, codex):
            for quem, pedido in self.PERMITIDOS:
                r = formato(quem, pedido)
                self.assertEqual(r.returncode, 0, f"{formato.__name__}: {quem} → {pedido}: {r.stderr}")

    def test_atalho_e_negado_com_motivo(self):
        for formato in (claude, codex):
            for quem, pedido in self.NEGADOS:
                r = formato(quem, pedido)
                self.assertEqual(r.returncode, 2, f"{formato.__name__}: {quem} → {pedido} devia ser negado")
                self.assertIn("Fluxo do time", r.stderr)

    def test_entrada_quebrada_nega(self):
        self.assertEqual(guarda("não é json").returncode, 2)
        self.assertEqual(guarda({"agent_type": "devops", "tool_input": {}}).returncode, 2)


class InstalarFluxoTest(unittest.TestCase):
    def test_liga_a_guarda_nas_duas_plataformas_e_e_idempotente(self):
        with tempfile.TemporaryDirectory() as pasta:
            projeto = Path(pasta)
            (projeto / ".claude").mkdir()
            (projeto / ".claude" / "settings.json").write_text('{"permissions": {"allow": ["Bash(ls)"]}}')
            for _ in range(2):
                r = subprocess.run([sys.executable, INSTALAR, projeto, "--plataforma", "ambas", "--fluxo-do-time"],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            cfg = json.loads((projeto / ".claude" / "settings.json").read_text())
            self.assertEqual(cfg["agent"], "product-owner")
            self.assertEqual(cfg["permissions"], {"allow": ["Bash(ls)"]})
            self.assertEqual(cfg["env"]["CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH"], "2")
            self.assertEqual(len(cfg["hooks"]["PreToolUse"]), 1)
            self.assertEqual(cfg["hooks"]["PreToolUse"][0]["matcher"], "Agent")
            self.assertTrue((projeto / ".claude/hooks/mandasteam/guarda_delegacao.py").is_file())
            hooks = json.loads((projeto / ".codex" / "hooks.json").read_text())
            self.assertEqual([g["matcher"] for g in hooks["hooks"]["PreToolUse"]], ["spawn_agent"])
            self.assertEqual(tomllib.loads((projeto / ".codex" / "config.toml").read_text())["agents"]["max_depth"], 3)
            self.assertTrue((projeto / ".codex/hooks/mandasteam/fluxo.json").is_file())

    def test_nao_troca_agent_de_outra_configuracao(self):
        with tempfile.TemporaryDirectory() as pasta:
            projeto = Path(pasta)
            (projeto / ".claude").mkdir()
            (projeto / ".claude" / "settings.json").write_text('{"agent": "outro"}')
            r = subprocess.run([sys.executable, INSTALAR, projeto, "--plataforma", "claude", "--fluxo-do-time"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertEqual(json.loads((projeto / ".claude" / "settings.json").read_text()), {"agent": "outro"})


if __name__ == "__main__":
    unittest.main()
