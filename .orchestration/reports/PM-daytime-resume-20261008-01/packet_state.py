"""PM saved source-policy arithmetic and dispatch metadata; no target runtime."""
import hashlib
import json
import os
from pathlib import Path
ROOT=Path('C:/Dev/qa-visual-automation')
DIR=ROOT/'.orchestration/reports/PM-daytime-resume-20261008-01'
RECORD=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def main():
    assert Path.cwd()==ROOT
    old=RECORD.read_bytes();rec=json.loads(old)
    row=rec['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
    assert row['revision']=='management-wrapper-preparation-20261008-01' and row['status']=='IN_PROGRESS'
    assert 'wrapper_packet_source_arrangement' not in row
    snapshot=DIR/'record-before-packet.json';assert not snapshot.exists()
    with snapshot.open('xb') as file:file.write(old);file.flush();os.fsync(file.fileno())
    assert snapshot.read_bytes()==old
    path='.orchestration/reports/PM-daytime-resume-20261008-01/wrapper-packet-arrangement.md'
    raw=(ROOT/path).read_bytes();raw.decode('utf-8','strict')
    draft=dict(core_records=60,core_input_bytes=1021613,manifest_bytes=18904,authority_records=2,authority_input_bytes=13045,
        core_packet_bytes=1040517,authority_packet_bytes=31949,unique_core_authority_manifest_bytes=1053562,
        combined_exceeds_1mib_bytes=4986,status='OWNER_PRELIMINARY_SAVED_DATA_NOT_FINAL_PINS_NOT_ACTUAL_RUNTIME')
    assert draft['core_input_bytes']+draft['manifest_bytes']==draft['core_packet_bytes']
    assert draft['authority_input_bytes']+draft['manifest_bytes']==draft['authority_packet_bytes']
    assert draft['core_input_bytes']+draft['authority_input_bytes']+draft['manifest_bytes']==draft['unique_core_authority_manifest_bytes']
    assert draft['unique_core_authority_manifest_bytes']-1048576==4986
    compact=dict(manifest_bytes=14707,unique_core_authority_manifest_bytes=1049365,exceeds_1mib_bytes=789,
        disposition='NOT_ADOPTED_AS_CAP_PASS; owner corrected sign-expression before publication',actual='NOT_RUN')
    assert draft['core_input_bytes']+draft['authority_input_bytes']+compact['manifest_bytes']==compact['unique_core_authority_manifest_bytes']
    assert compact['unique_core_authority_manifest_bytes']-1048576==789
    scope=dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        decision='FINITE_STATIC_PREPARATION_DIFFERENT_INPUT_DOMAINS; AUTHORITY_65536_NOT_1MIB',
        existing_normative_basis='docs/architecture/q0-management-admission-amendment.md:127; authority input separate <=65536, reproduced input charged to one aggregate execution evidence',
        core_packet_bytes_max=1048576,current_authority_packet_bytes_max=65536,new_implementation_package_and_pair_bytes_max=1048576,
        new_pair_bytes_max=32768,execution_evidence_aggregate_bytes_max=1048576,
        requires='Final all60core/currentauthority including newdecision/NEWsource pins; exact domain and entire unique union accounting; independent08 new-wrapper review',
        owner_preliminary=draft,owner_compact_corrected=compact,
        snapshot='.orchestration/reports/PM-daytime-resume-20261008-01/record-before-packet.json',
        delivery='Existing03 source continuation decision sent; arithmetic correction acknowledged, no restart',
        actual='NOT_RUN',runtime_identity='UNRESOLVED_DEFAULT_CLOSED',execution_authorized=False,final_source_submission='NOT_OBSERVED')
    row['wrapper_packet_source_arrangement']=scope
    rec['operational_control_20261008']['wrapper_packet_source_arrangement']=scope
    rec['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['future_review_packet_decision']=path
    rec['coordination_notice']='03 sourceprep active; finite packet interpretation uses EXISTING authority<=65536; final source/pins/independent08 pending; old source acceptance and all execution gates preserved'
    assert rec['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
    assert not rec['external_user_fake_execution_gate']['user_run_authorized']
    data=(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8');assert len(data)<=1048576
    tmp=RECORD.with_name('record.daytime-packet-pm.tmp');assert not tmp.exists()
    with tmp.open('xb') as file:file.write(data);file.flush();os.fsync(file.fileno())
    assert RECORD.read_bytes()==old;os.replace(tmp,RECORD);assert RECORD.read_bytes()==data
    print(json.dumps({'status':'PASS_SAVED_PACKET_POLICY_ONLY','authority_limit':65536,'evidence_aggregate_limit':1048576,
        'preliminary_excess':4986,'compact_excess':789,'final_pins_adopted':False,'behavior':'NOT_RUN','addendum_sha256':scope['sha256'],'addendum_bytes':len(raw)}))
if __name__=='__main__':main()
