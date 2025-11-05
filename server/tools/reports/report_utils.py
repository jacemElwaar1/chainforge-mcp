import os
from datetime import datetime, timezone
from numbers import Real
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

REPORT_DIR = os.path.join(os.path.dirname(__file__), "../../reports")
os.makedirs(REPORT_DIR, exist_ok=True)

def generate_pdf_report(title: str, data: dict):
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"{title.replace(' ', '_').lower()}_{timestamp}.pdf"
    path = os.path.join(REPORT_DIR, filename)

    c = canvas.Canvas(path, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, 800, title)
    c.setFont("Helvetica", 11)
    y = 770
    for key, value in data.items():
        c.drawString(100, y, f"{key}: {value}")
        y -= 20
    c.save()
    return path

def generate_excel_report(title: str, records: list[dict]):
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"{title.replace(' ', '_').lower()}_{timestamp}.xlsx"
    path = os.path.join(REPORT_DIR, filename)
    df = pd.DataFrame(records)

    try:
        df.to_excel(path, index=False)
        return path
    except ImportError as exc:
        # pandas raises ImportError when the optional engine (openpyxl/xlsxwriter) is missing.
        if "openpyxl" not in str(exc).lower():
            raise

    columns = list(df.columns) if not df.empty else _collect_columns(records)
    rows = df.to_dict(orient="records") if not df.empty else records
    _write_simple_xlsx(path, columns, rows)
    return path


def _collect_columns(records: list[dict]) -> list[str]:
    columns: list[str] = []
    for record in records:
        for key in record:
            if key not in columns:
                columns.append(key)
    return columns


def _write_simple_xlsx(path: str, columns: list[str], rows: list[dict]) -> None:
    sheet_xml = _build_sheet_xml(columns, rows)
    with ZipFile(path, "w", ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _CONTENT_TYPES)
        zf.writestr("_rels/.rels", _ROOT_RELS)
        zf.writestr("xl/workbook.xml", _WORKBOOK)
        zf.writestr("xl/_rels/workbook.xml.rels", _WORKBOOK_RELS)
        zf.writestr("xl/styles.xml", _STYLES)
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)


def _build_sheet_xml(columns: list[str], rows: list[dict]) -> str:
    row_idx = 1
    row_parts: list[str] = []
    if columns:
        row_parts.append(_build_row(row_idx, columns, header=True))
        row_idx += 1
    for record in rows:
        values = [record.get(col, "") for col in columns] if columns else list(record.values())
        row_parts.append(_build_row(row_idx, values, header=False))
        row_idx += 1

    sheet_data = "".join(row_parts)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<worksheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\">"
        f"<sheetData>{sheet_data}</sheetData>"
        "</worksheet>"
    )


def _build_row(row_idx: int, values: list, header: bool) -> str:
    cells = [
        _build_cell(col_idx, row_idx, value, header=header)
        for col_idx, value in enumerate(values, start=1)
    ]
    return f'<row r="{row_idx}">{"".join(cells)}</row>'


def _build_cell(col_idx: int, row_idx: int, value, header: bool) -> str:
    cell_ref = f"{_column_letter(col_idx)}{row_idx}"
    if header or isinstance(value, str):
        text = escape("" if value is None else str(value))
        return f'<c r="{cell_ref}" t="inlineStr"><is><t>{text}</t></is></c>'

    if isinstance(value, bool):
        return f'<c r="{cell_ref}" t="inlineStr"><is><t>{"TRUE" if value else "FALSE"}</t></is></c>'

    if isinstance(value, Real) and not isinstance(value, bool):
        return f'<c r="{cell_ref}"><v>{value}</v></c>'

    text = escape("" if value is None else str(value))
    return f'<c r="{cell_ref}" t="inlineStr"><is><t>{text}</t></is></c>'


def _column_letter(idx: int) -> str:
    result = ""
    while idx:
        idx, remainder = divmod(idx - 1, 26)
        result = chr(65 + remainder) + result
    return result


_CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/xl/workbook.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
    '<Override PartName="/xl/worksheets/sheet1.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
    '<Override PartName="/xl/styles.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
    "</Types>"
)

_ROOT_RELS = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="xl/workbook.xml"/>'
    "</Relationships>"
)

_WORKBOOK = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
    '<sheets>'
    '<sheet name="Report" sheetId="1" r:id="rId1"/>'
    "</sheets>"
    "</workbook>"
)

_WORKBOOK_RELS = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
    'Target="worksheets/sheet1.xml"/>'
    '<Relationship Id="rId2" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
    'Target="styles.xml"/>'
    "</Relationships>"
)

_STYLES = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
    '<fills count="1"><fill><patternFill patternType="none"/></fill></fills>'
    '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
    '<cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>'
    '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
    "</styleSheet>"
)
