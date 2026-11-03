"""Prepared PM saved-data final adoption only, NOT executed before r2 ACCEPTED.
Requires manually authored exact reviewer final pins after whole-pair intake.
Does not execute candidate/command, create evidence/reservation, or authorize agents.
"""
import hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation')
PREFIX='.orchestration/reports/PM-first-execution-route-20261009-01/'
D=ROOT/PREFIX
PKG='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2'
RECORD='.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
SCOPE='ACCEPTED_CONDITIONAL_TRIAL_SOURCE_AND_COMMAND_ONLY_WITH_BEHAVIOR_NOT_RUN'
def read(rel):
 p=ROOT/rel;assert ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read(1048577);z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and len(b)<=1048576
 b.decode('utf-8');return b
def pairs(rows):
 d={}
 for k,v in rows:assert k not in d;d[k]=v
 return d
def load(rel):return json.loads(read(rel).decode('utf-8'),object_pairs_hook=pairs)
def pin(rel):
 b=read(rel);return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(name,obj,cap=1048576):
 b=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(b)<=cap
 with (D/name).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(PREFIX+name)==b
 return pin(PREFIX+name)
def main():
 assert pathlib.Path.cwd()==ROOT
 packet=load(PREFIX+'source-review-r2-final-pins.json')
 assert packet['verdict']==SCOPE and packet['findings']==[] and packet['whole_pair_read_complete'] is True
 assert packet['reviewer_execution']['status']=='completed' and packet['reviewer_execution']['error'] is None
 assert packet['resolved_source_findings']==['R08-TRIAL-001','R08-TRIAL-002']
 rp=pin(packet['report']['path']);hp=pin(packet['handoff']['path'])
 assert rp==packet['report'] and hp==packet['handoff'] and rp['bytes']+hp['bytes']<=32768
 assert rp['path']=='.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-pure-fake-source-command-20261009-01-r2.md'
 assert hp['path']=='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-pure-fake-source-command-20261009-01-r2.md'
 for rel in [rp['path'],hp['path']]:assert SCOPE in read(rel).decode('utf-8')
 idxpin=pin(PREFIX+'trial-source-r2-review-inputs.json')
 assert idxpin['bytes']==35901 and idxpin['sha256']=='590f1f947a53a23109d850329dad9003e3dd2c773d0faf58b2ea910a389ec881'
 idx=load(idxpin['path']);assert len(idx['inputs'])==167 and sum(x['bytes'] for x in idx['inputs'])==3622635
 for row in idx['inputs']:assert pin(row['path'])==row,row['path']
 m=load(PKG+'/wrapper-inputs.json');j=load(PKG+'/publication-integrity.json')
 wrapper=pin(PKG+'/wrapper.ps1');manifest=pin(PKG+'/wrapper-inputs.json');integrity=pin(PKG+'/publication-integrity.json')
 assert wrapper['sha256']=='f69225b5f7c146d7b242a22f15337a0062a0c6e1e3b564677006ec3c02672bde'
 assert manifest['sha256']=='50aa1c930b3c1d2d03c0044e5c90ab58d97acd673367722e579b8f8dfb57bc2b'
 assert integrity['sha256']=='0df217303fc5c6266d70a5ddb073ff0013bcc9abe8e20d210b807beadebd9da4'
 assert m['revision']=='pure-fake-trial-admission-20261009-01-r2' and m['package']==PKG
 assert m['fixedLaunch']['userCommandActivated'] is False and m['runtime']['transitiveClosureComplete'] is False
 intentpin=m['trialAdmission']['activationPin'];assert pin(intentpin['path'])==intentpin
 intent=load(intentpin['path']);assert intent['derivative']==PKG and intent['revision']=='pure-fake-trial-admission-20261009-01'
 assert intent['grantId']=='PM-PURE-FAKE-TRIAL-20261009-01' and intent['maxAttempts']==1 and intent['retryAllowed'] is False
 assert intent['agentExecutionAuthorized'] is False and intent['actualQ0Authorized'] is False
 assert not (ROOT/intent['evidencePath']).exists() and not (ROOT/intent['reservationPath']).exists()
 assert not (D/'trial-final-adoption-receipt.json').exists()
 command=j['exactCommand'];assert type(command) is str and len(command.encode())==669<=2048
 assert wrapper['sha256'] in command and manifest['sha256'] in command and integrity['sha256'] not in command
 for rel in [PKG+'.md','.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01-r2.md']:
  assert '\n'+command+'\n' in read(rel).decode('utf-8')
 raw=read(RECORD);r=json.loads(raw.decode('utf-8'),object_pairs_hook=pairs)
 assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='READY_FOR_REVIEW'
 assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='IN_PROGRESS'
 assert r['pure_fake_trial_gate_20261009']['human_conditional_one_shot_authorized'] is True
 assert r['pure_fake_trial_gate_20261009']['contract_review']=='ACCEPTED_CONTRACT_ONLY'
 assert r['trial_source_review_20261009']['r2_review']['status']=='IN_PROGRESS'
 assert r['external_user_fake_execution_gate']['actual_q0_authorized'] is False
 save('record-before-final-trial-r2-adoption.json',r)
 adoption={'status':'PASS_PM_EXACT_INDEPENDENT_R2_SOURCE_COMMAND_INTAKE_AND_ADOPTION_ONLY','accepted_scope':SCOPE,'report':rp,'handoff':hp,'pair_bytes':rp['bytes']+hp['bytes'],'metadata_input_paths':167,'metadata_input_bytes':3622635,'index':idxpin,'whole_pair_read':packet['whole_pair_read_receipt'],'reviewer_execution':packet['reviewer_execution'],'findings':[],'resolved_source_findings':packet['resolved_source_findings'],'seals':{'wrapperSha256':wrapper['sha256'],'manifestSha256':manifest['sha256'],'integritySha256':integrity['sha256']},'candidate_execution':'NOT_RUN','actual_q0_authorized':False}
 adoptionpin=save('source-command-r2-review-adoption-receipt.json',adoption)
 final={'schema':'pm-conditional-pure-fake-final-adoption/1','revision':m['revision'],'status':'ADOPTED_CONDITIONAL_ONE_SHOT_SOURCE_AND_EXACT_COMMAND','grantId':intent['grantId'],'mode':intent['mode'],'derivative':PKG,'intentSha256':intentpin['sha256'],'seals':adoption['seals'],'fixedLaunch':{'userCommandActivated':True,'command':command},'independentReview':{'verdict':SCOPE,'findings':[],'report':rp,'handoff':hp},'maxAttempts':1,'retryAllowed':False,'agentExecutionAuthorized':False,'actualQ0Authorized':False,'transitiveClosureComplete':False}
 assert read(RECORD)==raw
 finalpin=save('trial-final-adoption-receipt.json',final,4096)
 for tid in ['PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001']:
  r['tasks'][tid].update(status='DONE',review_result='ACCEPTED',accepted_scope=SCOPE,pm_adoption=adoption)
 r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['execution']=packet['reviewer_execution']
 r['pure_fake_trial_gate_20261009'].update(status='R2_SOURCE_COMMAND_ACCEPTED_PM_FINAL_SEALS_READY_USER_ONCE_NOT_EXECUTED',derivative_review='ACCEPTED_R2_SOURCE_COMMAND_ONLY',pm_final_pins_adopted=True,user_command_activated=True,final_record=finalpin,source_review_adoption=adoption,user_command_delivered=False,attempts_observed=0,evidence_received=False)
 r['trial_source_review_20261009']['r2_review'].update(status='ACCEPTED_R2_SOURCE_COMMAND_PM_ADOPTED',final_adoption=adoption,current_command_activated=True,future_final_record=finalpin)
 r['first_execution_route_20261009'].update(status='FINAL_R2_SOURCE_COMMAND_ADOPTED_READY_CONDITIONAL_USER_ONCE',runtime_authorized=False,user_command_activated=True,user_execution_authorized=True,final_record=finalpin)
 r['external_user_fake_execution_gate'].update(status='EXACT_R2_CONDITIONAL_USER_ONCE_ACTIVATED_NOT_EXECUTED',user_run_authorized=True,actual_q0_authorized=False,required='Previously approved user executes exact reviewed r2 command once; independent actual-evidence review AFTER receipt; no agent execution/retry')
 r['status']='R2_CONDITIONAL_USER_ONCE_SOURCE_COMMAND_ADOPTED_READY_NOT_EXECUTED'
 r['current_stage']='CONDITIONAL_R2_USER_ONCE_READY_SOURCE_COMMAND_ACCEPTED_BEHAVIOR_NOT_RUN'
 r['project_state_updates']['current_milestone']=r['current_stage'];r['project_state_updates']['active_roles']=['01'];r['project_state_updates']['waiting_roles']=['02','03','04','05','06','07','08','09']
 r['next']='Publish exact r2 command once under existing human conditional approval -> user ordinary PowerShell once -> PM receipt intake -> independent08 actual evidence; no repeated approval/no retry/actualQ0false'
 new=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(new)<=1048576 and read(RECORD)==raw
 temp=D/'record-final-trial-r2-adopted-next.json'
 with temp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
 os.replace(temp,ROOT/RECORD);assert read(RECORD)==new
 print(json.dumps({'status':'PASS_SAVED_R2_SOURCE_REVIEW_ADOPTION_AND_USER_COMMAND_ACTIVATION_ONLY','final_record':finalpin,'adoption':adoptionpin,'grant_id':intent['grantId'],'candidate_execution':'NOT_RUN','agent_execution_authorized':False,'actual_q0_authorized':False,'user_command_ready':True,'exact_command':command},separators=(',',':')))
if __name__=='__main__':main()
