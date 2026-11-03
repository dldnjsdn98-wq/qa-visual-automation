"""Parent owns review/run/evidence. Helper01 untouched. Author sol/medium,
actual unverified. Non-atomic writes: parent serializes/reconciles; no retry.
No candidate/native/reservation access or tests.
"""
import copy
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path
ROOT = Path('C:/Dev/qa-visual-automation')
PYTHON = Path('C:/Users/dldnj/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
FILES = ('.orchestration/PROJECT_STATE.yaml', '.orchestration/TASKS.yaml',
  '.orchestration/ACCEPTANCE.yaml')
KEY = 'hyperv_user_class_probe_20261005'
TASK = 'REVIEW-HYPERV-READINESS-001'
R1 = 'user-class-probe-plan-01'
R2 = 'user-class-probe-plan-02'
HISTORY = 'historical_user_class_plan_r1_task_snapshot_20261005'
RECORD_HISTORY = 'historical_user_class_plan_r1_record_snapshot_20261005'
NATIVE_HISTORY = 'historical_native_result_task_snapshot_20261005'
R2_DIR = '.orchestration/reports/PM-hyperv-user-class-probe-20261005-02'
STAGES = ('CHANGES_REQUESTED', 'CORRECTION_STARTED', 'REVIEW_READY',
  'REVIEW_DELIVERED', 'REVIEW_STARTED', 'REVIEW_ACCEPTED_USER_ACTION_READY')
PIN_NAMES = ('manifest', 'activation', 'report', 'handoff')
OBS = ('observed_turn', 'latest_cursor', 'dispatch_clock_utc')
WORKER = ('worker', 'worker_requested_model', 'worker_requested_reasoning',
  'worker_actual_model')
ALLOWED = set(OBS + WORKER + ('independent_verdict', 'independent_executable', 'input_count', 'input_bytes'))
for name in PIN_NAMES:
 ALLOWED.update((name, name + '_sha256', name + '_bytes'))
FIXED = {
 'manifest': '.orchestration/reports/PM-hyperv-user-class-plan-inputs-20261005-02.json',
 'activation': '.orchestration/handoffs/REVIEW-HYPERV-READINESS-001-user-class-plan-activation-20261005-02.md',
}
DELIVERED = 'DELIVERED_EXISTING08_MATCHING_THREAD_ID_ISERROR_FALSE'
STARTED = 'STARTED_EXISTING08_STATIC_NEW_PLAN_REVIEW'
COMPLETED = 'COMPLETED_INDEPENDENT_STATIC_REVIEW_ERROR_NULL_IDLE'
IMMUTABLE = {}
def require(ok, message):
 if not ok:
  raise ValueError(message)
def unique_pairs(pairs):
 out = {}
 for key, value in pairs:
  require(key not in out, 'Duplicate JSON key: ' + key)
  out[key] = value
 return out
def json_data(text):
 require(len(text.encode('utf-8')) <= 65536, 'JSON size bound')
 return json.loads(text, object_pairs_hook=unique_pairs,
     parse_constant=lambda _: require(False, 'Nonfinite JSON'))
def expected_pair(revision):
 suffix = '01' if revision == R1 else '02'
 base = TASK + '-08-user-class-plan-20261005-' + suffix + '.md'
 return {name: '.orchestration/' + directory + '/' + base
   for name, directory in (('report', 'reports'), ('handoff', 'handoffs'))}
def no_link(path):
 require(path.is_absolute(), 'Absolute path required')
 for node in (path,) + tuple(path.parents):
  info = node.lstat()
  require(not stat.S_ISLNK(info.st_mode) and
    not (getattr(info, 'st_file_attributes', 0) & 0x400),
    'Link/reparse point: ' + str(node))
def read(rel, limit):
 require(rel in FILES or rel in FIXED.values() or
   rel in expected_pair(R1).values() or rel in expected_pair(R2).values(),
   'Unnamed read: ' + str(rel))
 path = ROOT / rel
 no_link(path)
 before = path.stat()
 require(stat.S_ISREG(before.st_mode) and before.st_size <= limit, 'Read bound/type')
 with path.open('rb') as stream:
  opened = os.fstat(stream.fileno())
  raw = stream.read(limit + 1)
  after = os.fstat(stream.fileno())
 no_link(path)
 current = path.stat()
 # Windows path stat ctime is creation time while fstat ctime is change time.
 # Compare same-semantics identity/size/mtime, then full immutable byte readback.
 sig = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)
 require(sig(before) == sig(opened) == sig(after) == sig(current) and
   len(raw) == before.st_size, 'Read changed: ' + rel)
 raw.decode('utf-8-sig', 'strict')
 return raw
def pinned(data, name, wanted):
 require(data.get(name) == wanted, 'Exact named pin required: ' + name)
 size = data.get(name + '_bytes')
 digest = data.get(name + '_sha256')
 require(type(size) is int and 0 < size <= 65536, 'Pin byte bound')
 require(isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest), 'SHA256')
 raw = read(wanted, 65536)
 require(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest,
   'External hash/bytes mismatch: ' + wanted)
 IMMUTABLE[wanted] = raw
 return raw
def observations(data):
 for key in OBS:
  value = data.get(key)
  require(isinstance(value, str) and 0 < len(value) <= 256 and
    '\n' not in value and '\r' not in value, 'Observed metadata: ' + key)
 require(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',
      data['observed_turn']), 'Observed turn ID')
 require(re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z',
      data['dispatch_clock_utc']), 'UTC dispatch clock')
def configure_yaml():
 sys.path.insert(0, str(ROOT / '.venv/Lib/site-packages'))
 import yaml
 require(Path(yaml.__file__) == ROOT / '.venv/Lib/site-packages/yaml/__init__.py',
   'Unexpected YAML dependency')
 class Loader(yaml.SafeLoader):
  def __init__(self, stream):
   super().__init__(stream)
   self.node_count = 0
   self.node_depth = 0
  def compose_node(self, parent, index):
   # Existing historical YAML contains named aliases. SafeLoader resolves them;
   # bounds and whole-record equality preserve those reviewed input semantics.
   self.node_count += 1
   self.node_depth += 1
   require(self.node_count <= 100000 and self.node_depth <= 64, 'YAML node bound')
   try:
    return super().compose_node(parent, index)
   finally:
    self.node_depth -= 1
  def construct_mapping(self, node, deep=False):
   out = {}
   for keynode, valuenode in node.value:
    key = self.construct_object(keynode, deep=deep)
    require(isinstance(key, (str, int)) and key != '<<' and key not in out,
      'Duplicate/merge/unsupported YAML key')
    out[key] = self.construct_object(valuenode, deep=deep)
   return out
 def parse(raw):
  require(len(raw) <= 2097152, 'YAML byte bound')
  doc = yaml.load(raw.decode('utf-8-sig', 'strict'), Loader=Loader)
  require(isinstance(doc, dict), 'YAML root mapping')
  return doc
 return parse
def task_map(doc):
 rows = doc['tasks']
 ids = [row['id'] for row in rows]
 require(len(ids) == 66 and len(set(ids)) == 66 and TASK in ids, 'Actual 66 unique IDs')
 return {row['id']: row for row in rows}
def guard(docs):
 require(docs[0][KEY] == docs[1][KEY] == docs[2][KEY], 'Three whole records unequal')
 record = docs[0][KEY]
 fixed = {'owner': '01', 'task_context': 'HYPERV-READINESS-001',
   'review_task_id': TASK, 'identity': 'PM-USER-CLASS-METADATA-20261005/one',
   'native_queries': 'NOT_RUN', 'new_attempt_launches': 0,
   'new_reservation': 'NOT_CREATED', 'old_grant': 'CONSUMED_NO_RESET_NO_RETRY',
   'old_native_reset': False, 'commit_push_now': False,
   'execution_by': 'HUMAN_EXTERNAL_ORDINARY_DLDNJ_ONLY'}
 for key, value in fixed.items():
  require(record.get(key) == value and type(record.get(key)) is type(value),
    'Protected common record: ' + key)
 tasks = task_map(docs[1])
 require(tasks['HYPERV-READINESS-001']['status'] == 'DONE' and
   tasks['PROOF-DESKTOP-EXPORT-001']['status'] == 'BLOCKED', 'Native/PROOF gate')
 require(NATIVE_HISTORY in tasks[TASK] and
   tasks[TASK][NATIVE_HISTORY]['current_revision'] == 'native-result-01',
   'Native snapshot missing')
 phases = {p['phase']: p for p in docs[2]['phases']}
 require([phases[n]['status'] for n in (1, 2, 3)] ==
   ['ACCEPTED', 'ACCEPTED', 'IN_PROGRESS'], 'Phase gate')
 criteria = phases[3]['criteria'] + docs[2]['desktop_transition']['criteria']
 require(len(criteria) == 12 and all(c['status'] == 'NOT_RUN' for c in criteria), '12 AC')
 q0 = docs[2]['desktop_q0_spec_review_gate_20261003']
 require('NO_GO' in q0['owner_result'] and 'NOT_RUN' in q0['runtime'] and
   'executionGo=false' in q0['runtime'] and 'PROOF BLOCKED' in q0['runtime'],
   'Full Q0 NO_GO')
 for doc in docs:
  require(doc['hyperv_native_one_shot_activation_20261005']['grant'] ==
    'CONSUMED_NO_RESET_NO_RETRY' and
    doc['hyperv_native_execution_result_20261005']['grant'] ==
    'CONSUMED_NO_RESET_NO_RETRY', 'Consumed grant')
def dump(value):
 return json.dumps(value, separators=(',', ':'), allow_nan=False)
def replace_line(text, key, value, indent=''):
 pattern = r'^' + re.escape(indent + key) + r':[^\r\n]*(?:\r?\n|$)'
 matches = list(re.finditer(pattern, text, re.M))
 require(len(matches) == 1, 'Unique scalar/flow field required: ' + key)
 match = matches[0]
 require(match.group(0).split(':', 1)[1].strip() != '', 'Multiline field: ' + key)
 eol = '\r\n' if '\r\n' in text else '\n'
 return text[:match.start()] + indent + key + ': ' + dump(value) + eol + text[match.end():]
def taskblock(text, old, values):
 matches = list(re.finditer(r'^- id: REVIEW-HYPERV-READINESS-001\r?\n.*?(?=^- id: |\Z)',
       text, re.M | re.S))
 require(len(matches) == 1, 'Exact task block')
 match = matches[0]
 block = match.group(0)
 eol = '\r\n' if '\r\n' in text else '\n'
 for key, value in values.items():
  if key in old:
   block = replace_line(block, key, value, '  ')
  else:
   require(key in (HISTORY, 'current_input_manifest_bytes', 'activation_handoff_bytes'), 'Only named new metadata may be appended')
   block = block.rstrip('\r\n') + eol + '  ' + key + ': ' + dump(value) + eol + eol
 return text[:match.start()] + block + text[match.end():]
def transition(stage, data, before, oldtask):
 record = copy.deepcopy(before)
 values = {}
 revision = before['revision']
 require(oldtask['current_revision'] == revision, 'Record/task revision mismatch')
 fields = {'CHANGES_REQUESTED': set(OBS + ('independent_verdict', 'independent_executable')),
   'CORRECTION_STARTED': set(OBS + WORKER),
   'REVIEW_READY': {'input_count', 'input_bytes'}, 'REVIEW_DELIVERED': set(OBS),
   'REVIEW_STARTED': set(OBS),
   'REVIEW_ACCEPTED_USER_ACTION_READY': set(OBS + ('independent_verdict', 'independent_executable'))}[stage]
 pins = ('report', 'handoff') if stage in ('CHANGES_REQUESTED', 'REVIEW_ACCEPTED_USER_ACTION_READY') else (
  ('manifest', 'activation') if stage == 'REVIEW_READY' else ())
 for name in pins:
  fields.update((name, name + '_sha256', name + '_bytes'))
 require(set(data) <= fields, 'DATA not allowed for this transition')
 if stage != 'REVIEW_READY':
  observations(data)
 for name in pins:
  wanted = FIXED[name] if name in FIXED else expected_pair(revision)[name]
  pinned(data, name, wanted)
 if pins == ('report', 'handoff'):
  require(data['report_bytes'] + data['handoff_bytes'] <= 24576, 'Review pair bound')
  require(data.get('independent_verdict') == ('CHANGES_REQUESTED' if stage ==
    'CHANGES_REQUESTED' else 'ACCEPTED'), 'Exact final08 verdict')
  require(data.get('independent_executable') in (('NOT_EXECUTABLE',) if stage ==
    'CHANGES_REQUESTED' else ('EXECUTABLE', 'EXECUTABLE_HUMAN_ONLY_ONE_RUN')), 'Exact executable verdict')
 record.update(data)
 if stage == 'CHANGES_REQUESTED':
  require(revision == R1 and before['status'] == 'INDEPENDENT_REVIEW_IN_PROGRESS' and
    before['review_execution_status'] == STARTED and oldtask['status'] == 'IN_PROGRESS',
    'CHANGES_REQUESTED predecessor')
  require(RECORD_HISTORY not in before and HISTORY not in oldtask, 'R1 already archived')
  record.update(status='CHANGES_REQUESTED', required_findings=['R08-USERCLASS-001'], review_execution_status=COMPLETED,
     execution_admission='BLOCKED_CHANGES_REQUESTED_NOT_EXECUTABLE')
  values.update(status='DONE', required_findings=['R08-USERCLASS-001'], execution_status=COMPLETED,
     review_result='CHANGES_REQUESTED', executable_result='NOT_EXECUTABLE')
  for name in ('report', 'handoff'):
   for suffix in ('', '_sha256', '_bytes'):
    values[name + suffix] = data[name + suffix]
  finaltask = copy.deepcopy(oldtask)
  finaltask.update(values)
  finaltask.update(observed_turn=data['observed_turn'], latest_cursor=data['latest_cursor'],
      dispatch_clock_observed_utc=data['dispatch_clock_utc'])
  values[HISTORY] = finaltask
  record[RECORD_HISTORY] = copy.deepcopy(record)
 elif stage == 'CORRECTION_STARTED':
  require(revision == R1 and before['status'] == 'CHANGES_REQUESTED' and
    before['independent_verdict'] == 'CHANGES_REQUESTED' and
    before['independent_executable'] == 'NOT_EXECUTABLE' and HISTORY in oldtask and
    RECORD_HISTORY in before, 'Correction predecessor/history')
  require(data.get('worker') == before['worker'], 'Same author required')
  require(data.get('worker_requested_model') == 'gpt-6.1-sol' and
    data.get('worker_requested_reasoning') in ('low', 'medium', 'high', 'xhigh') and
    data.get('worker_actual_model') == 'unverified', 'Worker request/actual contract')
  record.update(status='CORRECTION_STARTED', correction_directory=R2_DIR,
     correction_ownership='SAME_AUTHOR_EXCLUSIVE_NEW_R2_DIRECTORY',
     correction_runtime='NOT_RUN', execution_admission='BLOCKED_PENDING_R2_REVIEW')
 elif stage == 'REVIEW_READY':
  packet = json_data(read(data['manifest'], 65536).decode('utf-8-sig'))
  require(packet['input_count'] == data['input_count'] and packet['input_bytes'] == data['input_bytes'] and packet['input_count'] == len(packet['inputs']) and packet['input_bytes'] + data['manifest_bytes'] <= 1048576, 'Packet metadata')
  require(revision == R1 and before['status'] == 'CORRECTION_STARTED' and
    before.get('correction_directory') == R2_DIR and HISTORY in oldtask and
    RECORD_HISTORY in before, 'R2 ready predecessor')
  record.update(revision=R2, status='INDEPENDENT_REVIEW_READY', independent_verdict=None,
     independent_executable=None, review_delivery_status='NOT_DISPATCHED',
     review_execution_status='NOT_STARTED', execution_admission='BLOCKED_PENDING_R2_REVIEW')
  for key in ('report', 'report_sha256', 'report_bytes', 'handoff', 'handoff_sha256',
     'handoff_bytes', 'observed_turn', 'latest_cursor', 'dispatch_clock_utc'):
   record.pop(key, None)
  values.update(status='READY', current_revision=R2, review_result=None,
     executable_result=None, report=None, report_sha256=None, report_bytes=None,
     handoff=None, handoff_sha256=None, handoff_bytes=None,
     required_findings=['R08-USERCLASS-001'], observed_turn=None, latest_cursor=None,
     dispatch_clock_observed_utc=None, current_input_manifest=data['manifest'],
     current_input_manifest_sha256=data['manifest_sha256'],
     current_input_manifest_bytes=data['manifest_bytes'],
     activation_handoff=data['activation'],
     activation_handoff_sha256=data['activation_sha256'],
     activation_handoff_bytes=data['activation_bytes'],
     current_report_expected=expected_pair(R2)['report'],
     current_handoff_expected=expected_pair(R2)['handoff'])
 else:
  require(revision == R2 and RECORD_HISTORY in before and HISTORY in oldtask,
    'R2 review only')
  if stage == 'REVIEW_DELIVERED':
   require(before['status'] == 'INDEPENDENT_REVIEW_READY' and
     before['review_delivery_status'] == 'NOT_DISPATCHED' and
     before['review_execution_status'] == 'NOT_STARTED' and oldtask['status'] == 'READY',
     'Delivered predecessor')
   record['review_delivery_status'] = DELIVERED
  elif stage == 'REVIEW_STARTED':
   require(before['status'] == 'INDEPENDENT_REVIEW_READY' and
     before['review_delivery_status'] == DELIVERED and
     before['review_execution_status'] == 'NOT_STARTED', 'Started predecessor')
   record.update(status='INDEPENDENT_REVIEW_IN_PROGRESS', review_execution_status=STARTED)
   values['status'] = 'IN_PROGRESS'
  else:
   require(before['status'] == 'INDEPENDENT_REVIEW_IN_PROGRESS' and
     before['review_delivery_status'] == DELIVERED and
     before['review_execution_status'] == STARTED and oldtask['status'] == 'IN_PROGRESS',
     'Acceptance predecessor')
   record.update(status='APPROVED_EXACT_HUMAN_ONE_RUN_AWAITING_USER_EXECUTION', required_findings=[],
      review_execution_status=COMPLETED,
      execution_admission='EXACT_HUMAN_ONE_RUN_PM_ACTIVATED_NOT_AGENT_EXECUTION')
   values.update(status='DONE', review_result='ACCEPTED', executable_result=data['independent_executable'], required_findings=[])
   for name in ('report', 'handoff'):
    for suffix in ('', '_sha256', '_bytes'):
     values[name + suffix] = data[name + suffix]
 if stage != 'CORRECTION_STARTED':
  values.update(delivery_status=record['review_delivery_status'],
     execution_status=record['review_execution_status'])
  if stage != 'REVIEW_READY':
   values.update(observed_turn=data['observed_turn'], latest_cursor=data['latest_cursor'],
      dispatch_clock_observed_utc=data['dispatch_clock_utc'])
 return record, values
def main():
 require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and
   not sys.flags.optimize and Path(sys.executable) == PYTHON, 'Approved isolated Python')
 require(len(sys.argv) == 3 and sys.argv[1] in STAGES, 'STAGE and JSON DATA required')
 stage = sys.argv[1]
 data = json_data(sys.argv[2])
 require(isinstance(data, dict) and set(data) <= ALLOWED, 'Fixed DATA whitelist')
 parse = configure_yaml()
 raws = [read(rel, 2097152) for rel in FILES]
 docs = [parse(raw) for raw in raws]
 guard(docs)
 oldtask = task_map(docs[1])[TASK]
 record, values = transition(stage, data, docs[0][KEY], oldtask)
 if record['revision'] == R2:
  for name in ('manifest', 'activation'):
   pinned(record, name, FIXED[name])
 for snapshot in (record.get(RECORD_HISTORY),):
  if snapshot:
   require(snapshot['revision'] == R1 and snapshot['status'] == 'CHANGES_REQUESTED' and
     snapshot['independent_verdict'] == 'CHANGES_REQUESTED' and
     snapshot['independent_executable'] == 'NOT_EXECUTABLE', 'Immutable r1 record')
   for name in ('report', 'handoff'):
    pinned(snapshot, name, expected_pair(R1)[name])
 outputs = []
 newdocs = []
 for index, (rel, raw, doc) in enumerate(zip(FILES, raws, docs)):
  text = raw.decode('utf-8-sig', 'strict')
  text = replace_line(text, KEY, record)
  if index == 0:
   text = replace_line(text, 'current_milestone', 'USER_CLASS_PROBE_' + stage)
  if index == 1 and values:
   text = taskblock(text, oldtask, values)
  newraw = (b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + text.encode('utf-8')
  newdoc = parse(newraw)
  require(set(newdoc) == set(doc), 'Top-level keys changed')
  for key in doc:
   if key not in ({KEY, 'current_milestone'} if index == 0 else
      {KEY, 'tasks'} if index == 1 else {KEY}):
    require(newdoc[key] == doc[key], 'Protected whole record/history: ' + key)
  if index == 1:
   require([t['id'] for t in newdoc['tasks']] == [t['id'] for t in doc['tasks']],
     'Task IDs/order changed')
   for old, new in zip(doc['tasks'], newdoc['tasks']):
    if old['id'] != TASK:
     require(old == new, 'Other task changed: ' + old['id'])
    else:
     expected = copy.deepcopy(old)
     expected.update(values)
     require(new == expected, 'Narrow task replacement mismatch')
     require(new['depends_on'] == old['depends_on'] and
       new[NATIVE_HISTORY] == old[NATIVE_HISTORY], 'Dependency/native history')
     for key in old:
      if key.startswith('historical_'):
       require(new[key] == old[key], 'Source history changed: ' + key)
  if RECORD_HISTORY in doc[KEY]:
   require(newdoc[KEY][RECORD_HISTORY] == doc[KEY][RECORD_HISTORY], 'R1 record changed')
  newdocs.append(newdoc)
  outputs.append(newraw)
 guard(newdocs)
 for rel, raw in IMMUTABLE.items():
  require(read(rel, 65536) == raw, 'Immutable named pin changed')
 for rel, raw in zip(FILES, raws):
  require(read(rel, 2097152) == raw, 'Concurrent state edit before publication')
 for rel, old, new in zip(FILES, raws, outputs):
  require(read(rel, 2097152) == old, 'Concurrent edit; stop, no retry/rollback')
  with (ROOT / rel).open('r+b') as stream:
   opened = os.fstat(stream.fileno())
   current = (ROOT / rel).stat()
   require((opened.st_dev, opened.st_ino) == (current.st_dev, current.st_ino), 'Write identity')
   require(stream.read(2097153) == old, 'Opened state differs')
   stream.seek(0)
   require(stream.write(new) == len(new), 'Short write; parent reconcile')
   stream.truncate()
   stream.flush()
   os.fsync(stream.fileno())
 readback = []
 for rel, new in zip(FILES, outputs):
  raw = read(rel, 2097152)
  require(raw == new, 'Readback mismatch; parent reconcile')
  readback.append(parse(raw))
 require(readback == newdocs, 'Whole document readback mismatch')
 guard(readback)
 for rel, raw in IMMUTABLE.items():
  require(read(rel, 65536) == raw, 'Pin changed during publication')
 print(json.dumps({'result': 'PASS_METADATA_ONLY_READBACK', 'stage': stage,
     'task_ids': 66, 'record': record, 'phases': ['ACCEPTED', 'ACCEPTED', 'IN_PROGRESS'],
     'ac_not_run': 12, 'full_q0': 'NO_GO', 'proof': 'BLOCKED',
     'native_queries': 'NOT_RUN', 'runtime_tests': 'NOT_RUN',
     'old_grant': 'CONSUMED_NO_RESET_NO_RETRY', 'new_reservation': 'NOT_CREATED',
     'commit_push': 'NOT_RUN'}, indent=2))
if __name__ == '__main__':
 main()
