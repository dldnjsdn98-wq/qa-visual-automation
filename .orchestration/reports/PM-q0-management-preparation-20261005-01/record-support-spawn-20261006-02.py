"""PM saved-data observed spawn bookkeeping; no implementation inspection/execution."""
import json,os,pathlib
DIR=pathlib.Path('C:/Dev/qa-visual-automation/.orchestration/reports/PM-q0-management-preparation-20261005-01')
p=DIR/'record.json';raw=p.read_bytes();r=json.loads(raw)
t=r['tasks']['PREP-DESKTOP-ISOLATION-CAPABILITY-001']
assert t['revision']=='management-implementation-20261006-02' and t['status']=='IN_PROGRESS'
assert r['current_implementation_gate']['status']=='CLOSED_BEHAVIOR_NOT_RUN'
with (DIR/'record-before-support-spawn-20261006-02.json').open('xb') as f:f.write(raw)
t['execution']='Observedturn01a11144-7753-7ea2-9f3b-1ea1f09f7fd0 inProgress/errornull/activecursor6; originalinputs/NEW13sourceinitialization ownerreported3030e3/4bebc6; finalsourcepins/results notyetreceived'
t['support_status']='PMread_thread observed3completed spawnAgent tool calls with distinctreceiverIDs and exactsol/highrequests; results/closepending; no duplicatePMassignment'
t['supports']=[
 {'slice':'A','id':'01a11148-743d-7302-9cfa-03e8cfdfc336','spawn_tool_call':'exec-d1eeb0a9-8d63-4cea-82a5-1ed418c0f4fc','scope':'NEWobservation.py/test_observation.py;001','difficulty':'high','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified','status':'SPAWN_CONFIRMED_RESULT_PENDING'},
 {'slice':'B','id':'01a11148-7555-7cd2-b76d-c09cb40673dd','spawn_tool_call':'exec-bede8d84-1aea-4930-940b-fd93dda5f2ef','scope':'NEWcontrol.py/test_control.py;007+acceptedreturnforparent008','difficulty':'high','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified','status':'SPAWN_CONFIRMED_RESULT_PENDING'},
 {'slice':'C','id':'01a11148-76bd-7111-9e7f-37042554f617','spawn_tool_call':'exec-94151c77-d06a-434f-91de-7817ccef01d0','scope':'NEWrun_fake.py/fixtures.py/contract-fixtures.json;009010+guestfixture003','difficulty':'high','requested_model':'gpt-6.1-sol','requested_reasoning_effort':'high','actual_model':'unverified','status':'SPAWN_CONFIRMED_RESULT_PENDING'}]
t['interface_update']='Parent exactacceptedguestenum EXISTING_STOPPED_GUEST corrected in owninterfaces and sent toC; existingcontractunchanged; no newreview/authority inferred'
r['pm_checks']['support_spawn_observation']='Read existing03 currentturn;3spawnAgent completed exactreceiver/model/reasoning arguments observed; outcomes and actualmodel unverified; snapshotcursor6 ownerstillactive'
data=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
temp=DIR/'record-support-spawn-20261006-02.tmp'
with temp.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw;os.replace(temp,p)
print(json.dumps({'status':'PASS','scope':'SAVED_DATA_THREE_SPAWNS_OBSERVED','support_count':3,'source_completion':'PENDING','actual_model':'unverified','behavior':'NOT_RUN'},separators=(',',':')))
