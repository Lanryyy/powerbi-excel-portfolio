"""Primitivas para gerar arquivos .figcraft por script (zip com document.json).

Um .figcraft é um zip com `document.json`: `nodes` por id, `transform` [a,b,c,d,x,y] relativo ao pai,
`fills` RGBA 0-1, texto com `style` e `auto_resize: height`. Gerar por Python e abrir com `file.open`
é muito mais rápido que centenas de `node.create`.

Regras aprendidas: usar só segmentos ortogonais em vetores; fontes que renderizam: Segoe UI e Bahnschrift.
"""
import json
import zipfile

UI = "Segoe UI"
NUM = "Bahnschrift"


def rgba(hex_color, alpha=1.0):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    if len(h) == 8:
        alpha = int(h[6:8], 16) / 255
    return {"r": round(r, 7), "g": round(g, 7), "b": round(b, 7), "a": round(alpha, 7)}


def paint(hex_color, opacity=1.0):
    return {"type": "solid", "color": rgba(hex_color), "opacity": opacity, "visible": True, "blend": "normal"}


def br(v, dec=1):
    """Número no formato brasileiro (1.234,5)."""
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


class Doc:
    def __init__(self, nome):
        self.nome = nome
        self.nodes = {}
        self._next = 2
        self.nodes[1] = {"id": 1, "name": nome, "type": "page", "background": rgba("#D9D4CF"), "flows": [],
                         "prototype": {"device": "None", "background": rgba("#1E1E1E"), "rotation": "portrait"},
                         "guides": [], "children": [], "width": 0, "height": 0}

    # ---------------------------------------------------------------- núcleo
    def _add(self, parent, node):
        nid = self._next
        self._next += 1
        node["id"] = nid
        node["parent"] = parent
        node.setdefault("blend", "normal")
        self.nodes[parent].setdefault("children", []).append(nid)
        self.nodes[nid] = node
        return nid

    def tela(self, nome, w=1920, h=1080, fill="#FFFFFF", x=None, y=0):
        """Quadro de topo (uma tela). Telas são enfileiradas na horizontal."""
        if x is None:
            x = sum(self.nodes[c]["width"] + 120 for c in self.nodes[1]["children"])
        n = {"name": nome, "type": "frame", "transform": [1, 0, 0, 1, x, y], "width": w, "height": h,
             "fills": [paint(fill)], "clip": True}
        return self._add(1, n)

    def stroke(self, nid, color, weight=1, align="inside"):
        self.nodes[nid]["strokes"] = [paint(color)]
        self.nodes[nid]["stroke"] = {"weight": weight, "align": align, "sides": None, "cap_start": "none",
                                     "cap_end": "none", "join": "miter", "miter_limit": 4, "dashes": []}

    def sombra(self, nid, alpha=0.07, radius=8, dy=2):
        self.nodes[nid]["effects"] = [{"type": "dropShadow", "color": rgba("#000000", alpha), "offset": [0, dy],
                                       "radius": radius, "spread": 0, "blend": "normal", "show_behind": False,
                                       "visible": True}]

    def opacidade(self, nid, v):
        self.nodes[nid]["opacity"] = v
        return nid

    # ---------------------------------------------------------------- formas
    def frame(self, parent, name, x, y, w, h, fill=None, clip=False, radius=None, stroke=None, shadow=False):
        n = {"name": name, "type": "frame", "transform": [1, 0, 0, 1, x, y], "width": w, "height": h,
             "fills": [paint(fill)] if fill else [], "clip": clip}
        if radius is not None:
            n["corners"] = {"radii": radius if isinstance(radius, list) else [radius] * 4, "smoothing": 0}
        nid = self._add(parent, n)
        if stroke:
            self.stroke(nid, stroke)
        if shadow:
            self.sombra(nid)
        return nid

    def rect(self, parent, name, x, y, w, h, fill, radius=None, stroke=None, opacity=None):
        n = {"name": name, "type": "rectangle", "transform": [1, 0, 0, 1, x, y], "width": w, "height": h,
             "fills": [paint(fill)] if fill else []}
        if radius is not None:
            n["corners"] = {"radii": radius if isinstance(radius, list) else [radius] * 4, "smoothing": 0}
        if opacity is not None:
            n["opacity"] = opacity
        nid = self._add(parent, n)
        if stroke:
            self.stroke(nid, stroke)
        return nid

    def dot(self, parent, name, x, y, d, color):
        n = {"name": name, "type": "ellipse", "start": 0, "sweep": 6.283185307179586, "inner": 0,
             "transform": [1, 0, 0, 1, x, y], "width": d, "height": d, "fills": [paint(color)]}
        return self._add(parent, n)

    def line(self, parent, name, x, y, w, color, weight=1, dashes=None):
        n = {"name": name, "type": "line", "transform": [1, 0, 0, 1, x, y], "width": w, "height": 0,
             "strokes": [paint(color)],
             "stroke": {"weight": weight, "align": "center", "sides": None, "cap_start": "none", "cap_end": "none",
                        "join": "miter", "miter_limit": 4, "dashes": dashes or []}}
        return self._add(parent, n)

    def text(self, parent, name, x, y, chars, size, w, color, family=UI, style="Regular", align="left",
             opacity=None, spacing=0):
        lines = chars.count("\n") + 1
        n = {"name": name, "type": "text", "characters": chars,
             "style": {"font_family": family, "font_style": style, "font_size": size, "line_height": {"unit": "auto"},
                       "letter_spacing": {"unit": "percent", "value": spacing}, "decoration": "none",
                       "case": "original", "fills": None, "link": None},
             "auto_resize": "height", "align_h": align, "transform": [1, 0, 0, 1, x, y], "width": w,
             "height": round(size * 1.34 * lines), "fills": [paint(color)],
             "child_layout": {"sizing_h": "fixed", "sizing_v": "hug", "absolute": False, "min_w": None, "max_w": None,
                              "min_h": None, "max_h": None, "grid_column": None, "grid_row": None,
                              "grid_column_span": 0, "grid_row_span": 0}}
        if opacity is not None:
            n["opacity"] = opacity
        return self._add(parent, n)

    # ---------------------------------------------------------------- saída
    def documento(self):
        return {"format": "figcraft", "version": 1, "imageIndex": [], "name": self.nome, "pages": [1],
                "nodes": {str(k): v for k, v in self.nodes.items()}, "next_id": self._next, "styles": [],
                "variables": {"collections": [], "variables": []}, "current_page": 1, "document_colors": [],
                "comments": []}

    def salvar(self, caminho):
        with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("document.json", json.dumps(self.documento(), ensure_ascii=False))
