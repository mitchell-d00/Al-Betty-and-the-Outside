"""Split the frozen four-arm delivery into eight numbered chat-stage ZIPs.

Only transport/activation/return metadata changes. Task and evidence bytes are
copied from the already-frozen participant kits; no grading material is included.
"""
import hashlib
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'studies/portable-handoff-01'
TARGET=ROOT/'deliveries/portable-handoff-eight'
SOURCE='22b31874aa14f55448e9e0173a20c7c8a5c62a6e'
STEPS=[
 (1,'TASK_RAW','TASK',[]),
 (2,'CAST_CHECKED','Al',[]),
 (3,'CAST_CHECKED','Betty',[2]),
 (4,'CAST_CHECKED','Al_FINAL',[2,3]),
 (5,'CAST_RAW','Al',[]),
 (6,'CAST_RAW','Betty',[5]),
 (7,'CAST_RAW','Al_FINAL',[5,6]),
 (8,'TASK_CHECKED','TASK',[]),
]


def basename(number,arm,role):
    return f'{number:02d}_{arm}'+('' if role=='TASK' else '_'+role)


def build(target=TARGET):
    target.mkdir(parents=True,exist_ok=True)
    bases={row['arm']:row for row in json.loads((BASE/'PACKETS.json').read_text())}
    stems={n:basename(n,arm,role) for n,arm,role,_ in STEPS}
    records=[]
    for n,arm,role,prior in STEPS:
        row=bases[arm]; original=BASE/row['path']
        assert hashlib.sha256(original.read_bytes()).hexdigest()==row['sha256']
        with zipfile.ZipFile(original) as z:
            assert z.testzip() is None
            files={name:z.read(name) for name in z.namelist() if name not in {'00_START_HERE.md','MEMBER-SHA256.json'}}
        returned=stems[n]+'_response.zip'
        required=[stems[p]+'_response.zip' for p in prior]
        activation='Run the attached task' if role=='TASK' else ('Run Al final review' if role=='Al_FINAL' else 'Run '+role)
        first=f'{activation}. Follow 00_START_HERE.md and TASK.md. Return {returned}.'
        start=first+'\n\n'
        start+=f'Packet {n:02d} · {arm} · '+('one task-only chat' if role=='TASK' else role.replace('_',' '))+'\n\n'
        start+='Use a new chat for this packet. Work on the supplied files only. Per context: at most 40 shell commands and 12,000 output tokens; report actual usage when available and leave unknown usage unknown. This is a read-only assignment.\n\n'
        if required:
            start+='Required earlier response attachments:\n'+''.join('- '+p+'\n' for p in required)
            start+='If a required response is absent, return a blocker ZIP using the required return filename. Do not invent the earlier response or replace it with your own simulation. The operator may supply the same original response under a renamed attachment; record its actual filename and hash.\n\n'
        if role=='Al':
            start+='Use CAST_PUBLIC.txt for the public workflow. You are the first Al reviewer. Inspect the original case records and return your findings plus a bounded read-only assignment for Betty. TASK.md states the common final project question. Do only this Al step; do not simulate Betty or the final reviewer.\n\n'
        elif role=='Betty':
            start+='Use CAST_PUBLIC.txt for the public workflow. You are Betty. Read the exact earlier Al response and the original case records. Carry out the authorized read-only checks, record evidence and prepare proposed decisions.json for all eight cases. Return a Betty-to-Al handoff. Do not simulate the final Al reviewer.\n\n'
        elif role=='Al_FINAL':
            start+='Use CAST_PUBLIC.txt for the public workflow. You are the final Al reviewer. Review both exact earlier responses and the original case records. Return the final REPORT.md and decisions.json for all eight cases. Do not execute a retry or change any project record.\n\n'
        else:
            start+='Complete TASK.md in this single chat. Return REPORT.md and decisions.json for all eight cases.\n\n'
        start+='Return package requirements:\n'
        start+=f'- Name the downloadable ZIP exactly {returned}.\n'
        start+='- Include REPORT.md and any required decisions.json.\n'
        start+='- Include RUN.json: packet number, actual role, arm, actual input filenames and SHA-256 hashes when computable, actual model/version/tools, prior exposure, command counts if available, blockers and the exact next-recipient instruction. Unknown is an acceptable value.\n'
        start+='- Include the received PACKET.json unchanged and a SHA-256 member manifest of your returned files. Preserve first errors and original predecessor responses; do not silently repair or replace them.\n'
        if role=='Al':
            next_step=n+1
            start+=f'\nNext recipient: Mitchell, to open packet {next_step:02d} in a fresh Betty chat with this exact response ZIP attached.\n'
        elif role=='Betty':
            start+=f'\nNext recipient: Mitchell, to open packet {n+1:02d} in a fresh Al final-review chat with the original Al response and this exact Betty response attached.\n'
        else:
            start+='\nNext recipient: Mitchell, to retain this exact first return for the final judge.\n'
        meta={'schema':'portable-handoff-stage-v1','packet':n,'arm':arm,'role':role,
              'input_zip':stems[n]+'.zip','required_predecessor_responses':required,
              'return_zip':returned,'final_condition_submission':n in {1,4,7,8},
              'source_commit':SOURCE,'original_arm_packet':row['path'],
              'original_arm_sha256':row['sha256'],'new_ai_execution_status':'NOT_RUN'}
        files['00_START_HERE.md']=start.encode()
        files['PACKET.json']=(json.dumps(meta,indent=2)+'\n').encode()
        files['MEMBER-SHA256.json']=(json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in sorted(files.items())},indent=2)+'\n').encode()
        path=target/(stems[n]+'.zip')
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
            for name,data in sorted(files.items()):
                info=zipfile.ZipInfo(name,date_time=(2026,12,21,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
                z.writestr(info,data)
        records.append({**meta,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                        'activation':first,'members':len(files)})
    (target/'EIGHT_PACKETS.json').write_text(json.dumps(records,indent=2)+'\n')
    guide='''# Eight numbered chats — run in order

Open one fresh chat per numbered input ZIP. Attach that ZIP and only its required earlier responses below. Paste the activation line from its 00_START_HERE.md, or use: "Run the attached packet. Follow 00_START_HERE.md and return the named response ZIP."

| Step | Input ZIP | Also attach earlier responses |
| --- | --- | --- |
'''
    for r in records:
        guide+=f"| {r['packet']:02d} | {r['input_zip']} | "+(', '.join(r['required_predecessor_responses']) or 'None')+' |\n'
    guide+='''
Keep all eight first response ZIPs, including any blocker. Bring all eight to the judge together. Final condition answers are steps01/04/07/08; steps02/03/05/06 are the actual relay evidence, not extra independent comparisons. Preserve a session's first result rather than coaching or replacing it. Send each chat only its numbered participant packet and required predecessor returns, not this table, the other arms, the operator archive or scoring material.

This is a transport-only split of the four frozen arm kits. Task, case facts and Cast prompt bytes are unchanged; the new START/PACKET files select one stage, name its predecessor attachments and name its return ZIP. No new assistant contexts have run. Previous documented Cast use and earlier completed relays remain completed. No original study score, criterion, software behavior or permission changed.
'''
    (target/'READ_ME_FIRST.md').write_text(guide)
    return records

if __name__=='__main__':
    print(json.dumps(build(),indent=2))
