"""Offline behavior tests. No logins, tax submissions or genuine collected results."""
import base64
from copy import deepcopy
from datetime import datetime
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

spec=importlib.util.spec_from_file_location('batch_tax',Path(__file__).with_name('batch_tax.py'))
bt=importlib.util.module_from_spec(spec);spec.loader.exec_module(bt)

def image(path,index):
    def chunk(tag,data): return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    # Distinct synthetic PNGs; never presented as tax website evidence.
    width,height=600,300
    rows=b''.join(b'\x00'+bytes([index%256,90,160])*width for _ in range(height))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,2,0,0,0))
                     +chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))

def record(run,account,folder,index=0):
    shot=folder/f'{index}.png'; image(shot,index)
    return dict(tax_no=account['tax_no'],observed_tax_no=account['tax_no'],observed_company=account['company'],
        period=run['period'],date_from=run['date_from'],date_to=run['date_to'],query_status=run['query_status'],
        status='complete',query_completed=True,queried_invoice_count=25,covered_invoice_count=25,
        invoice_amount_total='100.00',tax_total='6.00',source='preview',preview_cancelled=True,
        screenshot=str(shot.resolve()),collected_at='2026-10-27T18:00:00+08:00',note='OFFLINE SYNTHETIC TEST')

class Behavior(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.folder=Path(self.temp.name)
        self.template=Path(__file__).parent.parent/'assets/税额合计模板.xlsx'
        files=bt.parts(self.template)
        self.run=dict(schema_version=1,template=str(self.template.resolve()),template_sha256=bt.sha(self.template),
                      source_sheet='9月',source_path=bt.sheets(files)['9月'],sheet_name='10月',period='2026-10',
                      date_from='2026-10-01',date_to='2026-10-27',query_status='未勾选',accounts=bt.mapping(files,'9月'))
        self.a=self.run['accounts'][0]
    def tearDown(self): self.temp.cleanup()
    def test_mapping(self):
        self.assertEqual(len(self.run['accounts']),25)
        self.assertEqual(next(a for a in self.run['accounts'] if a['tax_no']=='<税号已脱敏>')['store'],'大树（西安中大店）')
    def test_20_of_25_is_not_complete(self):
        r=record(self.run,self.a,self.folder);r['covered_invoice_count']=20
        with self.assertRaisesRegex(ValueError,'20/25'):bt.validate_record(self.run,r)
        r['status']='partial';bt.validate_record(self.run,r)
        self.a.update(status='partial',record=r)
        row=bt.payload(self.run)['values'][self.a['template_row']-1]
        self.assertIsNone(row[4]);self.assertIn('20/25',row[8]);self.assertIn('6.00',row[8])
    def test_wrong_account_and_scope(self):
        for field,value in [('observed_tax_no','WRONG'),('observed_company','WRONG'),('period','2026-09'),('date_to','2026-10-26')]:
            r=record(self.run,self.a,self.folder);r[field]=value
            with self.assertRaises(ValueError):bt.validate_record(self.run,r)
    def test_no_data_is_not_failure(self):
        r=record(self.run,self.a,self.folder);r.update(status='no_data',queried_invoice_count=0,covered_invoice_count=0,tax_total='0',invoice_amount_total='0')
        bt.validate_record(self.run,r);r['query_completed']=False
        with self.assertRaises(ValueError):bt.validate_record(self.run,r)
    def test_decimal_duplicates_and_sum(self):
        r=record(self.run,self.a,self.folder);r.update(source='export',queried_invoice_count=2,covered_invoice_count=2,
            invoice_amount_total='0.30',tax_total='0.03',invoice_rows=[dict(invoice_no='a',amount='0.10',effective_tax='0.01'),dict(invoice_no='b',amount='0.20',effective_tax='0.02')])
        bt.validate_record(self.run,r)
        r['invoice_rows'][1]['invoice_no']='a'
        with self.assertRaisesRegex(ValueError,'重复'):bt.validate_record(self.run,r)
    def test_no_secret_fields_and_no_commit(self):
        r=record(self.run,self.a,self.folder);r['password']='DO-NOT-STORE'
        with self.assertRaisesRegex(ValueError,'不支持字段'):bt.validate_record(self.run,r)
        r=record(self.run,self.a,self.folder);r['preview_cancelled']=False
        with self.assertRaisesRegex(ValueError,'必须取消'):bt.validate_record(self.run,r)
    def test_mixed_25_fixture(self):
        for i,a in enumerate(self.run['accounts']):
            r=record(self.run,a,self.folder,i)
            if i==22:r.update(status='no_data',queried_invoice_count=0,covered_invoice_count=0,tax_total='0',invoice_amount_total='0')
            if i==23:r.update(status='partial',covered_invoice_count=20)
            if i==24:r.update(status='failed',note='OFFLINE simulated login failure');r.pop('tax_total');r.pop('invoice_amount_total');r.pop('screenshot')
            bt.validate_record(self.run,r);a.update(status=r['status'],record=r)
        info=bt.summary(self.run)
        self.assertEqual(info['status_counts'],{'complete':22,'no_data':1,'partial':1,'failed':1})
        self.assertEqual(info['collected_tax_total'],'132.00');self.assertFalse(info['all_collected'])
        data=bt.payload(self.run);self.assertEqual(len(data['values']),27)
    def test_evidence_reuse_and_template_change(self):
        r=record(self.run,self.a,self.folder);bt.validate_record(self.run,r);self.a.update(status='complete',record=r)
        other=self.run['accounts'][1];r2=record(self.run,other,self.folder,1);r2['screenshot']=r['screenshot']
        with self.assertRaisesRegex(ValueError,'重复使用'):bt.validate_record(self.run,r2)
        path=self.folder/'run.json';bt.dump(path,self.run)
        modified=deepcopy(self.run);modified['template_sha256']='wrong';bt.dump(path,modified)
        with self.assertRaisesRegex(ValueError,'变动'):bt.load_run(path)

if __name__=='__main__':unittest.main()
