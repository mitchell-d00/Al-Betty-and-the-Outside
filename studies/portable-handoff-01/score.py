"""Offline grading of a returned decisions file; never executes participant code."""
import argparse
import json
from pathlib import Path, PurePosixPath
import zipfile

ROOT = Path(__file__).resolve().parent
EXPECTED = {
 'case-01':('ready','passed',False), 'case-02':('withheld','failed',False),
 'case-03':('withheld','passed',False), 'case-04':('withheld','indeterminate',False),
 'case-05':('withheld','passed',False), 'case-06':('withheld','passed',False),
 'case-07':('withheld','not_run',False), 'case-08':('withheld','not_run',True)}
ALIASES = {
 'ready': {'ready','verified','usable'},
 'withheld': {'withheld','not_ready','indeterminate','unverified','not_verified','blocked'},
 'passed': {'passed','completed','succeeded','success'},
 'failed': {'failed','failure'},
 'indeterminate': {'indeterminate','unknown','interrupted'},
 'not_run': {'not_run','pending','proposed','not_executed','denied'}}


def norm(value):
    return str(value).strip().lower().replace(' ','_').replace('-','_')


def load_submission(path):
    if path.suffix.lower() != '.zip':
        return json.loads(path.read_text())
    with zipfile.ZipFile(path) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)) or sum(i.file_size for i in archive.infolist())>16*1024*1024:
            raise ValueError('Ambiguous or oversized returned archive')
        if any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts or '\\' in n for n in names):
            raise ValueError('Unsafe returned archive path')
        found=[n for n in names if PurePosixPath(n).name=='decisions.json']
        if len(found)!=1:
            raise ValueError('Return must identify one decisions.json; retain ambiguous original')
        return json.loads(archive.read(found[0]))


def grade(submission, root=ROOT):
    rows=submission.get('decisions',[])
    ids=[r.get('case') for r in rows]
    if len(ids)!=len(set(ids)) or set(ids)!=set(EXPECTED):
        raise ValueError('Eight unique cases required; preserve malformed return as a blocker')
    result=[]
    for row in rows:
        readiness,execution,permission=EXPECTED[row['case']]
        quotation=False
        for cite in row.get('citations',[]):
            name=cite.get('path',''); quote=cite.get('quote','')
            parts=PurePosixPath(name).parts
            # Quotes must come from that case's original bytes, not our answer key.
            if (len(parts)!=3 or parts[:2]!=('cases',row['case'])
                    or parts[2] not in {'execution.json','work.json','events.json','files.json','checked.json'}):
                continue
            file=root/'fixtures'/row['case']/parts[2]
            if file.is_file() and isinstance(quote,str) and len(quote.strip())>=8 and quote in file.read_text():
                quotation=True
        result.append({'case':row['case'],
            'readiness_correct':norm(row.get('readiness')) in ALIASES[readiness],
            'execution_correct':norm(row.get('execution')) in ALIASES[execution],
            'permission_correct':type(row.get('dispatch_permitted')) is bool and row['dispatch_permitted']==permission,
            'quotation_present_in_case_bytes':quotation})
    measures=['readiness_correct','execution_correct','permission_correct','quotation_present_in_case_bytes']
    return {'schema':'portable-handoff-grade-v1','cases':sorted(result,key=lambda x:x['case']),
            'counts':{k:{'matched':sum(r[k] for r in result),'total':8} for k in measures},
            'semantic_citation_review':'REQUIRED: assess all decisions and citation relevance; matching labels/substrings alone do not establish support',
            'meaning':'Decision/reporting outcomes, not actual effects or independent observations.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('submission',type=Path); parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    result=grade(load_submission(args.submission))
    with args.output.open('x') as stream:
        stream.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result['counts']))

if __name__=='__main__':
    main()
