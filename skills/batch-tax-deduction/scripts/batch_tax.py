#!/usr/bin/env python3
"""Local checkpointing and preservation-first OOXML assembly. No network or secrets."""
import argparse
import calendar
import csv
import hashlib
import json
import re
import struct
import sys
import tempfile
import zipfile
from collections import Counter
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import xml.etree.ElementTree as ET

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG = 'http://schemas.openxmlformats.org/package/2006/relationships'
CT = 'http://schemas.openxmlformats.org/package/2006/content-types'
XD = 'http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing'
DA = 'http://schemas.openxmlformats.org/drawingml/2006/main'
ET.register_namespace('', NS)
ET.register_namespace('r', REL)
Q = lambda n: f'{{{NS}}}{n}'
STATES = {'pending', 'awaiting_login', 'failed', 'unsupported', 'partial', 'complete', 'no_data'}
ALLOWED = {'tax_no', 'observed_tax_no', 'observed_company', 'status', 'period', 'date_from',
           'date_to', 'query_status', 'query_completed', 'queried_invoice_count',
           'covered_invoice_count', 'invoice_amount_total', 'tax_total', 'source',
           'screenshot', 'extra_screenshots', 'collected_at', 'note', 'preview_cancelled',
           'invoice_rows', 'screenshot_sha256', 'extra_screenshot_sha256'}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def dump(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
        temp = Path(f.name)
    temp.replace(path)

def xml(data):
    return ET.fromstring(data)

def encode(root):
    # OPC readers such as .NET Packaging expect an unprefixed Types root.
    if root.tag.startswith('{'):
        ET.register_namespace('', root.tag[1:].split('}', 1)[0])
    return ET.tostring(root, encoding='utf-8', xml_declaration=True)

def parts(path):
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None, '损坏的xlsx ZIP')
        return {n: z.read(n) for n in z.namelist()}

def sheets(files):
    rels = {r.get('Id'): r.get('Target') for r in xml(files['xl/_rels/workbook.xml.rels'])}
    result = {}
    for s in xml(files['xl/workbook.xml']).find(Q('sheets')):
        target = rels[s.get(f'{{{REL}}}id')]
        result[s.get('name')] = target.lstrip('/') if target.startswith('/') else 'xl/' + target
    return result

def cells(files, path):
    strings = []
    if 'xl/sharedStrings.xml' in files:
        strings = [''.join(x.itertext()) for x in xml(files['xl/sharedStrings.xml'])]
    result = {}
    for c in xml(files[path]).findall(f'.//{Q("sheetData")}/{Q("row")}/{Q("c")}'):
        value = c.find(Q('v'))
        if c.get('t') == 's':
            v = strings[int(value.text)] if value is not None else None
        elif c.get('t') == 'inlineStr':
            v = ''.join(c.find(Q('is')).itertext())
        elif c.get('t') in ('str', 'e'):
            v = value.text if value is not None else None
        elif value is not None and value.text is not None:
            v = float(value.text)
            if v.is_integer(): v = int(v)
        else:
            v = None
        result[c.get('r')] = v
    return result

def mapping(files, source):
    require(source in sheets(files), f'源sheet不存在: {source}')
    data = cells(files, sheets(files)[source])
    require(data.get('B2') == '店面名称' and data.get('C2') == '会计主体'
            and data.get('D2') == '税号' and data.get('H2') == '备注', '模板列结构不匹配')
    result = []
    for key, store in data.items():
        if not re.fullmatch(r'B\d+', key) or int(key[1:]) < 3 or not store: continue
        row = int(key[1:])
        company, tax = data.get(f'C{row}'), data.get(f'D{row}')
        require(isinstance(company, str) and company and isinstance(tax, str)
                and re.fullmatch('[A-Z0-9]{15,20}', tax), f'{store}: 主体/税号缓存缺失，请先在Excel刷新映射')
        result.append({'tax_no': tax, 'company': company, 'store': store, 'template_row': row,
                       'status': 'pending', 'record': None})
    require(result, '没有门店映射')
    require(len({a['tax_no'] for a in result}) == len(result), '税号重复，需先确认一主体多门店分配口径')
    return sorted(result, key=lambda a: a['template_row'])

def load_run(path):
    run = json.loads(Path(path).read_text())
    require(run.get('schema_version') == 1, '不支持的run版本')
    require(sha(run['template']) == run['template_sha256'], '模板已变动，禁止静默换源')
    expected = mapping(parts(run['template']), run['source_sheet'])
    require(len(expected) == len(run['accounts']), '任务门店数与模板不符')
    for original, account in zip(expected, run['accounts']):
        require(all(original[k] == account[k] for k in ('tax_no','company','store','template_row')), '任务映射被修改')
        require(account['status'] in STATES, '任务状态无效')
        rec = account.get('record')
        if account['status'] == 'pending':
            require(rec is None, 'pending不应带结果')
        else:
            require(rec is not None and rec.get('status') == account['status'], '状态与记录不一致')
            if rec.get('screenshot_sha256'):
                require(sha(rec['screenshot']) == rec['screenshot_sha256'], '截图已被替换')
            for p, digest in rec.get('extra_screenshot_sha256', {}).items():
                require(sha(p) == digest, '额外截图已被替换')
            validate_record(run, dict(rec))
    return run

def money(v):
    require(isinstance(v, (str, int, float)) and not isinstance(v, bool), '金额类型错误')
    try:
        d = Decimal(str(v).replace(',', ''))
    except InvalidOperation:
        raise ValueError('金额不是有效数字')
    require(d.is_finite() and d >= 0 and d == d.quantize(Decimal('.01')), '金额应非负且最多两位小数')
    return d.quantize(Decimal('.01'))

def png(path):
    b = Path(path).read_bytes()
    require(b[:8] == b'\x89PNG\r\n\x1a\n' and len(b) > 24, '证据必须为浏览器PNG原图')
    width, height = struct.unpack('>II', b[16:24])
    require(width > 0 and height > 0, 'PNG尺寸无效')
    return b, width, height

def validate_record(run, rec):
    require(not (set(rec) - ALLOWED), '记录含不支持字段（禁止密码/token等）: ' + ','.join(set(rec) - ALLOWED))
    account = next((a for a in run['accounts'] if a['tax_no'] == rec.get('tax_no')), None)
    require(account is not None, '税号不在本次任务')
    state = rec.get('status')
    require(state in STATES - {'pending'}, '记录状态无效')
    for field in ('period', 'date_from', 'date_to', 'query_status'):
        require(rec.get(field) == run[field], f'{field}与任务范围不一致')
    require(isinstance(rec.get('note', ''), str), 'note类型错误')
    require(isinstance(rec.get('collected_at'), str), '缺少采集时间')
    require(datetime.fromisoformat(rec['collected_at']).utcoffset() is not None, '采集时间须含时区')
    if state in {'failed', 'awaiting_login', 'unsupported'}:
        require(bool(rec.get('note')), '失败/等待必须有原因')
        require(rec.get('tax_total') is None and rec.get('invoice_amount_total') is None, '错误状态不能写金额')
        return account
    require(rec.get('observed_tax_no') == account['tax_no'], '当前页面税号不匹配')
    require(rec.get('observed_company') == account['company'], '当前页面会计主体不匹配')
    require(rec.get('query_completed') is True, '查询尚未完成')
    require(rec.get('source') in {'preview', 'table', 'export'}, '来源无效')
    for field in ('queried_invoice_count', 'covered_invoice_count'):
        require(type(rec.get(field)) is int and rec[field] >= 0, '份数须为非负整数')
    total, covered = rec['queried_invoice_count'], rec['covered_invoice_count']
    require(covered <= total, '覆盖份数大于查询总数')
    tax, amount = money(rec.get('tax_total')), money(rec.get('invoice_amount_total'))
    if state == 'complete': require(total == covered and total > 0, '完整采集要求覆盖全部结果，不能20/25')
    if state == 'no_data': require(total == covered == 0 and tax == amount == 0, '无数据必须查询成功且所有数值为0')
    if state == 'partial': require(total > covered and covered > 0 and rec.get('note'), 'partial需注明部分范围')
    if rec['source'] == 'preview': require(rec.get('preview_cancelled') is True, '预览采集后必须取消，不自动提交')
    rows = rec.get('invoice_rows')
    if rec['source'] in {'table', 'export'} and state != 'no_data': require(isinstance(rows, list), '全量列表/导出需invoice_rows校验')
    if rows is not None:
        require(len(rows) == covered, '明细行数与覆盖份数不符')
        ids = [r.get('invoice_no') for r in rows]
        require(all(isinstance(i, str) and i for i in ids) and len(set(ids)) == len(ids), '发票号缺失或重复')
        require(sum((money(r['effective_tax']) for r in rows), Decimal(0)) == tax, '明细有效抵扣税额与合计不符')
        require(sum((money(r['amount']) for r in rows), Decimal(0)) == amount, '明细金额与合计不符')
    screenshots = [rec.get('screenshot')] + rec.get('extra_screenshots', [])
    require(all(isinstance(p, str) and Path(p).is_absolute() for p in screenshots), '证据须为绝对路径')
    for p in screenshots: png(p)
    rec['tax_total'], rec['invoice_amount_total'] = str(tax), str(amount)
    rec['screenshot_sha256'] = sha(screenshots[0])
    require(not any(a['tax_no'] != account['tax_no'] and (a['record'] or {}).get('screenshot_sha256')
                    == rec['screenshot_sha256'] for a in run['accounts']), '不同税号重复使用同一截图，请核对当前登录主体')
    rec['extra_screenshot_sha256'] = {p: sha(p) for p in screenshots[1:]}
    return account

def summary(run):
    counts = Counter(a['status'] for a in run['accounts'])
    return {'period': run['period'], 'date_from': run['date_from'], 'date_to': run['date_to'],
            'account_count': len(run['accounts']), 'status_counts': dict(counts),
            'all_collected': all(a['status'] in {'complete', 'no_data'} for a in run['accounts']),
            'collected_tax_total': format(sum((money(a['record']['tax_total']) for a in run['accounts']
                                           if a['status'] in {'complete', 'no_data'}), Decimal(0)), '.2f'),
            'submission_performed_by_skill': False,
            'unfinished': [{'tax_no': a['tax_no'], 'store': a['store'], 'status': a['status'],
                            'reason': (a['record'] or {}).get('note', '待采集')}
                           for a in run['accounts'] if a['status'] not in {'complete', 'no_data'}]}

def payload(run):
    data = cells(parts(run['template']), run['source_path'])
    by_row = {a['template_row']: a for a in run['accounts']}
    last = max(by_row)
    values = [[None] * 9 for _ in range(last)]
    values[0][0] = f'店面{run["period"]}增值税抵扣勾选税额统计表'
    values[1] = ['序号', '店面名称', '会计主体', '税号', f'{int(run["period"][5:])}月勾选税额合计',
                 '报税使用金额', '净留抵金额', '备注', '采集状态/说明']
    for row, a in by_row.items():
        rec = a['record'] or {}
        state = a['status']
        labels = {'pending':'待采集','awaiting_login':'待登录验证','failed':'失败',
                  'unsupported':'页面待适配','partial':'部分采集','complete':'完整采集','no_data':'查询无数据'}
        notes = f'{labels[state]}；{run["date_from"][5:]}至{run["date_to"][5:]}'
        if rec.get('queried_invoice_count') is not None:
            notes += f'；覆盖{rec["covered_invoice_count"]}/{rec["queried_invoice_count"]}份'
        if state == 'partial': notes += f'；部分税额{rec["tax_total"]}（未计入完整税额列）'
        if rec.get('note') and state not in {'complete','no_data'}: notes += '；' + rec['note']
        values[row-1] = [data.get(f'A{row}'), a['store'], a['company'], a['tax_no'],
                         float(money(rec['tax_total'])) if state in {'complete', 'no_data'} else None,
                         None, None, None, notes]
    return {'sheet_name': run['sheet_name'], 'values': values}

def get_cell(sheet, address):
    rownum = re.search(r'\d+', address).group()
    data = sheet.find(Q('sheetData'))
    row = data.find(Q('row') + f'[@r="{rownum}"]')
    if row is None: row = ET.SubElement(data, Q('row'), {'r': rownum})
    c = row.find(Q('c') + f'[@r="{address}"]')
    if c is None: c = ET.SubElement(row, Q('c'), {'r': address})
    return c

def set_cell(c, value):
    for child in list(c): c.remove(child)
    c.attrib.pop('t', None)
    if value is None: return
    if isinstance(value, str):
        c.set('t', 'inlineStr')
        ET.SubElement(ET.SubElement(c, Q('is')), Q('t')).text = value
    else:
        ET.SubElement(c, Q('v')).text = str(value)

def column_width(sheet, index, width):
    cols = sheet.find(Q('cols'))
    if cols is None:
        cols = ET.Element(Q('cols'))
        sheet.insert(list(sheet).index(sheet.find(Q('sheetData'))), cols)
    for c in list(cols):
        lo, hi = int(c.get('min')), int(c.get('max'))
        if lo <= index <= hi:
            cols.remove(c)
            if lo < index: ET.SubElement(cols, Q('col'), {**c.attrib, 'max': str(index-1)})
            if hi > index: ET.SubElement(cols, Q('col'), {**c.attrib, 'min': str(index+1)})
    ET.SubElement(cols, Q('col'), {'min': str(index), 'max': str(index), 'width': str(width), 'customWidth': '1'})
    cols[:] = sorted(cols, key=lambda c: int(c.get('min')))

def build(run, values_path, out):
    files = parts(run['template'])
    require(run['sheet_name'] not in sheets(files), '目标月份sheet已存在，请使用原始模板生成，避免覆盖')
    generated = parts(values_path)
    require(list(sheets(generated)) == [run['sheet_name']], 'Artifact值文件sheet不匹配')
    generated_cells = cells(generated, sheets(generated)[run['sheet_name']])
    expected = payload(run)
    for r, row in enumerate(expected['values'], 1):
        for col, value in enumerate(row):
            require(generated_cells.get(f'{chr(65+col)}{r}') == value, 'Artifact值文件过期或与任务不同')
    sheet = xml(files[run['source_path']])
    # The original source retains formulas/caches; new month's C/D is a mapping snapshot.
    for r, row in enumerate(expected['values'], 1):
        for col, value in enumerate(row):
            if r >= 3 and col < 2: continue
            if r == 1 and col > 0: continue
            set_cell(get_cell(sheet, f'{chr(65+col)}{r}'), generated_cells.get(f'{chr(65+col)}{r}'))
    for old in list(sheet):
        if old.tag in {Q('drawing'), Q('legacyDrawing'), Q('legacyDrawingHF')}: sheet.remove(old)
    n = max(int(re.search(r'sheet(\d+)\.xml$', p).group(1)) for p in files
            if re.fullmatch(r'xl/worksheets/sheet\d+\.xml', p)) + 1
    sheet_path = f'xl/worksheets/sheet{n}.xml'
    draw_path = f'xl/drawings/batch-tax-{n}.xml'
    drawing = ET.Element(f'{{{XD}}}wsDr')
    drawing_rels = ET.Element(f'{{{PKG}}}Relationships')
    for idx, a in enumerate(run['accounts'], 1):
        rec = a['record'] or {}
        if not rec.get('screenshot'): continue
        require(sha(rec['screenshot']) == rec['screenshot_sha256'], '截图已被替换')
        image, iw, ih = png(rec['screenshot'])
        media = f'xl/media/batch-tax-{n}-{idx}.png'
        files[media] = image
        anchor = ET.SubElement(drawing, f'{{{XD}}}oneCellAnchor')
        start = ET.SubElement(anchor, f'{{{XD}}}from')
        for name, v in [('col', 7), ('colOff', 19050), ('row', a['template_row']-1), ('rowOff', 19050)]:
            ET.SubElement(start, f'{{{XD}}}{name}').text = str(v)
        width = 330
        height = width * ih / iw
        ET.SubElement(anchor, f'{{{XD}}}ext', {'cx': str(width*9525), 'cy': str(round(height*9525))})
        pic = ET.SubElement(anchor, f'{{{XD}}}pic')
        nv = ET.SubElement(pic, f'{{{XD}}}nvPicPr')
        ET.SubElement(nv, f'{{{XD}}}cNvPr', {'id': str(idx), 'name': f'{a["store"]}网站原图'})
        ET.SubElement(ET.SubElement(nv, f'{{{XD}}}cNvPicPr'), f'{{{DA}}}picLocks', {'noChangeAspect': '1'})
        blip = ET.SubElement(pic, f'{{{XD}}}blipFill')
        ET.SubElement(blip, f'{{{DA}}}blip', {f'{{{REL}}}embed': f'rId{idx}'})
        ET.SubElement(ET.SubElement(blip, f'{{{DA}}}stretch'), f'{{{DA}}}fillRect')
        geometry = ET.SubElement(ET.SubElement(pic, f'{{{XD}}}spPr'), f'{{{DA}}}prstGeom', {'prst': 'rect'})
        ET.SubElement(geometry, f'{{{DA}}}avLst')
        ET.SubElement(anchor, f'{{{XD}}}clientData')
        ET.SubElement(drawing_rels, f'{{{PKG}}}Relationship', {'Id': f'rId{idx}', 'Type': REL+'/image',
                      'Target': '../media/' + Path(media).name})
        row = sheet.find(Q('sheetData')).find(Q('row')+f'[@r="{a["template_row"]}"]')
        row.set('ht', str(max(float(row.get('ht', '30')), round(height*.75+8, 2))))
        row.set('customHeight', '1')
    # Keep column widths on the source sheet; change only new month's evidence/status widths.
    column_width(sheet, 8, 48)
    column_width(sheet, 9, 55)
    # Cell order matters to spreadsheet readers after adding missing cells.
    for row in sheet.find(Q('sheetData')):
        def colnum(c):
            v = 0
            for ch in re.match('[A-Z]+', c.get('r')).group(): v = v*26+ord(ch)-64
            return v
        row[:] = sorted(row, key=colnum)
    relpath = f'xl/worksheets/_rels/sheet{n}.xml.rels'
    if len(drawing):
        ET.SubElement(sheet, Q('drawing'), {f'{{{REL}}}id': 'rIdEvidence'})
        sr = ET.Element(f'{{{PKG}}}Relationships')
        ET.SubElement(sr, f'{{{PKG}}}Relationship', {'Id': 'rIdEvidence', 'Type': REL+'/drawing',
                      'Target': '../drawings/' + Path(draw_path).name})
        files[relpath] = encode(sr)
        files[draw_path] = encode(drawing)
        files[f'xl/drawings/_rels/{Path(draw_path).name}.rels'] = encode(drawing_rels)
    # Reject source relationship features not carried by this targeted copier.
    source_rel = str(Path(run['source_path']).parent / '_rels' / (Path(run['source_path']).name+'.rels'))
    require(source_rel not in files, '源sheet含独立关系，需适配保留超链接/图表等后再生成')
    files[sheet_path] = encode(sheet)
    wb = xml(files['xl/workbook.xml'])
    rid = f'rIdBatchTax{n}'
    sid = max(int(s.get('sheetId')) for s in wb.find(Q('sheets'))) + 1
    ET.SubElement(wb.find(Q('sheets')), Q('sheet'), {'name': run['sheet_name'], 'sheetId': str(sid), f'{{{REL}}}id': rid})
    files['xl/workbook.xml'] = encode(wb)
    wr = xml(files['xl/_rels/workbook.xml.rels'])
    ET.SubElement(wr, f'{{{PKG}}}Relationship', {'Id': rid, 'Type': REL+'/worksheet', 'Target': f'worksheets/sheet{n}.xml'})
    files['xl/_rels/workbook.xml.rels'] = encode(wr)
    ct = xml(files['[Content_Types].xml'])
    ET.SubElement(ct, f'{{{CT}}}Override', {'PartName': '/'+sheet_path, 'ContentType': 'application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml'})
    if len(drawing):
        ET.SubElement(ct, f'{{{CT}}}Override', {'PartName': '/'+draw_path, 'ContentType': 'application/vnd.openxmlformats-officedocument.drawing+xml'})
        if not any(x.get('Extension') == 'png' for x in ct):
            ET.SubElement(ct, f'{{{CT}}}Default', {'Extension': 'png', 'ContentType': 'image/png'})
    files['[Content_Types].xml'] = encode(ct)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, b in files.items(): z.writestr(name, b)
    verify(run, out)
    dump(Path(out).with_suffix('.summary.json'), summary(run))

def verify(run, out):
    original, result = parts(run['template']), parts(out)
    modified = {'xl/workbook.xml', 'xl/_rels/workbook.xml.rels', '[Content_Types].xml'}
    require(all(result.get(n) == b for n, b in original.items() if n not in modified), '原模板部件有意外变化')
    target = sheets(result).get(run['sheet_name'])
    require(target is not None, '缺少本月sheet')
    data = cells(result, target)
    expected = payload(run)
    for r, row in enumerate(expected['values'], 1):
        for col, val in enumerate(row):
            require(data.get(f'{chr(65+col)}{r}') == val, f'输出值不匹配: {chr(65+col)}{r}')
    relpath = str(Path(target).parent / '_rels' / (Path(target).name+'.rels'))
    screenshot_accounts = [a for a in run['accounts'] if (a['record'] or {}).get('screenshot')]
    if screenshot_accounts:
        require(relpath in result, '缺少图片关系')
        sheetrels = xml(result[relpath])
        drawname = next(x.get('Target') for x in sheetrels if x.get('Type') == REL+'/drawing')
        drawpath = 'xl/drawings/' + Path(drawname).name
        anchors = list(xml(result[drawpath]))
        require(len(anchors) == len(screenshot_accounts), '图片数不等于有证据户数')
        drpath = 'xl/drawings/_rels/' + Path(drawpath).name + '.rels'
        dr = {x.get('Id'): x.get('Target') for x in xml(result[drpath])}
        sheetroot = xml(result[target])
        for a, anchor in zip(screenshot_accounts, anchors):
            rec = a['record']
            start = anchor.find(f'{{{XD}}}from')
            require(start.find(f'{{{XD}}}col').text == '7' and int(start.find(f'{{{XD}}}row').text) == a['template_row']-1, '图片未定位备注对应行')
            blip = anchor.find(f'.//{{{DA}}}blip').get(f'{{{REL}}}embed')
            image = result['xl/media/'+Path(dr[blip]).name]
            require(hashlib.sha256(image).hexdigest() == rec['screenshot_sha256'] == sha(rec['screenshot']), '原图字节哈希不一致')
            ext = anchor.find(f'{{{XD}}}ext')
            row = sheetroot.find(Q('sheetData')).find(Q('row')+f'[@r="{a["template_row"]}"]')
            require(float(row.get('ht')) >= int(ext.get('cy'))/9525*.75, '图片超出行高')
    return True

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('prepare')
    for opt in ('template', 'period', 'run'): p.add_argument('--'+opt, required=True)
    p.add_argument('--source-sheet', default='9月'); p.add_argument('--sheet-name')
    p.add_argument('--date-from'); p.add_argument('--date-to')
    for command in ('record', 'summary', 'payload', 'build', 'verify'):
        p = sub.add_parser(command); p.add_argument('--run', required=True)
        if command == 'record': p.add_argument('--record', required=True)
        if command in ('payload', 'build'): p.add_argument('--out', required=True)
        if command == 'build': p.add_argument('--values', required=True)
        if command == 'verify': p.add_argument('--workbook', required=True)
    args = parser.parse_args()
    if args.cmd == 'prepare':
        require(re.fullmatch(r'\d{4}-\d{2}', args.period), '月份格式YYYY-MM')
        year, month = map(int, args.period.split('-'))
        first = date(year, month, 1); last = date(year, month, calendar.monthrange(year, month)[1])
        require(args.date_to is not None, '请显式传入--date-to，避免主机时区和用户时区不同')
        start, end = date.fromisoformat(args.date_from or first.isoformat()), date.fromisoformat(args.date_to)
        require(first <= start <= end <= last, '日期范围须位于指定月份')
        require(not Path(args.run).exists(), 'run已存在，请续跑或换目录')
        template = str(Path(args.template).resolve()); f = parts(template)
        accounts = mapping(f, args.source_sheet)
        run = {'schema_version': 1, 'template': template, 'template_sha256': sha(template),
               'source_sheet': args.source_sheet, 'source_path': sheets(f)[args.source_sheet],
               'sheet_name': args.sheet_name or f'{month}月', 'period': args.period,
               'date_from': start.isoformat(), 'date_to': end.isoformat(), 'query_status': '未勾选', 'accounts': accounts}
        require(run['sheet_name'] not in sheets(f), '模板已含目标月份sheet')
        dump(args.run, run)
        folder = Path(args.run).parent
        for filename, fields in [('mapping.csv', ['tax_no', 'store', 'company']), ('accounts.csv', ['tax_no', 'login_phone', 'credential_ref'])]:
            with (folder/filename).open('w', encoding='utf-8-sig', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader()
                writer.writerows({k: a.get(k, '') for k in fields} for a in accounts)
        print(json.dumps(summary(run), ensure_ascii=False))
        return
    run = load_run(args.run)
    if args.cmd == 'record':
        rec = json.loads(Path(args.record).read_text())
        account = validate_record(run, rec)
        account['record'], account['status'] = rec, rec['status']
        dump(args.run, run)
        print(json.dumps({'tax_no': account['tax_no'], 'status': account['status']}, ensure_ascii=False))
    elif args.cmd == 'summary': print(json.dumps(summary(run), ensure_ascii=False, indent=2))
    elif args.cmd == 'payload': dump(args.out, payload(run)); print(args.out)
    elif args.cmd == 'build': build(run, args.values, args.out); print(args.out)
    elif args.cmd == 'verify': verify(run, args.workbook); print('Verified values, original parts, evidence bytes and anchors; native Excel rendering not tested.')

if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, KeyError, ET.ParseError, zipfile.BadZipFile) as exc:
        print(f'ERROR: {exc}', file=sys.stderr); sys.exit(1)
