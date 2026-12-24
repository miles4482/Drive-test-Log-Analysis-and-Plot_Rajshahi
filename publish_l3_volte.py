#!/usr/bin/env python3
"""Publish Rajshahi Drive-Test Report v1.02.

Starts from the workbook that already has Call Drop_Fail RCA and grafts two sheets:

- ``L3 parameter report`` — Robi vs GP L3 parameter comparison (Comparison + summary)
- ``Volte Call Analysis`` — VoLTE CST segments, timings, and call list
"""
from __future__ import annotations

import json
import re
import shutil
import zipfile
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

REPORT_VERSION = "1.02"
SCOPE_JSON = Path("output/l3_scope.json")
SRC = Path("output/Rajshahi_DriveTest_Report.xlsx")
DEST = Path(f"output/Rajshahi_DriveTest_Report_v{REPORT_VERSION}.xlsx")
LATEST = Path("output/Rajshahi_DriveTest_Report.xlsx")
L3_SRC = Path("output/L3_REPORT_FOR_RAJSHAHI.xlsx")
TMP_SHEETS = Path("output/_l3_volte_sheets.xlsx")

SHEET_L3 = "L3 parameter report"
SHEET_VOLTE = "Volte Call Analysis"

SHEET_META = [
    {
        "name": SHEET_L3,
        "sheet_id": "17",
        "rid": "rId19",
        "part": "xl/worksheets/sheet17.xml",
    },
    {
        "name": SHEET_VOLTE,
        "sheet_id": "18",
        "rid": "rId20",
        "part": "xl/worksheets/sheet18.xml",
    },
]

NAVY = "1B4F72"
WHITE = "FFFFFF"
LIGHT = "F4F6F7"
CARD = "EAF2F8"
RED = "C0392B"
GREEN = "196F3D"
THIN = Border(
    left=Side(style="thin", color="D5D8DC"),
    right=Side(style="thin", color="D5D8DC"),
    top=Side(style="thin", color="D5D8DC"),
    bottom=Side(style="thin", color="D5D8DC"),
)


def _fill(color: str) -> PatternFill:
    return PatternFill("solid", fgColor=color)


def _font(size=11, bold=False, color=NAVY) -> Font:
    return Font(name="Calibri", size=size, bold=bold, color=color)


def _write(ws, r, c, value, size=11, bold=False, color=NAVY, fill=None, align="left"):
    cell = ws.cell(r, c, value)
    cell.font = _font(size, bold, color)
    cell.alignment = Alignment(horizontal=align, vertical="center", wrap_text=True)
    cell.border = THIN
    if fill:
        cell.fill = _fill(fill)
    return cell


def _copy_table(ws_out, start_row: int, src_ws, *, title: str | None = None) -> int:
    row = start_row
    last_col = max(int(src_ws.max_column or 1), 1)
    if title:
        ws_out.merge_cells(start_row=row, start_column=1, end_row=row, end_column=last_col)
        _write(ws_out, row, 1, title, size=12, bold=True, color=WHITE, fill=NAVY)
        for c in range(1, last_col + 1):
            ws_out.cell(row, c).fill = _fill(NAVY)
            ws_out.cell(row, c).font = _font(12, True, WHITE)
        ws_out.row_dimensions[row].height = 24
        row += 1

    status_idx = None
    for r_idx, src_row in enumerate(src_ws.iter_rows(values_only=True), start=1):
        is_hdr = r_idx == 1
        if is_hdr:
            for i, val in enumerate(src_row):
                if str(val or "").strip().lower() == "status":
                    status_idx = i
                    break
        for c_idx, val in enumerate(src_row, start=1):
            text = "" if val is None else str(val)
            if is_hdr:
                _write(
                    ws_out, row, c_idx, text, size=10, bold=True, color=WHITE, fill=NAVY, align="center"
                )
            else:
                fill = LIGHT if (r_idx % 2 == 0) else CARD
                status = ""
                if status_idx is not None and len(src_row) > status_idx and src_row[status_idx] is not None:
                    status = str(src_row[status_idx])
                color = NAVY
                if status == "Different":
                    color = RED
                elif "only" in status.lower():
                    color = GREEN
                _write(ws_out, row, c_idx, text, size=9, color=color, fill=fill)
        longest = max((len(str(v)) for v in src_row if v is not None), default=20)
        lines = max(1, max((str(v).count("\n") + 1 for v in src_row if v is not None), default=1))
        ws_out.row_dimensions[row].height = min(120, max(18, lines * 14, (1 + longest // 60) * 12))
        row += 1
    return row + 1


def build_l3_volte_workbook() -> Path:
    wb = Workbook()

    ws = wb.active
    ws.title = SHEET_L3
    ws.sheet_view.showGridLines = False
    widths = [22, 36, 28, 42, 46, 42, 46, 16, 14, 14, 55]
    for col, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col)].width = width

    last_col = 11
    _write(
        ws,
        1,
        1,
        "L3 parameter report — Rajshahi  ·  Robi vs Grameenphone",
        size=14,
        bold=True,
        color=WHITE,
        fill=NAVY,
    )
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
    for c in range(1, last_col + 1):
        ws.cell(1, c).fill = _fill(NAVY)
        ws.cell(1, c).font = _font(14, True, WHITE)
    ws.row_dimensions[1].height = 28

    scope = {}
    if SCOPE_JSON.exists():
        scope = json.loads(SCOPE_JSON.read_text(encoding="utf-8"))
    n_params = scope.get("n_params", "—")
    n_diff = scope.get("n_diff", "—")
    robi_n = scope.get("robi_messages", "—")
    gp_n = scope.get("gp_messages", "—")
    bullets = scope.get("bullets") or []
    summary = (
        f"{n_params} parameters were audited. {n_diff} are not the same dominant value.\n"
        f"Source: {scope.get('source', 'Rajshahi Layer 3 messages')}. "
        f"Robi {robi_n} messages, Grameenphone {gp_n} messages.\n"
        + "\n".join(f"• {b}" for b in bullets)
    )
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=last_col)
    _write(ws, 2, 1, summary, size=10, color=WHITE, fill=NAVY)
    for c in range(1, last_col + 1):
        ws.cell(2, c).fill = _fill(NAVY)
    ws.row_dimensions[2].height = 110

    row = 4
    if not L3_SRC.exists():
        _write(ws, row, 1, "Missing output/L3_REPORT_FOR_RAJSHAHI.xlsx", size=12, bold=True, fill=CARD)
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=last_col)
    else:
        src_wb = load_workbook(L3_SRC, data_only=True, read_only=True)
        if "Comparison" in src_wb.sheetnames:
            row = _copy_table(ws, row, src_wb["Comparison"], title="Comparison — every audited parameter")
        src_wb.close()

    ws2 = wb.create_sheet(SHEET_VOLTE)
    ws2.sheet_view.showGridLines = False
    for col, width in enumerate([36, 22, 22, 22, 22, 18, 14, 14, 14, 14, 18], start=1):
        ws2.column_dimensions[get_column_letter(col)].width = width

    _write(
        ws2,
        1,
        1,
        "Volte Call Analysis — Rajshahi",
        size=14,
        bold=True,
        color=WHITE,
        fill=NAVY,
    )
    ws2.merge_cells(start_row=1, start_column=1, end_row=1, end_column=11)
    for c in range(1, 12):
        ws2.cell(1, c).fill = _fill(NAVY)
        ws2.cell(1, c).font = _font(14, True, WHITE)
    ws2.row_dimensions[1].height = 28

    note = (
        "Competitor VoLTE call-flow Layer 3 was not in the Rajshahi upload.\n"
        "Call setup times below come from the Rajshahi Call Setup Time file.\n"
        "Drop/Fail RCA for individual sessions is on sheet Call Drop_Fail RCA."
    )
    ws2.merge_cells(start_row=2, start_column=1, end_row=2, end_column=11)
    _write(ws2, 2, 1, note, size=10, color=WHITE, fill=NAVY)
    for c in range(1, 12):
        ws2.cell(2, c).fill = _fill(NAVY)
    ws2.row_dimensions[2].height = 88

    import publish_cst_analysis as cst

    row = 4
    summary_rows = cst._summary_rows(cst._completed_a(cst._load()))
    headers = ["Operator", "Calls", "VoLTE", "SRVCC", "Median s", "Average s", "5 s or more", "Share", "Longest s"]
    for c, value in enumerate(headers, start=1):
        _write(ws2, row, c, value, size=10, bold=True, color=WHITE, fill=NAVY, align="center")
    row += 1
    for item in summary_rows:
        values = [
            item["operator"], item["n"], item["volte"], item["srvcc"],
            None if item["median"] is None else round(float(item["median"]), 3),
            None if item["mean"] is None else round(float(item["mean"]), 3),
            item["slow"],
            None if item["share"] is None else round(float(item["share"]) * 100, 1),
            None if item["longest"] is None else round(float(item["longest"]), 3),
        ]
        for c, value in enumerate(values, start=1):
            _write(ws2, row, c, value, size=10, fill=LIGHT)
        row += 1

    TMP_SHEETS.parent.mkdir(parents=True, exist_ok=True)
    if TMP_SHEETS.exists():
        TMP_SHEETS.unlink()
    wb.save(TMP_SHEETS)
    return TMP_SHEETS


def _list_style_children(styles: str, tag: str) -> list[str]:
    m = re.search(rf"<{tag}\b[^>]*>(.*?)</{tag}>", styles, re.S)
    if not m:
        return []
    body = m.group(1)
    if tag == "fonts":
        return re.findall(r"<font\b.*?</font>|<font\b[^>]*/>", body, re.S)
    if tag == "fills":
        return re.findall(r"<fill\b.*?</fill>|<fill\b[^>]*/>", body, re.S)
    if tag == "borders":
        return re.findall(r"<border\b.*?</border>|<border\b[^>]*/>", body, re.S)
    if tag == "cellXfs":
        items = []
        i = 0
        while True:
            m = re.search(r"<xf\b", body[i:])
            if not m:
                break
            start = i + m.start()
            # self-closing?
            end_sc = re.match(r"<xf\b[^>]*/>", body[start:])
            if end_sc:
                items.append(body[start : start + end_sc.end()])
                i = start + end_sc.end()
                continue
            end = body.find("</xf>", start)
            if end < 0:
                break
            items.append(body[start : end + len("</xf>")])
            i = end + len("</xf>")
        return items
    return []


def _merge_styles_once(dest_styles: str, temp_styles: str) -> tuple[str, int]:
    dest_fonts = _list_style_children(dest_styles, "fonts")
    dest_fills = _list_style_children(dest_styles, "fills")
    dest_borders = _list_style_children(dest_styles, "borders")
    dest_xfs = _list_style_children(dest_styles, "cellXfs")
    temp_fonts = _list_style_children(temp_styles, "fonts")
    temp_fills = _list_style_children(temp_styles, "fills")
    temp_borders = _list_style_children(temp_styles, "borders")
    temp_xfs = _list_style_children(temp_styles, "cellXfs")
    font_off, fill_off, border_off, xf_off = (
        len(dest_fonts),
        len(dest_fills),
        len(dest_borders),
        len(dest_xfs),
    )

    def remap_xf(xf: str) -> str:
        def sub_id(attr: str, off: int, text: str) -> str:
            return re.sub(
                rf'{attr}="(\d+)"',
                lambda m: f'{attr}="{int(m.group(1)) + off}"',
                text,
                count=1,
            )

        out = sub_id("fontId", font_off, xf)
        out = sub_id("fillId", fill_off, out)
        out = sub_id("borderId", border_off, out)
        # Expand self-closing <xf .../> into a proper open/close pair first
        if re.search(r"<xf\b[^>]*/>\s*$", out.strip()):
            out = re.sub(r"\s*/>\s*$", ">", out.strip(), count=1) + "</xf>"
        if "<alignment " not in out:
            out = out.replace(
                "</xf>",
                '<alignment wrapText="1" horizontal="left" vertical="center"/></xf>',
                1,
            )
            if "applyAlignment=" not in out:
                out = out.replace("<xf ", '<xf applyAlignment="1" ', 1)
        else:
            out = re.sub(r'wrapText="[^"]*"', 'wrapText="1"', out)
            if 'wrapText="' not in out:
                out = out.replace("<alignment ", '<alignment wrapText="1" ', 1)
            if 'vertical="' in out:
                out = re.sub(r'vertical="[^"]*"', 'vertical="center"', out)
            else:
                out = out.replace("<alignment ", '<alignment vertical="center" ', 1)
            if 'horizontal="' in out:
                out = re.sub(r'horizontal="[^"]*"', 'horizontal="left"', out)
            else:
                out = out.replace("<alignment ", '<alignment horizontal="left" ', 1)
        if not out.rstrip().endswith("</xf>"):
            out = out.rstrip() + "</xf>"
        return out

    def replace_section(xml: str, tag: str, items: list[str]) -> str:
        return re.sub(
            rf"<{tag}\b[^>]*>.*?</{tag}>",
            f'<{tag} count="{len(items)}">' + "".join(items) + f"</{tag}>",
            xml,
            count=1,
            flags=re.S,
        )

    merged = dest_styles
    merged = replace_section(merged, "fonts", dest_fonts + temp_fonts)
    merged = replace_section(merged, "fills", dest_fills + temp_fills)
    merged = replace_section(merged, "borders", dest_borders + temp_borders)
    merged = replace_section(merged, "cellXfs", dest_xfs + [remap_xf(xf) for xf in temp_xfs])
    return merged, xf_off


def _shared_strings(parts: dict[str, bytes]) -> list[str]:
    raw = parts.get("xl/sharedStrings.xml")
    if not raw:
        return []
    text = raw.decode("utf-8")
    out = []
    for si in re.finditer(r"<si>(.*?)</si>", text, re.S):
        parts_t = re.findall(r"<t[^>]*>(.*?)</t>", si.group(1), re.S)
        if parts_t:
            out.append(
                "".join(
                    t.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&").replace("&quot;", '"')
                    for t in parts_t
                )
            )
        else:
            out.append("")
    return out


def _inline_shared_strings(sheet_xml: str, strings: list[str]) -> str:
    def repl(m: re.Match) -> str:
        idx = int(m.group(1))
        text = strings[idx] if 0 <= idx < len(strings) else ""
        esc = (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
        open_tag = re.sub(r'\st="s"', "", m.group(0).split(">", 1)[0]) + ">"
        space = ' xml:space="preserve"' if ("\n" in text or text[:1] == " " or text[-1:] == " ") else ""
        return f'{open_tag[:-1]} t="inlineStr"><is><t{space}>{esc}</t></is></c>'

    return re.sub(r'<c\b[^>]*\st="s"[^>]*>\s*<v>(\d+)</v>\s*</c>', repl, sheet_xml)


def _temp_sheet_target(temp_wb: str, temp_rels: str, sheet_name: str) -> str:
    m = re.search(
        rf'name="{re.escape(sheet_name)}"[^>]*r:id="(rId\d+)"|'
        rf'r:id="(rId\d+)"[^>]*name="{re.escape(sheet_name)}"',
        temp_wb,
    )
    if not m:
        raise SystemExit(f"Missing sheet {sheet_name} in temp workbook")
    rid = m.group(1) or m.group(2)
    tm = re.search(rf'Id="{rid}"[^>]*Target="([^"]+)"|Target="([^"]+)"[^>]*Id="{rid}"', temp_rels)
    if not tm:
        raise SystemExit(f"Missing rel for {sheet_name}")
    raw = tm.group(1) or tm.group(2)
    if raw.startswith("/"):
        return raw.lstrip("/")
    if raw.startswith("worksheets/"):
        return "xl/" + raw
    return raw if raw.startswith("xl/") else "xl/" + raw


def graft_data_sheets(dest: Path, sheet_xlsx: Path) -> None:
    with zipfile.ZipFile(dest) as zf:
        names = list(zf.namelist())
        parts = {n: zf.read(n) for n in names}

    with zipfile.ZipFile(sheet_xlsx) as zf:
        sheet_parts = {n: zf.read(n) for n in zf.namelist()}

    temp_wb = sheet_parts["xl/workbook.xml"].decode("utf-8")
    temp_rels = sheet_parts["xl/_rels/workbook.xml.rels"].decode("utf-8")
    strings = _shared_strings(sheet_parts)
    dest_styles = parts["xl/styles.xml"].decode("utf-8")
    temp_styles = sheet_parts["xl/styles.xml"].decode("utf-8")
    merged_styles, xf_off = _merge_styles_once(dest_styles, temp_styles)

    workbook = parts["xl/workbook.xml"].decode("utf-8")
    wrels = parts["xl/_rels/workbook.xml.rels"].decode("utf-8")
    content = parts["[Content_Types].xml"].decode("utf-8")

    for meta in SHEET_META:
        sheet_target = _temp_sheet_target(temp_wb, temp_rels, meta["name"])
        sheet_xml = sheet_parts[sheet_target].decode("utf-8")
        if strings:
            sheet_xml = _inline_shared_strings(sheet_xml, strings)
        # openpyxl may emit empty t="inlineStr" cells without <is> — strip those
        sheet_xml = re.sub(
            r'<c\b([^>]*?)\s*t="inlineStr"([^>]*)>\s*</c>',
            r"<c\1\2/>",
            sheet_xml,
        )
        sheet_xml = re.sub(r'\bs="(\d+)"', lambda mm: f's="{int(mm.group(1)) + xf_off}"', sheet_xml)
        parts[meta["part"]] = sheet_xml.encode("utf-8")

        if f'name="{meta["name"]}"' not in workbook:
            workbook, inserted = re.subn(
                r'<sheet\b[^>]*name="_ChartData"',
                lambda match, meta=meta: (
                    f'<sheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                    f'name="{meta["name"]}" sheetId="{meta["sheet_id"]}" state="visible" '
                    f'r:id="{meta["rid"]}" />'
                    + match.group(0)
                ),
                workbook,
                count=1,
            )
            if inserted != 1:
                raise SystemExit(f"Could not insert {meta['name']} before _ChartData")
        if f'Id="{meta["rid"]}"' not in wrels:
            wrels = wrels.replace(
                "</Relationships>",
                '<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                f'Target="/{meta["part"]}" Id="{meta["rid"]}" /></Relationships>',
                1,
            )
        if f'/{meta["part"]}' not in content:
            content = content.replace(
                "</Types>",
                f'<Override PartName="/{meta["part"]}" '
                'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml" />'
                "</Types>",
                1,
            )
        if meta["part"] not in names:
            names.append(meta["part"])

    parts["xl/styles.xml"] = merged_styles.encode("utf-8")
    parts["xl/workbook.xml"] = workbook.encode("utf-8")
    parts["xl/_rels/workbook.xml.rels"] = wrels.encode("utf-8")
    parts["[Content_Types].xml"] = content.encode("utf-8")

    tmp = dest.with_suffix(".xlsx.tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        written = set()
        for name in names:
            if name in parts:
                zf.writestr(name, parts[name])
                written.add(name)
        for name, data in parts.items():
            if name not in written:
                zf.writestr(name, data)
    tmp.replace(dest)


def publish() -> Path:
    if not SRC.exists():
        raise SystemExit(f"Missing {SRC}")
    print(
        f"Building {SHEET_L3} from {L3_SRC} and {SHEET_VOLTE} "
        "from the Rajshahi call-setup file",
        flush=True,
    )
    sheet_xlsx = build_l3_volte_workbook()
    print(f"Copy {SRC} -> {DEST}", flush=True)
    shutil.copy2(SRC, DEST)
    print("Grafting L3 parameter report + Volte Call Analysis sheets", flush=True)
    graft_data_sheets(DEST, sheet_xlsx)
    shutil.copy2(DEST, LATEST)
    print(f"Wrote {DEST} ({DEST.stat().st_size / 1e6:.1f} MB)", flush=True)
    return DEST


if __name__ == "__main__":
    publish()
