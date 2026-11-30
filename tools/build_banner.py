"""Gera assets/devops-agent.svg com a identidade de mandasTeam/team-docs.

Adaptado de mandasTeam/product-owner (licença em tools/LICENSE).
Hendrick Goltzius, Vulcan (c. 1592), National Gallery of Art, CC0.
As licenças OFL das fontes acompanham os arquivos em tools/fonts/.
"""
from __future__ import annotations

import base64
import io
import math
import random
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
from fontTools.pens.svgPathPen import SVGPathPen  # noqa: E402
from fontTools.pens.transformPen import TransformPen  # noqa: E402
from svgkit import REDUCED_MOTION, Font, MissingGlyph, Theme, num, svg  # noqa: E402

FONTS = ROOT / "tools" / "fonts"
ART = ROOT / "tools" / "art" / "vulcan.png"
OUT = ROOT / "assets" / "devops-agent.svg"
HEAD = (0.582, 0.107)     # centro da cabeça, relativo ao recorte
HAMMER = (0.055, 0.415)   # cabeça do martelo, relativo ao recorte

# ----------------------------------------------------------------------------- tokens (BRAND.md §2)
T = Theme(card="#FBF8F1", line="#E3D6B8", text="#1A1712", soft="#4B4438", muted="#6E6656",
          accent="#8A6417", on_accent="#FBF8F1",
          extra={"pergaminho": "#F3ECDD", "ouro": "#C79A3A", "brasa": "#E9CF8E", "bronze": "#7A5716"})
X = T.extra

CONFIG = {
    "name": ("devops", "agent"),
    "repo": "mandasTeam/devops-agent",
    "tagline": "Do primeiro build ao rollback.",
    "about": [
        ("Agente DevOps em Markdown. Carregue a ficha e a ", "r"),
        ("SKILL.md", "a"),
        (" da tarefa para revisar a entrega ou diagnosticar um incidente.", "r"),
    ],
    "promises": ["estado do pipeline ou do ambiente",
                 "evidência da verificação",
                 "pendências e responsável pela próxima ação"],
    "terminal": ("~/devops-agent", "$ ls agents", "devops.md"),
    "plinth": "HEFESTO",
    "skills": [
        ("Workflow", "Confere se revisão, checks e regras de merge valem na branch de destino."),
        ("CI/CD", "Localiza a primeira falha do build ou dos testes e verifica a correção."),
        ("Release", "Confere o artefato, a aprovação e a saúde da versão após o deploy."),
        ("Infraestrutura", "Revisa o plano de IaC, o custo da mudança e a restauração de dados."),
        ("Segurança", "Revisa permissões, segredos e dependências com evidência sanitizada."),
        ("Observabilidade", "Compara métricas, logs e traces antes e depois de uma mitigação."),
    ],
}
# ----------------------------------------------------------------------------- peças da marca (team-docs)
class Glyphs:
    """Texto em path com glifo reaproveitado: cada glifo vira um <path id> em <defs> e cada
    ocorrência um <use>. Corta o SVG a menos da metade frente a um path por letra."""

    def __init__(self) -> None:
        self.ids: dict[tuple[int, str], str] = {}
        self.paths: list[str] = []

    def _glyph(self, font: Font, name: str) -> str | None:
        key = (id(font), name)
        if key not in self.ids:
            pen = SVGPathPen(font.gs, ntos=lambda v: str(round(v)))
            font.gs[name].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
            d = pen.getCommands()
            self.ids[key] = f"g{len(self.ids)}" if d else ""
            if d:
                self.paths.append(f'<path id="{self.ids[key]}" d="{d}"/>')
        return self.ids[key] or None

    def text(self, font: Font, s: str, size: float, x: float, y: float, fill: str,
             anchor: str = "start", tracking: float = 0) -> str:
        x -= {"start": 0, "middle": font.width(s, size, tracking) / 2, "end": font.width(s, size, tracking)}[anchor]
        sc = size / font.upem
        infos, pos = font._shape(s)
        uses, cx = [], 0.0
        for info, p in zip(infos, pos):
            if info.codepoint == 0:
                raise MissingGlyph(f"{font.name} sem glifo em {s!r}")
            gid = self._glyph(font, font.order[info.codepoint])
            if gid:
                uses.append(f'<use href="#{gid}" x="{round(cx + p.x_offset)}" y="{round(-p.y_offset)}"/>')
            cx += p.x_advance + tracking / sc
        return f'<g transform="translate({num(x)},{num(y)}) scale({sc:.5f})" fill="{fill}">{"".join(uses)}</g>'

    def rich(self, segs: list[tuple[str, Font, float, str]], x: float, y: float, max_w: float,
             lh: float) -> tuple[list[str], float]:
        """Parágrafo com trechos de estilos diferentes. Devolve as peças e a linha de base final."""
        words: list[list[tuple[str, Font, float, str]]] = [[]]
        for t, f, sz, col in segs:
            for i, part in enumerate(t.split(" ")):
                if i:
                    words.append([])
                if part:
                    words[-1].append((part, f, sz, col))
        out, cx, cy = [], 0.0, y
        for w in (w for w in words if w):
            ww = sum(f.width(t, sz) for t, f, sz, _ in w)
            sp = w[0][1].width(" ", w[0][2])
            if cx and cx + sp + ww > max_w:
                cx, cy = 0.0, cy + lh
            elif cx:
                cx += sp
            for t, f, sz, col in w:
                out.append(self.text(f, t, sz, x + cx, cy, col))
                cx += f.width(t, sz)
        return out, cy

    def defs(self) -> str:
        return "".join(self.paths)


W = 1200
X0 = 72
RX = 6
INSET = 14
G = Glyphs()

DEFS_GRAIN = ('<filter id="grain" x="0" y="0" width="100%" height="100%">'
              '<feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="4" stitchTiles="stitch"/>'
              '<feColorMatrix values="0 0 0 0 .48 0 0 0 0 .34 0 0 0 0 .09 0 0 0 .55 -.22"/></filter>')


def fonts() -> dict[str, Font]:
    bs, gm = FONTS / "BigShoulders[opsz,wght].ttf", FONTS / "GeistMono[wght].ttf"
    return {"display": Font(bs, wght=800, opsz=72), "body": Font(gm, wght=400), "bold": Font(gm, wght=600)}


def plate(w: int, h: int) -> list[str]:
    """Placa: mármore com grão de papel, borda veio e filete em ouro (a marca da chapa)."""
    return [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{RX}" fill="{T.card}" stroke="{T.line}" stroke-width="2"/>',
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{RX}" filter="url(#grain)"/>',
            f'<rect x="{INSET}" y="{INSET}" width="{w - 2 * INSET}" height="{h - 2 * INSET}" fill="none" '
            f'stroke="{X["ouro"]}" stroke-width="1"/>']


def rays(cx: float, cy: float, r0: float, r1: tuple[float, float], n: int, seed: int,
         a0: float = 0, a1: float = 360, width: float = 1.1, color: str | None = None) -> str:
    """Motivo: a fagulha. Raios finos em feixes saindo de um ponto."""
    rnd = random.Random(seed)
    d = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / n)
        bundle = 0.5 + 0.5 * math.sin(i * 0.9) * math.cos(i * 0.23)
        ln = r1[0] + (r1[1] - r1[0]) * max(0.0, min(1.0, bundle + rnd.uniform(-0.15, 0.15)))
        d.append(f"M{num(cx + r0 * math.cos(a))},{num(cy + r0 * math.sin(a))}"
                 f"L{num(cx + (r0 + ln) * math.cos(a))},{num(cy + (r0 + ln) * math.sin(a))}")
    return (f'<path d="{"".join(d)}" stroke="{color or X["ouro"]}" stroke-width="{width}" '
            f'stroke-linecap="round" fill="none"/>')


def dither(w: int, h: int, px: int = 1) -> str:
    """Estátua em ouro: dithering de 4 tons (transparente, brasa, ouro, bronze) sobre o recorte."""
    src = Image.open(ART).convert("LA").resize((w // px, h // px), Image.Resampling.LANCZOS)
    g, a = src.split()
    g = ImageOps.autocontrast(g, cutoff=1).point(lambda v: int(40 + v * 0.86))
    pal = Image.new("P", (1, 1))
    cols = [T.card, X["brasa"], X["ouro"], X["bronze"]]
    pal.putpalette([int(c[i:i + 2], 16) for c in cols for i in (1, 3, 5)] + [0] * (256 - 4) * 3)
    q = Image.merge("RGB", (g, g, g)).quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG)
    q.paste(0, mask=a.point(lambda v: 255 if v < 128 else 0))   # fora da figura = transparente
    buf = io.BytesIO()
    q.save(buf, "PNG", optimize=True, transparency=0, bits=2)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def sparks(cx: float, cy: float, seed: int) -> list[str]:
    """Fagulhas do martelo: pontos quadrados (o pixel do dithering) que piscam em tempos diferentes."""
    rnd = random.Random(seed)
    out = []
    for i in range(16):
        a = math.radians(rnd.uniform(150, 290))
        r = rnd.uniform(14, 78)
        s = rnd.choice((3, 4, 4, 6))
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        col = X["ouro"] if i % 3 else X["bronze"]
        out.append(f'<rect class="sp" style="animation-delay:{i * 0.37 % 2.6:.2f}s" x="{num(x)}" y="{num(y)}" '
                   f'width="{s}" height="{s}" fill="{col}"/>')
    return out


def terminal(x: float, y: float, w: float, f: dict[str, Font], lines: tuple[str, str, str]) -> list[str]:
    """Janela flutuante: pergaminho, barra em tinta, sombra chapada em ouro deslocada 6 px."""
    title, cmd, out = lines
    bar, h = 28, 92
    return [f'<rect x="{num(x + 6)}" y="{num(y + 6)}" width="{num(w)}" height="{h}" fill="{X["ouro"]}"/>',
            f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{h}" fill="{X["pergaminho"]}" stroke="{T.text}" stroke-width="1.5"/>',
            f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{bar}" fill="{T.text}"/>',
            G.text(f["body"], title, 15, x + 14, y + 19, fill=X["brasa"]),
            G.text(f["bold"], cmd, 17, x + 14, y + bar + 26, fill=T.accent),
            G.text(f["bold"], out, 17, x + 14, y + bar + 52, fill=T.text)]


def section_title(text: str, y: float, f: dict[str, Font]) -> list[str]:
    """Título de seção: display em tinta, régua de ouro e fagulha pequena na ponta."""
    size, x_end = 56, W - X0
    tw = f["display"].width(text, size)
    mid = y - f["display"].cap_height(size) / 2
    return [G.text(f["display"], text, size, X0, y, fill=T.text),
            f'<line x1="{num(X0 + tw + 24)}" y1="{num(mid)}" x2="{num(x_end - 40)}" y2="{num(mid)}" stroke="{X["ouro"]}" stroke-width="1.5"/>',
            rays(x_end - 18, mid, 5, (8, 22), 26, 3, width=1.2)]


def cmd_box(x: float, y: float, w: float, cmd: str, f: dict[str, Font], h: float = 46) -> list[str]:
    """Caixa de comando em tinta, como o git clone das pranchas de skill."""
    cs = f["body"].fit(cmd, 17, w - 32, floor=13)
    return [f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{h}" fill="{T.text}"/>',
            G.text(f["body"], cmd, cs, x + 16, y + h / 2 + f["body"].cap_height(cs) / 2, fill=X["brasa"])]


# ----------------------------------------------------------------------------- seções
def hero(c: dict, f: dict[str, Font]) -> tuple[list[str], list[str], float]:
    fh = 700
    aw, ah = Image.open(ART).size
    fw = fh * aw / ah
    fx, fy = 708, 74
    hx, hy = fx + fw * HEAD[0], fy + fh * HEAD[1]
    mx, my = fx + fw * HAMMER[0], fy + fh * HAMMER[1]
    py = fy + fh - 6                                   # topo do plinto
    defs = [f'<radialGradient id="fade" cx="{num(hx)}" cy="{num(hy)}" r="640" gradientUnits="userSpaceOnUse">'
            '<stop offset=".15" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>',
            f'<mask id="m"><rect width="{W}" height="{num(py)}" fill="url(#fade)"/></mask>',
            f'<clipPath id="in"><rect x="{INSET}" y="76" width="{W - 2 * INSET}" height="{num(py - 76)}"/></clipPath>']
    d = []
    # cabeçalho
    owner, name = c["repo"].split("/")
    d.append(f'<line x1="{X0}" y1="76" x2="{W - X0}" y2="76" stroke="{X["ouro"]}" stroke-width="1"/>')
    d.append(G.text(f["bold"], owner, 15, X0, 52, fill=T.text))
    d.append(G.text(f["body"], "/ " + name, 15, X0 + f["bold"].width(owner, 15) + 10, 52, fill=T.muted))
    d.append(G.text(f["body"], "github.com/" + c["repo"], 15, W - X0, 52, anchor="end", fill=T.accent))
    # sol da forja
    d.append(f'<g clip-path="url(#in)" mask="url(#m)">'
             f'{rays(hx, hy, 104, (120, 620), 180, 7, width=1)}'
             f'<circle cx="{num(hx)}" cy="{num(hy)}" r="96" fill="none" stroke="{X["ouro"]}" stroke-width="1.5"/>'
             f'<circle cx="{num(hx)}" cy="{num(hy)}" r="104" fill="none" stroke="{X["ouro"]}" stroke-width=".8" stroke-dasharray="2 5"/>'
             f'</g>')
    # plinto
    pw = 380
    px = hx - pw / 2
    d.append(f'<rect x="{num(px)}" y="{num(py)}" width="{pw}" height="58" fill="{X["pergaminho"]}" stroke="{X["ouro"]}" stroke-width="1.5"/>')
    d.append(f'<rect x="{num(px - 16)}" y="{num(py + 58)}" width="{pw + 32}" height="12" fill="{X["ouro"]}"/>')
    d.append(G.text(f["display"], c["plinth"], 30, hx, py + 29 + f["display"].cap_height(30) / 2,
                    anchor="middle", tracking=16, fill=T.accent))
    # estátua
    d.append(f'<image x="{num(fx)}" y="{fy}" width="{num(fw)}" height="{fh}" href="{dither(int(fw), fh)}" '
             f'style="image-rendering:pixelated"/>')
    d += sparks(mx - 6, my - 4, 5)
    # nome e apresentação
    for i, part in enumerate(c["name"]):
        size = f["display"].fit(part, 196, 620)
        d.append(G.text(f["display"], part, size, X0 - 6, 286 + i * 170, fill=T.text))
    d.append(G.text(f["bold"], c["tagline"], 26, X0, 528, fill=T.text))
    st = {"r": (f["body"], T.soft), "a": (f["bold"], T.accent)}
    parts, last = G.rich([(t, st[s][0], 19, st[s][1]) for t, s in c["about"]], X0, 576, 580, 31)
    d += parts
    y = last + 58
    d.append(G.text(f["body"], "o que entrega", 15, X0, y, fill=T.accent))
    for i, ln in enumerate(c["promises"]):
        yy = y + 36 + i * 31
        d.append(G.text(f["bold"], str(i + 1), 17, X0, yy, fill=T.accent))
        d.append(G.text(f["body"], ln, 17, X0 + 28, yy, fill=T.text))
    d += terminal(776, 604, 366, f, c["terminal"])
    return defs, d, max(py + 70, y + 36 + 2 * 31)


def skills(y: float, f: dict[str, Font]) -> tuple[list[str], float]:
    cards = section_title("Seis skills", y, f)
    gap, padding = 24, 24
    width = (W - 2 * X0 - 2 * gap) / 3
    top = y + 40
    for offset in (0, 3):
        row = CONFIG["skills"][offset:offset + 3]
        descriptions = [f["body"].wrap(desc, 17, width - 2 * padding) for _, desc in row]
        height = 98 + 25 * max(map(len, descriptions))
        for col, ((name, _), lines) in enumerate(zip(row, descriptions)):
            x = X0 + col * (width + gap)
            cards.append(f'<rect x="{num(x)}" y="{num(top)}" width="{num(width)}" height="{height}" '
                         f'fill="{X["pergaminho"]}" stroke="{T.line}" stroke-width="1.5"/>')
            cards.append(G.text(f["display"], name, 40, x + padding, top + 56, fill=T.text))
            for j, line in enumerate(lines):
                cards.append(G.text(f["body"], line, 17, x + padding, top + 95 + 25 * j, fill=T.soft))
        top += height + gap
    return cards, top


def main() -> None:
    f = fonts()
    defs, body, y = hero(CONFIG, f)
    cards, y = skills(y + 100, f)
    body.extend(cards)
    body.extend(section_title("Como usar", y + 72, f))
    body.extend(cmd_box(X0, y + 112, W - 2 * X0, "$ git clone https://github.com/mandasTeam/devops-agent.git", f))
    body.append(G.text(f["body"], "Use agents/devops.md como instrução e disponibilize skills/ ao assistente.",
                       19, X0, y + 205, fill=T.text))
    body.append(G.text(f["body"], "Em um chat, envie a ficha e o conteúdo da skill indicada para a tarefa.",
                       19, X0, y + 241, fill=T.soft))
    height = round(y + 308)
    style = ("@keyframes tw{0%,100%{opacity:0}45%{opacity:1}}.sp{opacity:0;animation:tw 2.6s ease-in-out infinite}"
             + REDUCED_MOTION + "@media (prefers-reduced-motion:reduce){.sp{opacity:.8}}")
    title = "devops-agent · Agente DevOps em Markdown com seis skills. Do primeiro build ao rollback."
    content = [f'<defs>{DEFS_GRAIN}{"".join(defs)}{G.defs()}</defs>', *plate(W, height), *body]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(svg(W, height, title, "".join(content), style), encoding="utf-8")


if __name__ == "__main__":
    main()
