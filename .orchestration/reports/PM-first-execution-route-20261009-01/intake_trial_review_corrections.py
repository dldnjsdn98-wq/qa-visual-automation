"""PM saved-data intake of a completed CHANGES_REQUESTED pair; no target execution.
Requires a manually authored exact final-pair packet after whole-pair reading.
Prepares one unactivated revision intent under the SAME unused one-shot grant.
"""
import hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
PREFIX='.orchestration/reports/PM-first-execution-route-20261009-01/'
OLD='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01'
NEW=OLD+'-r2'
RECORD='.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
def read(rel):
 p=ROOT/rel;assert ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read(1048577);z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and len(b)<=1048576
 return b
def pairs(rows):
 d={}
 for k,v in rows:assert k not in d;d[k]=v
 return d
def decode(raw):return json.loads(raw.decode('utf-8'),object_pairs_hook=pairs)
def pin(rel):
 b=read(rel);return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(name,obj,limit=1048576):
 b=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(b)<=limit
 with (D/name).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(PREFIX+name)==b
 return pin(PREFIX+name)
def main():
 assert pathlib.Path.cwd()==ROOT
 packet=decode(read(PREFIX+'trial-source-changes-final-pins.json'))
 assert packet['verdict']=='CHANGES_REQUESTED' and packet['whole_pair_read_complete'] is True
 assert packet['reviewer_execution']['status']=='completed' and packet['reviewer_execution']['error'] is None
 assert len(packet['findings'])==2 and len({x['id'] for x in packet['findings']})==2
 rp,hp=packet['report'],packet['handoff']
 assert rp['path']=='.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-pure-fake-source-command-20261009-01.md'
 assert hp['path']=='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-pure-fake-source-command-20261009-01.md'
 assert pin(rp['path'])==rp and pin(hp['path'])==hp and rp['bytes']+hp['bytes']<=32768
 for rel in [rp['path'],hp['path']]:
  text=read(rel).decode('utf-8');assert 'CHANGES_REQUESTED' in text
  for finding in packet['findings']:assert finding['id'] in text
 idx=decode(read(PREFIX+'trial-source-review-inputs.json'))
 assert len(idx['inputs'])==136
 for row in idx['inputs']:assert pin(row['path'])==row,row['path']
 intent=decode(read(PREFIX+'conditional-trial-activation-intent.json'))
 assert intent['derivative']==OLD and intent['grantId']=='PM-PURE-FAKE-TRIAL-20261009-01'
 assert intent['maxAttempts']==1 and intent['retryAllowed'] is False
 assert intent['agentExecutionAuthorized'] is False and intent['actualQ0Authorized'] is False
 assert not (ROOT/intent['evidencePath']).exists() and not (ROOT/intent['reservationPath']).exists()
 assert not (D/'trial-final-adoption-receipt.json').exists() and not (ROOT/NEW).exists()
 original_record=read(RECORD);r=decode(original_record)
 assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='READY_FOR_REVIEW'
 assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='IN_PROGRESS'
 assert r['pure_fake_trial_gate_20261009']['human_conditional_one_shot_authorized'] is True
 assert r['pure_fake_trial_gate_20261009']['contract_review']=='ACCEPTED_CONTRACT_ONLY'
 receipt={'status':'PASS_PM_EXACT_CHANGES_REQUESTED_PAIR_AND_INPUT_PRESERVATION_INTAKE_ONLY','verdict':packet['verdict'],'report':rp,'handoff':hp,'pair_bytes':rp['bytes']+hp['bytes'],'reviewer_execution':packet['reviewer_execution'],'findings':packet['findings'],'metadata_inputs':136,'metadata_bytes':sum(x['bytes'] for x in idx['inputs']),'whole_pair_read':packet['whole_pair_read_receipt'],'candidate_execution':'NOT_RUN','current_command_activated':False,'actual_q0_authorized':False}
 receipt_pin=save('trial-source-changes-intake-receipt.json',receipt)
 intent['derivative']=NEW
 assert intent['fixedLaunchTemplate']['argv'][3]==OLD+'/preflight.py'
 intent['fixedLaunchTemplate']['argv'][3]=NEW+'/preflight.py'
 intent_pin=save('conditional-trial-activation-intent-r2.json',intent,4096)
 ops=[]
 def op(keys,value):
  d=r
  for k in keys[:-1]:d=d[k]
  ops.append({'keys':keys,'expected':d.get(keys[-1]),'value':value})
 for tid,status in [('PREP-DESKTOP-ISOLATION-CAPABILITY-001','READY'),('REVIEW-DESKTOP-ISOLATION-PREPARATION-001','BLOCKED')]:
  op(['tasks',tid,'status'],status)
  op(['tasks',tid,'review_result'],'CHANGES_REQUESTED')
  op(['tasks',tid,'revision'],'pure-fake-trial-admission-20261009-01-r2')
  op(['tasks',tid,'source_command_review_changes'],receipt)
 op(['tasks','PREP-DESKTOP-ISOLATION-CAPABILITY-001','dependency'],'Completed08 exact CHANGES_REQUESTED pair adopted; only two finite findings and derivative binding/cap impacts; same unused one-shot grant')
 op(['tasks','REVIEW-DESKTOP-ISOLATION-PREPARATION-001','dependency'],'BLOCKED until03 corrected-r2 formalRFR and PM exact intake; previous two findings retained; no repeated clause review')
 op(['trial_source_review_20261009','status'],'CHANGES_REQUESTED_PAIR_PM_INTAKE_COMPLETE_CORRECTED_SOURCE_REQUIRED')
 op(['trial_source_review_20261009','changes_intake'],receipt)
 op(['trial_source_review_20261009','current_command_activated'],False)
 op(['pure_fake_trial_gate_20261009','status'],'SOURCE_COMMAND_CHANGES_REQUESTED_FINITE_R2_PREPARATION_READY')
 op(['pure_fake_trial_gate_20261009','derivative_review'],'CHANGES_REQUESTED')
 op(['pure_fake_trial_gate_20261009','correction_intent'],intent_pin)
 op(['first_execution_route_20261009','status'],'CONDITIONAL_TRIAL_TWO_SOURCE_FINDINGS_R2_PREPARATION_READY')
 op(['status'],'NEW_TRIAL_SOURCE_COMMAND_CHANGES_REQUESTED_FINITE_R2_READY_RUNTIME_CLOSED')
 stage='CONDITIONAL_TRIAL_FINITE_SOURCE_CORRECTION_READY_RUNTIME_CLOSED'
 op(['current_stage'],stage)
 op(['project_state_updates','current_milestone'],stage)
 op(['project_state_updates','active_roles'],['01'])
 op(['project_state_updates','waiting_roles'],['02','03','04','05','06','07','08','09'])
 op(['next'],'Existing03 finite r2 corrections under same unused grant -> PM exact RFR intake -> existing08 finite changed source/command re-review -> ACCEPTED/PM seals -> already approved user once -> independent actual evidence; no agent execution or repeated approval')
 assert read(RECORD)==original_record
 patch_pin=save('trial-source-corrections-ready.patch.json',{'operations':ops,'receipt':receipt_pin,'intent':intent_pin})
 print(json.dumps({'status':'PASS_SAVED_DATA_CORRECTION_INTAKE_AND_UNACTIVATED_INTENT_ONLY','receipt':receipt_pin,'intent':intent_pin,'patch':patch_pin,'grantId':intent['grantId'],'candidate_execution':'NOT_RUN','reservation_created':False,'user_command_activated':False}))
if __name__=='__main__':main()
