"""Flat-ODF document builder → high-quality PDF through LibreOffice."""
from __future__ import annotations

import base64
import os
import re
from typing import Dict, List, Optional, Sequence, Tuple
from xml.sax.saxutils import escape

NS = (
    'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
    'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
    'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
    'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
    'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
    'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
    'xmlns:xlink="http://www.w3.org/1999/xlink" '
    'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" '
    'xmlns:dc="http://purl.org/dc/elements/1.1/" '
    'xmlns:meta="urn:oasis:names:tc:opendocument:xmlns:meta:1.0" '
    'xmlns:number="urn:oasis:names:tc:opendocument:xmlns:datastyle:1.0" '
    'xmlns:loext="urn:org:documentfoundation:names:experimental:office:xmlns:loext:1.0"'
)


def x(value) -> str:
    return escape(str(value if value is not None else ""))


class Doc:
    def __init__(self, brand, title: str = "Website Audit", subtitle: str = "",
                 header_footer: bool = True) -> None:
        self.brand = brand
        self.header_footer = header_footer
        self.title = title
        self.subtitle = subtitle
        self.ink = brand.ink or "#0B1B33"
        self.accent = brand.color or "#1F5EFF"
        self.good = "#0B7A50"
        self.warn = "#A56A0A"
        self.bad = "#C0353A"
        self.muted = "#5A6B85"
        self.line = "#DDE3EC"
        self.soft = "#F2F5FA"
        self._auto: List[str] = []
        self._master: List[str] = []
        self._body: List[str] = []
        self._imgs: List[Tuple[str, str]] = []
        self._n = 0
        self._para_styles: Dict[str, str] = {}
        self._text_styles: Dict[str, str] = {}
        self._cell_styles: Dict[str, str] = {}
        self._table_styles: Dict[str, str] = {}
        self._frame_styles: Dict[str, str] = {}
        self._first_page_used = False
        self._define_common()

    # ------------------------------------------------------------------ styles
    def _name(self, prefix: str) -> str:
        self._n += 1
        return f"{prefix}{self._n}"

    def _define_common(self) -> None:
        self.psize = 10.0
        self.ps("BodyText", size=10.0, color=self.ink, line=128, space_after=0.16)
        self.ps("LeadText", size=11.5, color="#33475F", line=140, space_after=0.22)
        self.ps("H1Big", size=26, bold=True, color=self.ink, space_before=0, space_after=0.25, line=112)
        self.ps("H2Section", size=17, bold=True, color=self.ink, space_before=0.55, space_after=0.22, line=115)
        self.ps("H3Sub", size=11.5, bold=True, color=self.ink, space_before=0.35, space_after=0.12, line=120)
        self.ps("Eyebrow", size=7.5, bold=True, color=self.accent, space_after=0.06, line=110)
        self.ps("SmallText", size=8.0, color=self.muted, space_after=0.12, line=125)
        self.ps("TinyText", size=7.0, color=self.muted, space_after=0.06, line=120)
        self.ps("CheckTitle", size=10.0, bold=True, color=self.ink, space_before=0.18, space_after=0.05, line=120)
        self.ps("CellBodyP", size=8.6, color="#33475F", space_after=0.0, line=122)
        self.ps("CellHeadP", size=8.0, bold=True, color="#FFFFFF", space_after=0.0, line=118)
        self.ps("CellBoldP", size=8.6, bold=True, color=self.ink, space_after=0.0, line=122)
        self.ps("CodeP", size=7.2, color="#213A57", bg="#F7F9FC", border="#DDE3EC",
                padding=0.22, mono=True, space_after=0.18, line=118)
        self.ps("SectionBreak", size=2, space_before=0, space_after=0, break_before=True)
        self.ps("CoverTitle", size=30, bold=True, color="#FFFFFF", space_before=0.2, space_after=0.1, line=108)
        self.ps("CoverSub", size=12, color="#C9D7F2", space_after=0.1, line=125)
        self.ps("CoverSmall", size=8.5, color="#9DB5E8", space_after=0.05, line=120)
        self.ps("WhiteP", size=9.5, color="#FFFFFF", space_after=0.0, line=125)

        # text (inline) styles
        self.ts("Bold", bold=True)
        self.ts("Mono", mono=True, size=8.2)
        self.ts("Accent", color=self.accent, bold=True)
        self.ts("Muted", color=self.muted)
        self.ts("Good", color=self.good, bold=True)
        self.ts("Warn", color=self.warn, bold=True)
        self.ts("Bad", color=self.bad, bold=True)
        self.ts("White", color="#FFFFFF")
        self.ts("WhiteBold", color="#FFFFFF", bold=True)

        self.cs("CellBody", bg="#FFFFFF", border=self.line, padding=0.18)
        self.cs("CellAlt", bg="#FAFBFE", border=self.line, padding=0.18)
        self.cs("CellHead", bg=self.ink, border=self.ink, padding=0.18)
        self.cs("CellAccent", bg=self.accent, border=self.accent, padding=0.18)
        self.cs("CellSoft", bg=self.soft, border=self.line, padding=0.22)
        self.cs("CellGood", bg="#EAF7F1", border="#BFE7D6", padding=0.2)
        self.cs("CellWarn", bg="#FDF6E8", border="#F0DDB4", padding=0.2)
        self.cs("CellBad", bg="#FCEDEE", border="#F3C9CC", padding=0.2)
        self.cs("CellDark", bg=self.ink, border=self.ink, padding=0.45)
        self.cs("CellCTA", bg=self.ink, border=self.ink, padding=0.4)

        # Cover page paragraph: switches to the header-less master page.
        self._auto.append(
            '<style:style style:name="CoverStart" style:family="paragraph">'
            '<style:paragraph-properties fo:margin-top="0cm" fo:margin-bottom="0cm" '
            'fo:line-height="100%" style:master-page-name="First"/>'
            '<style:text-properties style:font-name="Lato" fo:font-size="1pt" fo:color="#FFFFFF"/>'
            '</style:style>'
        )


    def ps(
        self,
        name: str,
        size: float = 10.0,
        bold: bool = False,
        color: str = "#0B1B33",
        bg: Optional[str] = None,
        border: Optional[str] = None,
        padding: Optional[float] = None,
        break_before: bool = False,
        space_before: float = 0.0,
        space_after: float = 0.16,
        line: int = 125,
        mono: bool = False,
        align: str = "",
        keep: bool = False,
    ) -> str:
        if name in self._para_styles:
            return self._para_styles[name]
        sid = name
        props = [
            f'fo:margin-top="{space_before}cm"',
            f'fo:margin-bottom="{space_after}cm"',
            f'fo:line-height="{line}%"',
        ]
        if break_before:
            props.append('fo:break-before="page"')
        if align:
            props.append(f'fo:text-align="{align}"')
        if bg:
            props.append(f'fo:background-color="{bg}"')
        if border:
            props.append(f'fo:border="0.5pt solid {border}"')
        if padding is not None:
            props.append(f'fo:padding="{padding}cm"')
        if keep:
            props.append('fo:keep-together="always"')
        if bg or border:
            props.append('fo:border-radius="0.12cm"')

        tp = [
            f'fo:font-size="{size}pt"',
            f'fo:color="{color}"',
        ]
        if bold:
            tp.append('fo:font-weight="bold"')
        if mono:
            tp.append('style:font-name="DejaVu Sans Mono"')
        else:
            tp.append('style:font-name="Lato"')
        self._auto.append(
            f'<style:style style:name="{sid}" style:family="paragraph">'
            f'<style:paragraph-properties {" ".join(props)}/>'
            f'<style:text-properties {" ".join(tp)}/>'
            f"</style:style>"
        )
        self._para_styles[name] = sid
        return sid

    def ts(self, name: str, bold: bool = False, color: str = "", mono: bool = False,
           size: float = 0.0, bg: str = "") -> str:
        if name in self._text_styles:
            return self._text_styles[name]
        props = []
        if bold:
            props.append('fo:font-weight="bold"')
        if color:
            props.append(f'fo:color="{color}"')
        if mono:
            props.append('style:font-name="DejaVu Sans Mono"')
        if size:
            props.append(f'fo:font-size="{size}pt"')
        if bg:
            props.append(f'fo:background-color="{bg}"')
        self._auto.append(
            f'<style:style style:name="{name}" style:family="text">'
            f'<style:text-properties {" ".join(props)}/></style:style>'
        )
        self._text_styles[name] = name
        return name

    def cs(self, name: str, bg: str = "#FFFFFF", border: str = "#DDE3EC",
           padding: float = 0.18, valign: str = "top", width: str = "") -> str:
        if name in self._cell_styles:
            return self._cell_styles[name]
        props = [f'fo:background-color="{bg}"', f'fo:padding="{padding}cm"',
                 f'fo:border="0.5pt solid {border}"', f'style:vertical-align="{valign}"']
        if width:
            props.append(f'style:column-width="{width}"')
        self._auto.append(
            f'<style:style style:name="{name}" style:family="table-cell">'
            f'<style:table-cell-properties {" ".join(props)}/></style:style>'
        )
        self._cell_styles[name] = name
        return name

    def table_style(self, name: str, width: str = "17.4cm") -> str:
        if name in self._table_styles:
            return self._table_styles[name]
        self._auto.append(
            f'<style:style style:name="{name}" style:family="table">'
            f'<style:table-properties style:width="{width}" table:align="left" '
            f'fo:margin-bottom="0.15cm"/></style:style>'
        )
        self._table_styles[name] = name
        return name

    def col_style(self, width: str) -> str:
        key = f"Col{width.replace('.', '_').replace('cm', '')}"
        if key in self._table_styles:
            return self._table_styles[key]
        self._auto.append(
            f'<style:style style:name="{key}" style:family="table-column">'
            f'<style:table-column-properties style:column-width="{width}"/></style:style>'
        )
        self._table_styles[key] = key
        return key

    def frame_style(self, width: str, height: str) -> str:
        key = f"Fr{width.replace('.', '_')}_{height.replace('.', '_')}"
        if key in self._frame_styles:
            return self._frame_styles[key]
        safe = key.replace(".", "d")
        self._auto.append(
            f'<style:style style:name="{safe}" style:family="graphic">'
            f'<style:graphic-properties style:vertical-pos="top" style:vertical-rel="paragraph" '
            f'style:horizontal-pos="left" style:horizontal-rel="paragraph" '
            f'fo:padding="0cm" fo:border="none"/></style:style>'
        )
        self._frame_styles[key] = safe
        return safe

    # ------------------------------------------------------------------- body
    def raw(self, xml_fragment: str) -> None:
        self._body.append(xml_fragment)

    def _rich(self, text: str) -> str:
        """Convert a tiny markup subset (**bold**, `code`, ==accent==) to spans."""
        text = str(text or "")
        parts: List[str] = []
        pattern = re.compile(r"(\*\*.+?\*\*|`.+?`|==.+?==)")
        pos = 0
        for m in pattern.finditer(text):
            if m.start() > pos:
                parts.append(x(text[pos:m.start()]))
            tok = m.group(0)
            if tok.startswith("**"):
                parts.append(f'<text:span text:style-name="Bold">{x(tok[2:-2])}</text:span>')
            elif tok.startswith("`"):
                parts.append(f'<text:span text:style-name="Mono">{x(tok[1:-1])}</text:span>')
            else:
                parts.append(f'<text:span text:style-name="Accent">{x(tok[2:-2])}</text:span>')
            pos = m.end()
        if pos < len(text):
            parts.append(x(text[pos:]))
        return "".join(parts)

    def _lines(self, text: str) -> str:
        return "<text:line-break/>".join(x(line) for line in str(text).split("\n"))

    def p(self, text: str = "", style: str = "BodyText") -> None:
        self._body.append(f'<text:p text:style-name="{style}">{self._rich(text)}</text:p>')

    def eyebrow(self, text: str) -> None:
        self.p(text.upper(), "Eyebrow")

    def h1(self, text: str, style: str = "H2Section") -> None:
        self._body.append(
            f'<text:h text:style-name="{style}" text:outline-level="1">{self._rich(text)}</text:h>'
        )

    def h2(self, text: str, style: str = "H3Sub") -> None:
        self._body.append(
            f'<text:h text:style-name="{style}" text:outline-level="2">{self._rich(text)}</text:h>'
        )

    def spacer(self, cm: float = 0.3) -> None:
        sid = self.ps(f"Spacer{cm}", size=2, space_after=cm, line=100)
        self._body.append(f'<text:p text:style-name="{sid}"/>')

    def page_break(self) -> None:
        sid = self.ps("Break", size=2, break_before=True, space_after=0, line=100)
        self._body.append(f'<text:p text:style-name="{sid}"/>')

    def divider(self) -> None:
        sid = self.ps(
            "Divider",
            size=2,
            border=f"0.6pt solid {self.line}",
            space_before=0.18,
            space_after=0.2,
            line=100,
        )
        self._body.append(f'<text:p text:style-name="{sid}"/>')

    def badge_line(self, status: str, label: str = "") -> None:
        color = {"pass": self.good, "warn": self.warn, "fail": self.bad}.get(status, self.muted)
        bg = {"pass": "#EAF7F1", "warn": "#FDF6E8", "fail": "#FCEDEE"}.get(status, "#F2F5FA")
        txt = label or {"pass": "PASS", "warn": "WARNING", "fail": "FIX", "info": "INFO"}.get(status, status.upper())
        sid = self.ts(f"Badge{status}", color=color, bold=True, size=7.5, bg=bg)
        self._body.append(
            f'<text:p text:style-name="TinyText"><text:span text:style-name="{sid}"> {x(txt)} </text:span></text:p>'
        )

    def bullets(self, items: Sequence[str], style: str = "BodyText") -> None:
        out = ['<text:list text:style-name="L1">']
        for it in items:
            out.append(f'<text:list-item><text:p text:style-name="{style}">{self._rich(it)}</text:p></text:list-item>')
        out.append("</text:list>")
        self._body.append("".join(out))

    def table(
        self,
        rows: List[List[str]],
        widths: Sequence[str],
        header: bool = True,
        first_col_bold: bool = False,
        cell_style: str = "CellBody",
        alt: bool = True,
        style_prefix: str = "Tbl",
    ) -> None:
        n = len(widths)
        tstyle = self.table_style(f"{style_prefix}Style", width="".join(widths))
        cols = "".join(
            f'<table:table-column table:style-name="{self.col_style(w)}"/>' for w in widths
        )
        body = []
        for ri, row in enumerate(rows):
            is_head = header and ri == 0
            cells = []
            for ci in range(n):
                val = row[ci] if ci < len(row) else ""
                if is_head:
                    cs = self.cs("CellHead")
                    ps = "CellHeadP"
                    content = f'<text:p text:style-name="{ps}">{self._rich(val)}</text:p>'
                else:
                    cs = self.cs(cell_style if not alt or ri % 2 == 1 else "CellAlt")
                    if first_col_bold and ci == 0:
                        ps = "CellBoldP"
                    else:
                        ps = "CellBodyP"
                    content = self._cell_paragraphs(val, ps)
                cells.append(
                    f'<table:table-cell table:style-name="{cs}" office:value-type="string">{content}</table:table-cell>'
                )
            body.append(f"<table:table-row>{''.join(cells)}</table:table-row>")
        self._body.append(
            f'<table:table table:name="{style_prefix}" table:style-name="{tstyle}">'
            f"{cols}{''.join(body)}</table:table>"
        )

    def _cell_paragraphs(self, value: str, style: str) -> str:
        if "\n" in str(value):
            return "".join(
                f'<text:p text:style-name="{style}">{self._rich(line)}</text:p>'
                for line in str(value).split("\n")
            )
        return f'<text:p text:style-name="{style}">{self._rich(value)}</text:p>'

    def code(self, text: str, width: str = "17.4cm") -> None:
        sid = "CodeP"
        lines = self._lines(text.strip("\n"))
        self._body.append(f'<text:p text:style-name="{sid}">{lines}</text:p>')

    def image(self, path: str, width: str = "16cm", height: Optional[str] = None) -> None:
        if not path or not os.path.exists(path):
            return
        with open(path, "rb") as fh:
            data = fh.read()
        b64 = base64.b64encode(data).decode()
        key = f"img{len(self._imgs)+1}"
        self._imgs.append((key, b64))
        # keep aspect ratio
        w_cm = float(width.replace("cm", ""))
        if height is None:
            try:
                from PIL import Image as PILImage

                with PILImage.open(path) as im:
                    ratio = im.height / max(1, im.width)
                h_cm = max(1.0, w_cm * ratio)
            except Exception:
                h_cm = w_cm * 0.55
        else:
            h_cm = float(height.replace("cm", ""))
        fstyle = self.frame_style(width, f"{h_cm:.2f}cm")
        self._body.append(
            f'<text:p text:style-name="BodyText"><draw:frame draw:style-name="{fstyle}" '
            f'draw:name="{key}" text:anchor-type="as-char" svg:width="{width}" svg:height="{h_cm:.2f}cm">'
            f'<draw:image><office:binary-data>{b64}</office:binary-data></draw:image></draw:frame></text:p>'
        )

    def cover_band(self, lines: Sequence[Tuple[str, str]], gauge_path: Optional[str] = None) -> None:
        """Dark full-width band with title text and optional gauge image."""
        gauge = ""
        if gauge_path and os.path.exists(gauge_path):
            with open(gauge_path, "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode()
            fstyle = self.frame_style("6.2cm", "3.6cm")
            gauge = (
                f'<text:p text:style-name="WhiteP"><draw:frame draw:style-name="{fstyle}" '
                f'draw:name="covergauge" text:anchor-type="as-char" svg:width="6.2cm" svg:height="3.6cm">'
                f'<draw:image><office:binary-data>{b64}</office:binary-data></draw:image></draw:frame></text:p>'
            )
        inner = "".join(
            f'<text:p text:style-name="{sid}">{self._rich(txt)}</text:p>' for txt, sid in lines
        )
        cells = (
            f'<table:table-cell table:style-name="CellDark" office:value-type="string">{inner}</table:table-cell>'
        )
        if gauge:
            cells += (
                f'<table:table-cell table:style-name="CellDark" office:value-type="string">{gauge}</table:table-cell>'
            )
        tstyle = self.table_style("CoverTbl", width="17.4cm")
        self._body.append(
            f'<table:table table:name="Cover" table:style-name="{tstyle}">'
            f'<table:table-column table:style-name="{self.col_style("11.2cm" if gauge else "17.4cm")}"/>'
            + (f'<table:table-column table:style-name="{self.col_style("6.2cm")}"/>' if gauge else "")
            + f'<table:table-row>{cells}</table:table-row></table:table>'
        )
        accent_style = self.cs("CellAccentBar", bg=self.accent, border=self.accent, padding=0.0)
        bar_style = self.table_style("CoverBar", width="17.4cm")
        self._body.append(
            f'<table:table table:name="CoverBar" table:style-name="{bar_style}">'
            f'<table:table-column table:style-name="{self.col_style("17.4cm")}"/>'
            f'<table:table-row table:style-name="RowBar">'
            f'<table:table-cell table:style-name="{accent_style}" office:value-type="string">'
            f'<text:p text:style-name="TinyText"> </text:p></table:table-cell>'
            f"</table:table-row></table:table>"
        )
        if "RowBar" not in self._table_styles:
            self._auto.append(
                '<style:style style:name="RowBar" style:family="table-row">'
                '<style:table-row-properties style:row-height="0.16cm" fo:keep-together="always"/>'
                "</style:style>"
            )
            self._table_styles["RowBar"] = "RowBar"

    def kpi_row(self, items: Sequence[Tuple[str, str, str]]) -> None:
        """items: (value, label, tone) where tone in good/warn/bad/ink."""
        cells = []
        for value, label, tone in items:
            color = {"good": self.good, "warn": self.warn, "bad": self.bad}.get(tone, self.ink)
            sid = self.ts(f"Kpi{color}", color=color, bold=True, size=19)
            content = (
                f'<text:p text:style-name="CellBodyP"><text:span text:style-name="{sid}">{x(value)}</text:span></text:p>'
                f'<text:p text:style-name="TinyText">{x(label)}</text:p>'
            )
            cells.append(
                f'<table:table-cell table:style-name="CellSoft" office:value-type="string">{content}</table:table-cell>'
            )
        tstyle = self.table_style("KpiTbl", width="17.4cm")
        cols = "".join(f'<table:table-column table:style-name="{self.col_style("4.35cm")}"/>' for _ in items)
        self._body.append(
            f'<table:table table:name="Kpi" table:style-name="{tstyle}">{cols}'
            f'<table:table-row>{"".join(cells)}</table:table-row></table:table>'
        )

    # ----------------------------------------------------------------- render
    def render(self) -> str:
        page_layout = f"""
<style:page-layout style:name="pm1">
 <style:page-layout-properties fo:page-width="21cm" fo:page-height="29.7cm"
   fo:margin-top="1.7cm" fo:margin-bottom="1.6cm" fo:margin-left="1.8cm" fo:margin-right="1.8cm"
   style:print-orientation="portrait"/>
 <style:header-style><style:header-footer-properties fo:min-height="0.7cm" fo:margin-bottom="0.35cm"
   fo:border-bottom="0.5pt solid {self.line}"/></style:header-style>
 <style:footer-style><style:header-footer-properties fo:min-height="0.6cm" fo:margin-top="0.35cm"/></style:footer-style>
</style:page-layout>
<style:page-layout style:name="pm2">
 <style:page-layout-properties fo:page-width="21cm" fo:page-height="29.7cm"
   fo:margin-top="1.4cm" fo:margin-bottom="1.4cm" fo:margin-left="1.8cm" fo:margin-right="1.8cm"
   style:print-orientation="portrait"/>
</style:page-layout>
"""
        header = (
            f'<text:p text:style-name="TinyText">{x(self.brand.name)} · {x(self.title)} — Confidential</text:p>'
        )
        footer = (
            f'<text:p text:style-name="TinyText">{x(self.brand.website)} · Page '
            f'<text:page-number text:select-page="current">1</text:page-number>'
            f" of <text:page-count>1</text:page-count></text:p>"
        )
        list_style = """
<text:list-style style:name="L1">
 <text:list-level-style-bullet text:level="1" text:bullet-char="•">
  <style:list-level-properties text:space-before="0.45cm" text:min-label-width="0.35cm"/>
  <style:text-properties fo:color="#1F5EFF"/>
 </text:list-level-style-bullet>
</text:list-style>
"""
        first = "" if self._first_page_used else ""
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document {NS} office:version="1.3" office:mimetype="application/vnd.oasis.opendocument.text">
<office:meta>
 <dc:title>{x(self.title)}</dc:title>
 <dc:subject>{x(self.subtitle or self.title)}</dc:subject>
 <dc:creator>{x(self.brand.name)}</dc:creator>
 <dc:description>Website health and AI-readiness audit prepared by {x(self.brand.name)}.</dc:description>
 <meta:generator>AuditLift 1.0</meta:generator>
 <meta:initial-creator>{x(self.brand.name)}</meta:initial-creator>
 <dc:language>en</dc:language>
</office:meta>
<office:font-face-decls>
 <style:font-face style:name="Lato" svg:font-family="Lato" style:font-family-generic="swiss"/>
 <style:font-face style:name="DejaVu Sans Mono" svg:font-family="'DejaVu Sans Mono'" style:font-family-generic="modern" style:font-pitch="fixed"/>
</office:font-face-decls>
<office:styles>
 <style:default-style style:family="paragraph">
  <style:paragraph-properties fo:margin-top="0cm" fo:margin-bottom="0.16cm" fo:line-height="125%"/>
  <style:text-properties style:font-name="Lato" fo:font-size="10pt" fo:color="{self.ink}" fo:language="en" fo:country="US"/>
 </style:default-style>
 <style:default-style style:family="table-cell">
  <style:table-cell-properties fo:padding="0.15cm" fo:border="none"/>
 </style:default-style>
 <style:style style:name="Standard" style:family="paragraph" style:class="text"/>
 <style:style style:name="Footer" style:family="paragraph"/>
 {list_style}
</office:styles>
<office:automatic-styles>
 {page_layout}
 {''.join(self._auto)}
</office:automatic-styles>
<office:master-styles>
 <style:master-page style:name="Standard" style:page-layout-name="pm1">
  {('<style:header>' + header + '</style:header><style:footer>' + footer + '</style:footer>') if self.header_footer else ''}
 </style:master-page>
</office:master-styles>
<office:body><office:text>
{''.join(self._body)}
</office:text></office:body>
</office:document>
"""


def write_fodt(doc: Doc, path: str) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc.render())
    return path
