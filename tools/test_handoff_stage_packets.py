"""Verify the eight chat deliveries preserve frozen treatments and real relays."""
import hashlib
import json
from pathlib import Path
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'studies/portable-handoff-01'
TARGET=ROOT/'deliveries/portable-handoff-eight'


class HandoffStagePacketsTests(unittest.TestCase):
    def test_eight_packets_keep_original_task_evidence_and_treatments(self):
        rows=json.loads((TARGET/'EIGHT_PACKETS.json').read_text())
        self.assertEqual([r['packet'] for r in rows],list(range(1,9)))
        self.assertEqual([r['packet'] for r in rows if r['final_condition_submission']],[1,4,7,8])
        self.assertEqual(len({r['return_zip'] for r in rows}),8)
        for row in rows:
            with self.subTest(packet=row['packet']):
                packet=TARGET/row['input_zip']
                self.assertEqual(hashlib.sha256(packet.read_bytes()).hexdigest(),row['sha256'])
                with zipfile.ZipFile(packet) as z,zipfile.ZipFile(BASE/row['original_arm_packet']) as original:
                    self.assertIsNone(z.testzip())
                    protected=set(original.namelist())-{'00_START_HERE.md','MEMBER-SHA256.json'}
                    for name in protected:
                        self.assertEqual(z.read(name),original.read(name))
                    self.assertEqual(set(z.namelist())-protected,{'00_START_HERE.md','PACKET.json','MEMBER-SHA256.json'})
                    hashes=json.loads(z.read('MEMBER-SHA256.json'))
                    self.assertEqual(set(hashes),set(z.namelist())-{'MEMBER-SHA256.json'})
                    for name,digest in hashes.items():
                        self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),digest)
                    self.assertTrue(z.read('00_START_HERE.md').decode().startswith(row['activation']))
                    self.assertFalse(any('AGENTS' in n or 'score.py' in n or 'PROTOCOL' in n for n in z.namelist()))

    def test_only_actual_prior_cast_responses_can_fill_the_relay(self):
        rows=json.loads((TARGET/'EIGHT_PACKETS.json').read_text());indexed={r['packet']:r for r in rows}
        expected={1:[],2:[],3:[2],4:[2,3],5:[],6:[5],7:[5,6],8:[]}
        for number,prior in expected.items():
            row=indexed[number]
            self.assertEqual(row['required_predecessor_responses'],[indexed[p]['return_zip'] for p in prior])
            self.assertTrue(all(p<number and indexed[p]['arm']==row['arm'] for p in prior))
            with zipfile.ZipFile(TARGET/row['input_zip']) as z:
                text=z.read('00_START_HERE.md').decode()
                for name in row['required_predecessor_responses']:self.assertIn(name,text)
                if prior:self.assertIn('Do not invent the earlier response',text)
                self.assertEqual(json.loads(z.read('PACKET.json'))['new_ai_execution_status'],'NOT_RUN')

if __name__=='__main__':unittest.main()
