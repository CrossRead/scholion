"""Write the gene review grid as a local, macro-free Excel workbook."""
from __future__ import annotations

from io import BytesIO
from math import ceil
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

from .gene_review_table import grid
from .i18n import t

XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
XML_NAMESPACE_MAIN = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
XML_NAMESPACE_OFFICE = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
XML_NAMESPACE_PACKAGE = 'http://schemas.openxmlformats.org/package/2006'
WIDTHS = (23, 12, 24, 25, 15, 27, 28, 66, 42, 25, 53, 40, 49)


def _row(index: int, values: list[str], style: int) -> str:
    height = 28 if style == 1 else min(150, max(30, 15 * max(
        sum(max(1, ceil(len(line) / max(1, width - 3))) for line in value.split('\n'))
        for value, width in zip(values, WIDTHS))))
    cells = ''.join(
        f'<c r="{chr(65 + col)}{index}" s="{style}" t="inlineStr">'
        f'<is><t xml:space="preserve">{escape(value)}</t></is></c>'
        for col, value in enumerate(values))
    return f'<row r="{index}" ht="{height}" customHeight="1">{cells}</row>'


def workbook(result: dict) -> bytes:
    table = grid(result)
    headers, values = table['headers'], table['rows']
    selection = escape(table['selection'])
    body = (f'<row r="1" ht="36" customHeight="1"><c r="A1" s="3"'
            f' t="inlineStr"><is><t>{selection}</t></is></c></row>')
    body += _row(2, headers, 1) + ''.join(
        _row(i, row, 2 + (i - 1) % 2) for i, row in enumerate(values, 3))
    bottom = len(values) + 2
    last = chr(64 + len(headers))
    note = escape(table['notice'])
    if table['unknown']:
        note += ' ' + escape(t('gene_review.unknown') + ' ' + ', '.join(table['unknown']))
    body += (f'<row r="{bottom + 2}" ht="36" customHeight="1"><c r="A{bottom + 2}"'
             f' s="2" t="inlineStr"><is><t>{note}</t></is></c></row>')
    cols = ''.join(f'<col min="{i}" max="{i}" width="{width}" customWidth="1"/>'
                   for i, width in enumerate(WIDTHS, 1))
    content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.'
    parts = {
        '[Content_Types].xml': f'<Types xmlns="{XML_NAMESPACE_PACKAGE}/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        f'<Override PartName="/xl/workbook.xml" ContentType="{content_type}sheet.main+xml"/>'
        f'<Override PartName="/xl/worksheets/sheet1.xml" ContentType="{content_type}worksheet+xml"/>'
        f'<Override PartName="/xl/styles.xml" ContentType="{content_type}styles+xml"/></Types>',
        '_rels/.rels': f'<Relationships xmlns="{XML_NAMESPACE_PACKAGE}/relationships">'
        f'<Relationship Id="rId1" Type="{XML_NAMESPACE_OFFICE}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        'xl/workbook.xml': f'<workbook xmlns="{XML_NAMESPACE_MAIN}" xmlns:r="{XML_NAMESPACE_OFFICE}"><sheets>'
        f'<sheet name="{t("gene_review.sheet")}" sheetId="1" r:id="rId1"/></sheets></workbook>',
        'xl/_rels/workbook.xml.rels': f'<Relationships xmlns="{XML_NAMESPACE_PACKAGE}/relationships">'
        f'<Relationship Id="rId1" Type="{XML_NAMESPACE_OFFICE}/worksheet" Target="worksheets/sheet1.xml"/>'
        f'<Relationship Id="rId2" Type="{XML_NAMESPACE_OFFICE}/styles" Target="styles.xml"/></Relationships>',
        'xl/styles.xml': f'<styleSheet xmlns="{XML_NAMESPACE_MAIN}">'
        '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Calibri"/></font></fonts>'
        '<fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF145A59"/><bgColor indexed="64"/></patternFill></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FFEEF5F4"/><bgColor indexed="64"/></patternFill></fill></fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="4"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        + ''.join(f'<xf numFmtId="0" fontId="{font}" fillId="{fill}" borderId="0" xfId="0"'
                  ' applyAlignment="1" applyFill="1" applyFont="1">'
                  '<alignment vertical="top" wrapText="1"/></xf>' for font, fill in ((1, 2), (0, 0), (0, 3)))
        + '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>',
        'xl/worksheets/sheet1.xml': f'<worksheet xmlns="{XML_NAMESPACE_MAIN}"><sheetViews><sheetView workbookViewId="0">'
        '<pane xSplit="2" ySplit="2" topLeftCell="C3" activePane="bottomRight" state="frozen"/></sheetView></sheetViews>'
        f'<cols>{cols}</cols><sheetData>{body}</sheetData><autoFilter ref="A2:{last}{bottom}"/>'
        f'<mergeCells count="2"><mergeCell ref="A1:G1"/>'
        f'<mergeCell ref="A{bottom + 2}:{last}{bottom + 2}"/></mergeCells></worksheet>',
    }
    output = BytesIO()
    with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
        for name, xml in parts.items():
            archive.writestr(name, XML + xml)
    return output.getvalue()
