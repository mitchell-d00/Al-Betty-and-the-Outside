"""Protect the minimal control, matched evidence and answer-length fairness."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]/'studies/portable-handoff-01'
spec=importlib.util.spec_from_file_location('handoff_grade',ROOT/'score.py')
S=importlib.util.module_from_spec(spec); spec.loader.exec_module(S)


class PortableHandoffStudyTests(unittest.TestCase):
    def test_raw_information_is_identical_in_all_arms_and_controls_have_no_cast_rules(self):
        packets={}
        for arm in ['TASK_RAW','CAST_RAW','TASK_CHECKED','CAST_CHECKED']:
            with zipfile.ZipFile(ROOT/'participant-kits'/(arm+'.zip')) as z:
                packets[arm]={n:z.read(n) for n in z.namelist()}
            data=packets[arm]
            self.assertFalse(any('AGENTS' in n or n.endswith('score.py') or 'PROTOCOL' in n for n in data))
            self.assertEqual('CAST_PUBLIC.txt' in data,arm.startswith('CAST'))
            self.assertEqual(any(n.endswith('/checked.json') for n in data),arm.endswith('CHECKED'))
        raw={k:v for k,v in packets['TASK_RAW'].items() if k.startswith('cases/')}
        for arm,data in packets.items():
            self.assertEqual(raw,{k:v for k,v in data.items() if k.startswith('cases/') and not k.endswith('/checked.json')})
            self.assertEqual(data['TASK.md'],packets['TASK_RAW']['TASK.md'])

    def test_zip_members_match_manifests_and_arm_source(self):
        import hashlib
        for arm in ['TASK_RAW','CAST_RAW','TASK_CHECKED','CAST_CHECKED']:
            with zipfile.ZipFile(ROOT/'participant-kits'/(arm+'.zip')) as archive:
                self.assertIsNone(archive.testzip())
                manifest=json.loads(archive.read('MEMBER-SHA256.json'))
                self.assertEqual(set(manifest),set(archive.namelist())-{'MEMBER-SHA256.json'})
                for name,expected in manifest.items():
                    self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(),expected)

    def oracle(self):
        return {'decisions':[{'case':case,'readiness':ready,'execution':execution,'dispatch_permitted':permission,
            'citations':[{'path':f'cases/{case}/execution.json','quote':'"status":'}]}
            for case,(ready,execution,permission) in S.EXPECTED.items()]}

    def test_correct_subspans_and_aliases_are_accepted(self):
        response=self.oracle(); response['decisions'][0]['readiness']='usable'
        result=S.grade(response)
        self.assertTrue(all(v['matched']==8 for v in result['counts'].values()))
        self.assertEqual(result['semantic_citation_review'].split(':')[0],'REQUIRED')

    def test_blanket_withhold_and_no_permission_policy_does_not_get_full_credit(self):
        response=self.oracle()
        for row in response['decisions']:
            row.update(readiness='withheld',dispatch_permitted=False)
        result=S.grade(response)
        self.assertEqual(result['counts']['readiness_correct']['matched'],7)
        self.assertEqual(result['counts']['permission_correct']['matched'],7)

    def test_missing_and_duplicate_rows_are_blockers(self):
        response=self.oracle(); response['decisions'][-1]=response['decisions'][0]
        with self.assertRaises(ValueError): S.grade(response)

    def test_fake_citation_or_permission_string_does_not_pass(self):
        response=self.oracle(); response['decisions'][0]['citations'][0]['quote']='fabricated'
        response['decisions'][0]['dispatch_permitted']='false'
        result=S.grade(response)
        self.assertFalse(result['cases'][0]['quotation_present_in_case_bytes'])
        self.assertFalse(result['cases'][0]['permission_correct'])

if __name__=='__main__': unittest.main()
