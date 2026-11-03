"""PM saved-data adoption after exact independent ACCEPTED source/command review.
Never run target code, create reservation/evidence, or execute the reviewed command.
Requires a PM-authored final pins packet after whole independent-pair intake.
"""
import hashlib,json,os,pathlib,stat
ROOT=pathlib.Path('C:/Dev/qa-visual-automation');D=ROOT/'.orchestration/reports/PM-first-execution-route-20261009-01'
P=ROOT/'.orchestration/reports/PM-q0-management-preparation-20261005-01/record.json'
PKG='.orchestration/reports/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01'
SCOPE='ACCEPTED_CONDITIONAL_TRIAL_SOURCE_AND_COMMAND_ONLY_WITH_BEHAVIOR_NOT_RUN'
def read(rel):
 p=ROOT/rel;assert ROOT in p.parents and '..' not in p.parts
 for a in [p,*p.parents]:
  s=a.lstat();assert not stat.S_ISLNK(s.st_mode) and not(getattr(s,'st_file_attributes',0)&0x400)
 s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_size<=1048576
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read(1048577);z=os.fstat(f.fileno())
 t=p.stat();sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
 assert sig(s)==sig(a)==sig(z)==sig(t) and len(b)<=1048576;b.decode('utf-8');return b
def pin(rel):
 b=read(rel);return {'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def pairs(rows):
 d={}
 for k,v in rows:assert k not in d;d[k]=v
 return d
def decode(b):return json.loads(b.decode('utf-8'),object_pairs_hook=pairs)
def save(name,obj,cap=1048576):
 b=(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(b)<=cap
 with (D/name).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert (D/name).read_bytes()==b
 return pin('.orchestration/reports/PM-first-execution-route-20261009-01/'+name)
def main():
 assert pathlib.Path.cwd()==ROOT
 packet=decode(read('.orchestration/reports/PM-first-execution-route-20261009-01/source-review-final-pins.json'))
 assert packet['verdict']==SCOPE and packet['findings']==[] and packet['whole_pair_read_complete'] is True
 assert packet['reviewer_execution']['status']=='completed' and packet['reviewer_execution']['error'] is None
 rp=pin(packet['report']['path']);hp=pin(packet['handoff']['path'])
 assert rp==packet['report'] and hp==packet['handoff'] and rp['bytes']+hp['bytes']<=32768
 assert rp['path']=='.orchestration/reports/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-pure-fake-source-command-20261009-01.md'
 assert hp['path']=='.orchestration/handoffs/REVIEW-DESKTOP-ISOLATION-PREPARATION-001-08-pure-fake-source-command-20261009-01.md'
 assert SCOPE in read(rp['path']).decode() and SCOPE in read(hp['path']).decode()
 idx=decode(read('.orchestration/reports/PM-first-execution-route-20261009-01/trial-source-review-inputs.json'))
 assert len(idx['inputs'])==136
 for row in idx['inputs']:assert pin(row['path'])==row,row['path']
 source={x['path']:x for x in idx['inputs']}
 manifest=decode(read(PKG+'/wrapper-inputs.json'));integrity=decode(read(PKG+'/publication-integrity.json'))
 assert manifest['fixedLaunch']['userCommandActivated'] is False
 assert manifest['runtime']['transitiveClosureComplete'] is False
 command=integrity['exactCommand'];assert type(command) is str and len(command.encode())<=2048
 for rel in [PKG+'.md','.orchestration/handoffs/PREP-DESKTOP-ISOLATION-CAPABILITY-001-03-pure-fake-trial-20261009-01.md']:
  assert '\n'+command+'\n' in read(rel).decode()
 wrapper=source[PKG+'/wrapper.ps1'];mp=source[PKG+'/wrapper-inputs.json'];ip=source[PKG+'/publication-integrity.json']
 assert wrapper['sha256']=='f691e297c99892341b7397cdc2ef3e28e0175b5cdac73602a8cfd747677f68f9'
 assert mp['sha256']=='ce5cbfe8a0dfa3795d28288b0bf018923a589954faf11aca732383e0615efa42'
 assert ip['sha256']=='b71058df3818b190eb67fbb75cc4058fc26ee6f9a724c8c67214a4040318cc5d'
 assert wrapper['sha256'] in command and mp['sha256'] in command and ip['sha256'] not in command
 intent=decode(read('.orchestration/reports/PM-first-execution-route-20261009-01/conditional-trial-activation-intent.json'))
 grant=intent['grantId'];mode=intent['mode'];assert grant=='PM-PURE-FAKE-TRIAL-20261009-01' and mode=='PURE_FAKE_ONE_SHOT_PARTIAL_RUNTIME'
 assert not (ROOT/intent['evidencePath']).exists() and not (D/'trial-final-adoption-receipt.json').exists()
 raw=P.read_bytes();r=decode(raw)
 assert r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']['status']=='READY_FOR_REVIEW'
 assert r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['status']=='IN_PROGRESS'
 assert r['pure_fake_trial_gate_20261009']['human_conditional_one_shot_authorized'] is True
 assert r['pure_fake_trial_gate_20261009']['contract_review']=='ACCEPTED_CONTRACT_ONLY'
 with (D/'record-before-final-trial-adoption.json').open('xb') as f:f.write(raw)
 adoption={'status':'PASS_PM_EXACT_INDEPENDENT_SOURCE_COMMAND_INTAKE_AND_ADOPTION_ONLY','accepted_scope':SCOPE,'report':rp,'handoff':hp,'pair_bytes':rp['bytes']+hp['bytes'],'metadata_input_paths':136,'metadata_input_bytes':2778026,'whole_pair_read':packet['whole_pair_read_receipt'],'reviewer_execution':packet['reviewer_execution'],'findings':[],'seals':{'wrapperSha256':wrapper['sha256'],'manifestSha256':mp['sha256'],'integritySha256':ip['sha256']},'candidate_execution':'NOT_RUN','actual_q0_authorized':False}
 save('source-command-review-adoption-receipt.json',adoption)
 final={'schema':'pm-conditional-pure-fake-final-adoption/1','revision':'pure-fake-trial-admission-20261009-01','status':'ADOPTED_CONDITIONAL_ONE_SHOT_SOURCE_AND_EXACT_COMMAND','grantId':grant,'mode':mode,'derivative':PKG,'intentSha256':manifest['trialAdmission']['activationPin']['sha256'],'seals':adoption['seals'],'fixedLaunch':{'userCommandActivated':True,'command':command},'independentReview':{'verdict':SCOPE,'findings':[],'report':rp,'handoff':hp},'maxAttempts':1,'retryAllowed':False,'agentExecutionAuthorized':False,'actualQ0Authorized':False,'transitiveClosureComplete':False}
 assert P.read_bytes()==raw
 finalpin=save('trial-final-adoption-receipt.json',final,4096)
 for tid in ['PREP-DESKTOP-ISOLATION-CAPABILITY-001','REVIEW-DESKTOP-ISOLATION-PREPARATION-001']:
  r['tasks'][tid].update(status='DONE',review_result='ACCEPTED',accepted_scope=SCOPE,pm_adoption=adoption)
 r['tasks']['REVIEW-DESKTOP-ISOLATION-PREPARATION-001']['execution']=packet['reviewer_execution']
 r['pure_fake_trial_gate_20261009'].update(status='SOURCE_COMMAND_ACCEPTED_PM_FINAL_SEALS_ADOPTED_READY_FOR_USER_ONCE',derivative_review='ACCEPTED_SOURCE_AND_COMMAND_ONLY',pm_final_pins_adopted=True,user_command_activated=True,final_record=finalpin,source_review_adoption=adoption,user_command_delivered=False,attempts_observed=0,evidence_received=False)
 r['trial_source_review_20261009'].update(status='ACCEPTED_SOURCE_COMMAND_PM_ADOPTED',final_adoption=adoption,current_command_activated=True,future_final_record=finalpin)
 r['first_execution_route_20261009'].update(status='FINAL_SOURCE_COMMAND_ADOPTED_READY_FOR_CONDITIONAL_USER_ONCE',runtime_authorized=False,user_command_activated=True,user_execution_authorized=True,final_record=finalpin)
 r['external_user_fake_execution_gate'].update(status='EXACT_NEW_CONDITIONAL_USER_ONE_SHOT_ACTIVATED_NOT_EXECUTED',user_run_authorized=True,actual_q0_authorized=False,required='User executes exact reviewed command once under priorconditionalauthority; independent actual-evidence review AFTER receipt; no agent execution/retry')
 r['status']='NEW_CONDITIONAL_USER_ONE_SHOT_SOURCE_COMMAND_ADOPTED_READY_NOT_EXECUTED';r['current_stage']='CONDITIONAL_USER_ONE_SHOT_READY_SOURCE_COMMAND_ACCEPTED_BEHAVIOR_NOT_RUN'
 r['project_state_updates']['current_milestone']=r['current_stage'];r['project_state_updates']['active_roles']=['01'];r['project_state_updates']['waiting_roles']=['02','03','04','05','06','07','08','09']
 r['next']='Publish exact command once under existing conditionalhumanapproval -> userordinaryPowerShellonce -> PMreceiptintake -> independent08actualevidence; no repeatapproval/no retry/actualQ0false'
 new=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode();assert len(new)<=1048576 and P.read_bytes()==raw
 tmp=D/'record-final-trial-adopted-next.json'
 with tmp.open('xb') as f:f.write(new);f.flush();os.fsync(f.fileno())
 os.replace(tmp,P);assert P.read_bytes()==new
 print(json.dumps({'status':'PASS_SAVED_SOURCE_REVIEW_ADOPTION_AND_USER_COMMAND_ACTIVATION_ONLY','final_record':finalpin,'grant_id':grant,'candidate_execution':'NOT_RUN','agent_execution_authorized':False,'actual_q0_authorized':False,'user_command_ready':True,'exact_command':command},separators=(',',':')))
if __name__=='__main__':main()
