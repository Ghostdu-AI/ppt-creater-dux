#!/usr/bin/env python3
"""Deck metrics gate for ppt-creater-dux. Standard library only.

Checks: font sizes, duplicate sentences, image aspect vs frame, top-level
bounds, optional text/background contrast, placeholder text.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import struct
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
C_NS = "http://schemas.openxmlformats.org/drawingml/2006/chart"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

EMU_PER_PX = 9525
FOOTER_TYPES = {"sldNum", "ftr", "dt"}
PLACEHOLDER_RE = re.compile(r"(?:\bXX%?\b|\bTODO\b|\bTBD\b|待补充|lorem ipsum)", re.I)
SENTENCE_SPLIT = re.compile(r"[。！？!?；;\n]+")
TRIM_PUNCT = re.compile(r"[\s\u3000，,。.！!？?；;：:、“”\"'‘’（）()\[\]【】《》<>—\-…·]+")

TONE_PATTERNS = [
    ("LEAD_IN", re.compile(
        r"(本页|本章)(将|主要|只|会)|(以下|下面|接下来)(是|为|将|我们|来看)|"
        r"让我们|众所周知|不难发现|值得注意的是|需要指出的是|综上所述|总而言之|总的来说"
    ), "引导句/元说明"),
    ("ERA_OPENING", re.compile(r"在当今|随着.{0,12}的发展|在.{0,8}时代|近年来"), "空泛时代开场"),
    ("BUZZWORD", re.compile(
        r"赋能|抓手|闭环|护城河|降本增效|全链路|底层逻辑|顶层设计|组合拳|生态化|聚焦聚力"
    ), "空泛商业词"),
    ("FAKE_CONTRAST", re.compile(r"不是.{1,24}而是"), "套路化对偶"),
    ("STACKED_ADJ", re.compile(
        r"(全面|深入|高效|精准|有力|持续|不断|显著|充分|切实|扎实)"
        r".{0,8}(全面|深入|高效|精准|有力|持续|不断|显著|充分|切实|扎实)"
    ), "形容词堆叠"),
    ("CLICHE_ENDING", re.compile(
        r"未来可期|再创辉煌|共同期待|谱写新篇章|迈上新台阶|注入新动能"
    ), "空泛结尾"),
]


def q(ns: str, tag: str) -> str:
    return f"{{{ns}}}{tag}"


def norm_sentence(text: str) -> str:
    return TRIM_PUNCT.sub("", text).lower()


def luminance(hex_color: str) -> float:
    color = hex_color.lstrip("#")
    if len(color) == 8:
        color = color[:6]
    if len(color) != 6:
        raise ValueError(hex_color)
    parts = [int(color[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def channel(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(c) for c in parts)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def image_size(data: bytes):
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        w, h = struct.unpack(">II", data[16:24])
        return w, h
    if data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        w, h = struct.unpack("<HH", data[6:10])
        return w, h
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            i += 2
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                continue
            if i + 2 > len(data):
                break
            seg_len = struct.unpack(">H", data[i : i + 2])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                          0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if i + 7 <= len(data):
                    h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                    return w, h
            if seg_len < 2:
                break
            i += seg_len
    return None


class Deck:
    def __init__(self, path: Path):
        self.path = path
        self.z = zipfile.ZipFile(path)
        self.names = set(self.z.namelist())
        self.slide_parts = self._slide_parts()
        self.slide_w, self.slide_h = self._slide_size()
        self.errors = []
        self.warnings = []
        self.stats = {
            "slides": len(self.slide_parts),
            "textChars": 0,
            "minFontPt": None,
            "maxFontPt": None,
            "unknownFontRuns": 0,
            "images": 0,
            "charts": 0,
            "tables": 0,
            "toneHits": 0,
        }
        self._sentences: dict[str, list[int]] = {}
        self._contrast_keys: set[tuple] = set()
        self._tone_keys: set[tuple] = set()
        self._tone_counts: dict[tuple, int] = {}

    def _slide_parts(self):
        try:
            pres = ET.fromstring(self.z.read("ppt/presentation.xml"))
            rels = ET.fromstring(self.z.read("ppt/_rels/presentation.xml.rels"))
            relmap = {
                rel.get("Id"): rel.get("Target")
                for rel in rels.findall(q(REL_NS, "Relationship"))
            }
            parts = []
            for sld in pres.findall(f".//{q(P_NS, 'sldId')}"):
                target = relmap.get(sld.get(q(R_NS, "id")))
                if not target:
                    continue
                part = target.lstrip("/") if target.startswith("/") else "ppt/" + target
                if part in self.names:
                    parts.append(part)
            if parts:
                return parts
        except Exception:
            pass
        numbered = []
        for name in self.names:
            m = re.match(r"ppt/slides/slide(\d+)\.xml$", name)
            if m:
                numbered.append((int(m.group(1)), name))
        return [name for _, name in sorted(numbered)]

    def _slide_size(self):
        try:
            pres = ET.fromstring(self.z.read("ppt/presentation.xml"))
            sz = pres.find(q(P_NS, "sldSz"))
            return int(sz.get("cx")), int(sz.get("cy"))
        except Exception:
            return 12192000, 6858000

    def error(self, code: str, slide: int, message: str):
        self.errors.append({"code": code, "slide": slide, "message": message})

    def warning(self, code: str, slide: int, message: str):
        self.warnings.append({"code": code, "slide": slide, "message": message})

    def _note_font(self, pt: float):
        mn, mx = self.stats["minFontPt"], self.stats["maxFontPt"]
        self.stats["minFontPt"] = pt if mn is None else min(mn, pt)
        self.stats["maxFontPt"] = pt if mx is None else max(mx, pt)

    def run(self, min_font_pt: float, aspect_tolerance: float, check_contrast: bool, check_tone: bool):
        for idx, part in enumerate(self.slide_parts):
            try:
                root = ET.fromstring(self.z.read(part))
            except Exception as exc:
                self.error("SLIDE_PARSE_FAILED", idx + 1, f"{part}: {exc}")
                continue
            self._check_slide(idx + 1, part, root, min_font_pt, aspect_tolerance,
                              check_contrast, check_tone)
        self._check_duplicates()
        for value, occurrences in sorted(self._sentences.items()):
            if len(occurrences) < 2:
                continue
            pages = ", ".join(str(p) for p in sorted(set(occurrences)))
            # normalized length is a rough proxy for the original length
            if len(value) >= 16:
                self.error("DUPLICATE_SENTENCE", occurrences[1],
                           f"重复句（{len(occurrences)} 次，页 {pages}）：{value[:40]}")
            elif len(value) >= 10:
                self.warning("DUPLICATE_SENTENCE", occurrences[1],
                             f"疑似重复（{len(occurrences)} 次，页 {pages}）：{value[:40]}")

    def _check_slide(self, page_no, part, root, min_font_pt, aspect_tolerance,
                     check_contrast, check_tone):
        slide_rels = self._slide_rels(part)
        background = None
        bg = root.find(f".//{q(P_NS, 'bg')}")
        if bg is not None:
            clr = bg.find(f".//{q(A_NS, 'srgbClr')}")
            if clr is not None:
                background = clr.get("val")

        sp_tree = root.find(f".//{q(P_NS, 'spTree')}")
        if sp_tree is not None:
            for child in list(sp_tree):
                self._check_bounds(page_no, child)

        text_chars = 0
        for sp in root.findall(f".//{q(P_NS, 'sp')}"):
            if self._is_footer(sp):
                continue
            for para in sp.findall(f".//{q(A_NS, 'p')}"):
                text = self._para_text(para)
                if not text:
                    continue
                text_chars += len(text)
                self._collect_sentences(page_no, text)
                if PLACEHOLDER_RE.search(text):
                    self.warning("PLACEHOLDER_TEXT", page_no,
                                 f"疑似占位文字：{text.strip()[:40]}")
                if check_tone:
                    self._check_tone(page_no, text)
                for rpr in para.findall(f".//{q(A_NS, 'rPr')}"):
                    self._check_font(page_no, rpr, min_font_pt)
                    if check_contrast and background:
                        self._check_contrast(page_no, rpr, background)
        self.stats["textChars"] += text_chars

        for tbl in root.findall(f".//{q(A_NS, 'tbl')}"):
            self.stats["tables"] += 1
            for cell in tbl.findall(f".//{q(A_NS, 'tc')}"):
                text = "".join(t.text or "" for t in cell.findall(f".//{q(A_NS, 't')}"))
                if text:
                    self._collect_sentences(page_no, text)
                    if check_tone:
                        self._check_tone(page_no, text)
                for rpr in cell.findall(f".//{q(A_NS, 'rPr')}"):
                    self._check_font(page_no, rpr, min_font_pt)

        for frame in root.findall(f".//{q(P_NS, 'graphicFrame')}"):
            if frame.find(f".//{q(C_NS, 'chart')}") is not None:
                self.stats["charts"] += 1

        for pic in root.findall(f".//{q(P_NS, 'pic')}"):
            self._check_image(page_no, pic, slide_rels, aspect_tolerance)

    def _slide_rels(self, part: str):
        folder, name = posixpath.split(part)
        rels_part = posixpath.join(folder, "_rels", name + ".rels")
        if rels_part not in self.names:
            return {}
        try:
            rels = ET.fromstring(self.z.read(rels_part))
        except Exception:
            return {}
        result = {}
        for rel in rels.findall(q(REL_NS, "Relationship")):
            target = rel.get("Target") or ""
            if target.startswith("/"):
                resolved = target.lstrip("/")
            else:
                resolved = posixpath.normpath(posixpath.join(folder, target))
            result[rel.get("Id")] = resolved
        return result

    @staticmethod
    def _is_footer(sp) -> bool:
        ph = sp.find(f".//{q(P_NS, 'nvPr')}/{q(P_NS, 'ph')}")
        if ph is None:
            return False
        return ph.get("type") in FOOTER_TYPES

    @staticmethod
    def _para_text(para) -> str:
        return "".join(t.text or "" for t in para.findall(f".//{q(A_NS, 't')}"))

    def _check_font(self, page_no, rpr, min_font_pt):
        sz = rpr.get("sz")
        if not sz:
            self.stats["unknownFontRuns"] += 1
            return
        try:
            pt = int(sz) / 100.0
        except ValueError:
            return
        self._note_font(pt)
        if pt < min_font_pt:
            self.error("FONT_TOO_SMALL", page_no,
                       f"字号 {pt:g}pt < {min_font_pt:g}pt")
        elif pt < 16:
            self.warning("FONT_SMALL", page_no, f"字号 {pt:g}pt 偏小（正文建议 16pt+）")

    def _check_contrast(self, page_no, rpr, background):
        color = rpr.find(f"{q(A_NS, 'solidFill')}/{q(A_NS, 'srgbClr')}")
        if color is None:
            return
        fg = color.get("val")
        if not fg:
            return
        sz = rpr.get("sz")
        pt = int(sz) / 100.0 if sz and sz.isdigit() else 18.0
        key = (page_no, fg, background)
        if key in self._contrast_keys:
            return
        self._contrast_keys.add(key)
        try:
            ratio = contrast_ratio(fg, background)
        except ValueError:
            return
        need = 3.0 if pt >= 24 else 4.5
        if ratio < need:
            self.warning("LOW_CONTRAST", page_no,
                         f"文字 {fg} / 背景 {background} 对比度 {ratio:.2f}:1 < {need}:1")

    def _collect_sentences(self, page_no, text):
        for part in SENTENCE_SPLIT.split(text):
            part = part.strip()
            if len(part) < 8:
                continue
            key = norm_sentence(part)
            if len(key) < 8:
                continue
            self._sentences.setdefault(key, []).append(page_no)

    def _check_tone(self, page_no, text):
        for code, pattern, label in TONE_PATTERNS:
            match = pattern.search(text)
            if not match:
                continue
            key = (page_no, code, text[:60])
            if key in self._tone_keys:
                continue
            count_key = (page_no, code)
            if self._tone_counts.get(count_key, 0) >= 2:
                continue
            self._tone_keys.add(key)
            self._tone_counts[count_key] = self._tone_counts.get(count_key, 0) + 1
            self.stats["toneHits"] += 1
            start = max(0, match.start() - 10)
            end = min(len(text), match.end() + 10)
            sample = text[start:end].strip()
            self.warning(f"AI_TONE_{code}", page_no, f"{label}：“{sample}”")

    def _check_bounds(self, page_no, elem):
        tag = elem.tag
        if tag == q(P_NS, "sp"):
            xfrm = elem.find(f"{q(P_NS, 'spPr')}/{q(A_NS, 'xfrm')}")
        elif tag == q(P_NS, "pic"):
            xfrm = elem.find(f"{q(P_NS, 'spPr')}/{q(A_NS, 'xfrm')}")
        elif tag == q(P_NS, "cxnSp"):
            xfrm = elem.find(f"{q(P_NS, 'spPr')}/{q(A_NS, 'xfrm')}")
        elif tag == q(P_NS, "graphicFrame"):
            xfrm = elem.find(q(P_NS, "xfrm"))
        elif tag == q(P_NS, "grpSp"):
            xfrm = elem.find(f"{q(P_NS, 'grpSpPr')}/{q(A_NS, 'xfrm')}")
        else:
            return
        if xfrm is None:
            return
        off = xfrm.find(q(A_NS, "off"))
        ext = xfrm.find(q(A_NS, "ext"))
        if off is None or ext is None:
            return
        try:
            x, y = int(off.get("x")), int(off.get("y"))
            cx, cy = int(ext.get("cx")), int(ext.get("cy"))
        except (TypeError, ValueError):
            return
        tol = EMU_PER_PX
        if x < -tol or y < -tol:
            self.error("NEGATIVE_POSITION", page_no, f"对象坐标 x={x}, y={y} 为负")
        if x + cx > self.slide_w + tol or y + cy > self.slide_h + tol:
            self.error("OUT_OF_BOUNDS", page_no,
                       f"对象超出画布：x+cx={x + cx}, y+cy={y + cy}")

    def _check_image(self, page_no, pic, rels, aspect_tolerance):
        blip = pic.find(f".//{q(A_NS, 'blip')}")
        if blip is None:
            return
        rid = blip.get(q(R_NS, "embed")) or blip.get(q(R_NS, "link"))
        target = rels.get(rid)
        if not target or target not in self.names:
            return
        self.stats["images"] += 1
        try:
            size = image_size(self.z.read(target))
        except Exception:
            return
        if not size or not size[0] or not size[1]:
            return
        xfrm = pic.find(f"{q(P_NS, 'spPr')}/{q(A_NS, 'xfrm')}")
        if xfrm is None:
            return
        ext = xfrm.find(q(A_NS, "ext"))
        if ext is None:
            return
        try:
            cx, cy = int(ext.get("cx")), int(ext.get("cy"))
        except (TypeError, ValueError):
            return
        if not cx or not cy:
            return
        frame_ratio = cx / cy
        image_ratio = size[0] / size[1]
        deviation = abs(frame_ratio / image_ratio - 1)
        if deviation > aspect_tolerance:
            self.error("IMAGE_ASPECT", page_no,
                       f"图片框与原图宽高比偏差 {deviation:.1%} > {aspect_tolerance:.0%}"
                       f"（框 {cx}x{cy}, 图 {size[0]}x{size[1]}）")

    def _check_duplicates(self):
        pass  # duplicates are resolved after all slides in run()


def main(argv=None):
    parser = argparse.ArgumentParser(description="PPTX metrics gate")
    parser.add_argument("pptx", help="path to .pptx")
    parser.add_argument("--json", action="store_true", help="emit JSON only")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    parser.add_argument("--min-font-pt", type=float, default=12.0)
    parser.add_argument("--aspect-tolerance", type=float, default=0.15)
    parser.add_argument("--check-contrast", action="store_true")
    parser.add_argument("--tone", action="store_true", help="scan AI writing tells")
    args = parser.parse_args(argv)

    path = Path(args.pptx)
    if not path.exists():
        print(json.dumps({"ok": False, "error": f"file not found: {path}"},
                         ensure_ascii=False))
        return 2

    try:
        deck = Deck(path)
        deck.run(args.min_font_pt, args.aspect_tolerance, args.check_contrast, args.tone)
    except zipfile.BadZipFile as exc:
        print(json.dumps({"ok": False, "error": f"invalid pptx: {exc}"},
                         ensure_ascii=False))
        return 2
    except Exception as exc:
        print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False))
        return 2

    ok = not deck.errors and not (args.strict and deck.warnings)
    result = {
        "ok": ok,
        "file": str(path.resolve()),
        "stats": deck.stats,
        "errors": deck.errors,
        "warnings": deck.warnings,
    }
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"file: {result['file']}")
        print(f"slides: {deck.stats['slides']}  minFontPt: {deck.stats['minFontPt']}")
        print(f"errors: {len(deck.errors)}  warnings: {len(deck.warnings)}")
        for item in deck.errors:
            print(f"  E {item['code']} p{item['slide']}: {item['message']}")
        for item in deck.warnings:
            print(f"  W {item['code']} p{item['slide']}: {item['message']}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
