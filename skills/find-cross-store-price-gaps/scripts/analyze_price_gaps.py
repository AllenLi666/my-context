"""Read source Excel and emit per-source-row maximum cross-store price gaps."""
import argparse
import json
from collections import defaultdict, Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from openpyxl import load_workbook

ALIASES = {'store': ['机构名称','门店名称','门店'], 'item': ['品项名称','商品名称'],
           'price': ['成本单价'], 'unit': ['单位'], 'spec': ['规格']}

def text(value):
    return '' if value is None else str(value).strip()

def headers(sheet):
    for index, row in enumerate(sheet.iter_rows(max_row=30, values_only=True), 1):
        names = {text(value): col for col, value in enumerate(row)}
        cols = {field: next((names[a] for a in aliases if a in names), None)
                for field, aliases in ALIASES.items()}
        if all(cols[f] is not None for f in ('store','item','price')):
            return index, cols
    return None

def analyze(path, sheet_name=None, threshold='0.05'):
    threshold = Decimal(str(threshold))
    if not threshold.is_finite() or threshold < 0:
        raise ValueError('阈值须为非负有限小数')
    wb = load_workbook(path, data_only=True, read_only=True)
    try:
        candidates = []
        for sheet in wb:
            if sheet_name and sheet.title != sheet_name:
                continue
            header = headers(sheet)
            if header:
                candidates.append((sheet.max_row or 0, sheet, header))
        if not candidates:
            raise ValueError('没有含机构名称、品项名称、成本单价表头的数据源')
        _, sheet, (header_row, cols) = max(candidates, key=lambda x:x[0])
        groups, excluded = defaultdict(list), Counter()
        for index, row in enumerate(sheet.iter_rows(min_row=header_row+1,values_only=True),header_row+1):
            if all(v is None for v in row):
                continue
            rec = {field: text(row[col]) if col is not None else '' for field,col in cols.items()}
            if not rec['item'] or not rec['store']:
                excluded['missing_name_or_store'] += 1
                continue
            try:
                price = Decimal(rec['price'].replace(',', ''))
                if not price.is_finite():
                    raise InvalidOperation
            except InvalidOperation:
                excluded['invalid_price'] += 1
                continue
            if price <= 0:
                excluded['zero_price' if price == 0 else 'negative_price'] += 1
                continue
            rec.update(price=price, source_row=index)
            groups[rec['item']].append(rec)
        output, group_max = [], {}
        for item, records in groups.items():
            for rec in records:
                peers = [p for p in records if p['store'] != rec['store']]
                if not peers:
                    continue
                def rate(peer):
                    return abs(rec['price']-peer['price']) / min(rec['price'],peer['price'])
                peer = max(peers, key=lambda p:(rate(p), -p['source_row']))
                gap = rate(peer)
                if gap < threshold:
                    continue
                notes=[]
                if (rec['unit'],rec['spec']) != (peer['unit'],peer['spec']):
                    notes.append('单位/规格不同，需换算')
                if not rec['spec'] or not peer['spec']:
                    notes.append('规格缺失')
                output.append([item,rec['store'],float(rec['price']),rec['unit'],rec['spec'] or '（空白）',
                    peer['store'],float(peer['price']),peer['unit'],peer['spec'] or '（空白）',
                    float(abs(rec['price']-peer['price'])),float(gap),'；'.join(notes),rec['source_row'],peer['source_row']])
                group_max[item] = max(group_max.get(item, 0), float(gap))
        output.sort(key=lambda r:(-group_max[r[0]],r[0],-r[10],r[12]))
        return {'source_file':str(Path(path).resolve()), 'source_sheet':sheet.title, 'threshold':float(threshold),
                'items':len(group_max), 'records':len(output), 'excluded':dict(excluded), 'rows':output}
    finally:
        wb.close()

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('input'); parser.add_argument('--output',required=True)
    parser.add_argument('--sheet'); parser.add_argument('--threshold',default='0.05')
    args=parser.parse_args()
    result=analyze(args.input,args.sheet,args.threshold)
    Path(args.output).parent.mkdir(parents=True,exist_ok=True)
    Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=False))
