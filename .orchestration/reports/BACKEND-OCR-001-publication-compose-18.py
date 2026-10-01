"""Artifact authoring only: treats prospective modules as text, never imports them."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def replace_once(text, old, new):
    assert text.count(old) == 1, old[:120]
    return text.replace(old, new)


w = (ROOT / 'BACKEND-OCR-001-realrunner-wrapper-17.py').read_text(encoding='utf-8')
w = replace_once(w, 'SAFE_CODES =', '''from backend.tools.ocr_publication_session import require_live_session, canonical

_publication = None


def publication():
    return require_live_session(_publication)


def logical(path):
    # Only a logical leaf is passed to the qualified catalog; never a disk scan.
    return Path(path).name


def verify_publication(c, blobs, session):
    raw = blobs['publication.json']
    p = strict_json(raw)
    keys = {'schema_version', 'capability', 'run', 'controller', 'adapter_sha256',
            'bridge_identity', 'ipc_identity', 'qualification_sha256',
            'bootstrap_sha256', 'executor_sha256', 'endpoints', 'anchor'}
    require(type(p) is dict and set(p) == keys and type(p['schema_version']) is int
            and p['schema_version'] == 18 and p['capability'] == 'PROCESS_INTERRUPTION', 'PUBLICATION_CONFIG')
    require(p['run'] == c['nonce'] and type(p['controller']) is str
            and re.fullmatch('[a-zA-Z0-9_-]{1,96}', p['controller']), 'PUBLICATION_IDENTITY')
    for key in ['adapter_sha256', 'qualification_sha256', 'bootstrap_sha256', 'executor_sha256']:
        require(type(p[key]) is str and re.fullmatch('[0-9a-f]{64}', p[key]), 'PUBLICATION_UNKNOWN')
    require(all(type(p[k]) is str and 0 < len(p[k]) <= 512 for k in ['bridge_identity', 'ipc_identity']), 'PUBLICATION_UNKNOWN')
    require(type(p['endpoints']) is list and len(p['endpoints']) == 2, 'PUBLICATION_ENDPOINTS')
    for e in p['endpoints']:
        require(type(e) is dict and set(e) == {'name', 'backend', 'store_identity', 'volume_identity', 'rights_identity'}
                and all(type(v) is str and 0 < len(v) <= 512 for v in e.values()), 'PUBLICATION_ENDPOINTS')
    require({e['backend'] for e in p['endpoints']} == {'windows', 'linux'}
            and len({e['name'] for e in p['endpoints']}) == 2, 'PUBLICATION_ENDPOINTS')
    require(type(p['anchor']) is dict and set(p['anchor']) == {'name', 'sha256'}
            and type(p['anchor']['name']) is str and re.fullmatch('[a-zA-Z0-9_-]{1,96}', p['anchor']['name'])
            and type(p['anchor']['sha256']) is str and re.fullmatch('[0-9a-f]{64}', p['anchor']['sha256']), 'PUBLICATION_ANCHOR')
    paths = {'backend/tools/ocr_publication_' + name + '.py' for name in ['policy', 'io', 'session']}
    entries = [e for e in strict_json(blobs['source-manifest.json']) if e['path'] in paths]
    require(len(entries) == 3 and {e['path'] for e in entries} == paths, 'PUBLICATION_SOURCES')
    require(hashlib.sha256(canonical(sorted(entries, key=lambda e: e['path']))).hexdigest() == p['adapter_sha256'], 'PUBLICATION_ADAPTER')
    binding = {k: p[k] for k in ['run', 'controller', 'adapter_sha256', 'bridge_identity',
                               'ipc_identity', 'qualification_sha256', 'capability']}
    binding['approval_sha256'] = c['approval_sha256']
    require(session.binding == binding, 'PUBLICATION_BINDING')
    require(session.config == p, 'PUBLICATION_CONFIG_BINDING')
    require_live_session(session)  # Launcher bound/qualified config exactly once.
    return p


SAFE_CODES =''')
a, b = w.index('def record('), w.index('def strict_json(')
w = w[:a] + '''def record(path, data):
    return publication().publish(logical(path), data)


''' + w[b:]
a, b = w.index('def read_published('), w.index('def verify_bundle(')
w = w[:a] + '''def read_published(path, limit):
    return publication().consume(logical(path), limit)


''' + w[b:]
w = replace_once(w, "    approval = strict_json(blobs['approval.json'])", "    blobs['publication.json'] = read_bytes(args.publication, 16384)\n    approval = strict_json(blobs['approval.json'])")
w = replace_once(w, "    binding = {k: v for k, v in c.items()", "    expected['publication_config_sha256'] = hashlib.sha256(blobs['publication.json']).hexdigest()\n    binding = {k: v for k, v in c.items()")
a, b = w.index('    # Until a separate Windows'), w.index("    require(bool(os.environ", w.index('    # Until a separate Windows'))
w = w[:a] + "    verify_publication(c, blobs, publication())\n    publication().prepare_store(blobs)\n" + w[b:]
w = replace_once(w, "    require(not root.exists() if not args.watchdog else root.is_dir(), 'FRESH_EVIDENCE')", "    require(root.is_dir(), 'PREPARED_EVIDENCE')  # Positive preparation proof was checked above.")
w = replace_once(w, '    def call(self, argv):', '''    def call(self, argv):
        session = publication()
        try:
            result = self._call(argv)
            if argv[0] in {'create', 'start', 'stop', 'rm'}:
                require(result[0] == 0, 'CONTROL_OUTCOME_UNCERTAIN')
            return result
        except BaseException:
            session.revoke('DOCKER_OUTCOME_UNCERTAIN')
            raise

    def _call(self, argv):''')
w = replace_once(w, '''        child = subprocess.Popen(self.base + argv, stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, env=self.env)''', '''        command = self.base + argv
        def spawn():
            return subprocess.Popen(command, stdout=subprocess.PIPE,
                                    stderr=subprocess.DEVNULL, env=self.env)
        if argv[0] in {'create', 'start', 'stop', 'rm'}:
            # Executor admission is at Popen, after argv/deadline preparation.
            # Exact argv contains the secret VARIABLE name only, never its value.
            child = publication().dispatch('docker_' + argv[0], {'argv': argv}, spawn)
        else:
            child = spawn()''')
a, b = w.index('        # Parent publishes detached'), w.index("        rc, raw = docker.call(['image'", w.index('        # Parent publishes detached'))
w = w[:a] + "        require(publication().owner == (os.getpid(), c['nonce']), 'WATCHDOG_IDENTITY')\n" + w[b:]
w = w.replace('qa-realrunner17-', 'qa-realrunner18-')
w = replace_once(w, "if (evidence / ('phase-' + phase + '.json')).exists() and phase not in deadline.visited:", "if ('phase-' + phase + '.json') in publication().names(prefix='phase-', suffix='.json') and phase not in deadline.visited:")
w = replace_once(w, '    except BaseException as original:\n', "    except BaseException as original:\n        publication_session = _publication\n        publication_session.revoke('WATCHDOG_QUARANTINED')\n")
a = w.index('def main():')
b = w.index("\n\nif __name__ == '__main__':", a)
w = w[:a] + '''def main(live_session=None):
    global _publication
    # Only the separately qualified detached supervisor launcher may inject this
    # owner session. CLI/JSON cannot create it. No disk-resume or fallback launch.
    _publication = require_live_session(live_session)
    parser = argparse.ArgumentParser()
    for name in ['inputs', 'approval', 'architect', 'sources', 'models', 'publication']:
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    c, blobs = verify_bundle(args)
    # Prior store/immutable-control preparation and detached owner attestation
    # replace17's mkdir/write/PID-receipt bootstrap; they remain explicit gates.
    return watchdog(c)
''' + w[b:]
(ROOT / 'BACKEND-OCR-001-publication-wrapper-18.py').write_text(w, encoding='utf-8', newline='\n')

r = (ROOT / 'BACKEND-OCR-001-realrunner-runtime-17.py').read_text(encoding='utf-8')
r = replace_once(r, '''    supervisor stops the entire owned container after bounded teardown/recovery.''', '''    supervisor observes the owned container; after revocation a fresh stop is
    forbidden and cleanup remains UNCONFIRMED without separate exact authority.''')
r = replace_once(r, '_context = None', '''from backend.tools.ocr_publication_session import require_live_session

_publication = None


def install_publication(session):
    global _publication
    require(_publication is None, 'PUBLICATION_REENTRY')
    _publication = require_live_session(session)


def publication():
    # The launcher AND pytest process need their own authenticated proxy to the
    # same host controller; no independently minted Linux mutation authority.
    return require_live_session(_publication)


_context = None''')
a, b = r.index('def durable_json('), r.index('class Journal:')
r = r[:a] + '''def durable_json(path, value):
    # Closed-schema nonsecret values; no filesystem visibility as authority.
    return publication().publish(Path(path).name, value)


def read_published(path, limit):
    return publication().consume(Path(path).name, limit)


''' + r[b:]
r = replace_once(r, "        require(event in allowed, 'JOURNAL_EVENT')", "        require(event in allowed, 'JOURNAL_EVENT')\n        if event == 'QUARANTINED':\n            publication().revoke('DATABASE_QUARANTINED')  # Latch before best-effort record.")
r = replace_once(r, '            self.poisoned = True', "            self.poisoned = True\n            publication().revoke('DB_OPERATION_UNCERTAIN')")
r = replace_once(r, '    def sql(self, statement, params=None, fetch=False):', '    def sql(self, statement, params=None, fetch=False, mutation=None):')
r = replace_once(r, "        require(remain > 0, 'DB_CALL_EXPIRED')", "        require(not self.poisoned and remain > 0, 'DB_CALL_EXPIRED')\n        publication()")
r = replace_once(r, '            cursor.execute(statement, params)', '''            def execute():
                require(not self.poisoned and time.monotonic() < self.until, 'DB_CALL_EXPIRED')
                cursor.execute(statement, params)
            if mutation is None:
                execute()  # Only fixed read/control SELECTs reach this branch.
            else:
                operation, identity = mutation
                publication().dispatch(operation, identity, execute)''')
r = replace_once(r, "            self.sql('CREATE DATABASE \"' + name + '\" ENCODING \\'UTF8\\' TEMPLATE template0')", "            identity = {'name': name, 'nonce': self.config['nonce'], 'server': self.config['db_server_id'], 'role': self.config['db_role']}\n            self.sql('CREATE DATABASE \"' + name + '\" ENCODING \\'UTF8\\' TEMPLATE template0', mutation=('db_create', identity))")
r = replace_once(r, "            self.sql('COMMENT ON DATABASE \"' + name + '\" IS \\'' + self.config['nonce'] + \"'\")", "            self.sql('COMMENT ON DATABASE \"' + name + '\" IS \\'' + self.config['nonce'] + \"'\", mutation=('db_comment', identity))")
r = replace_once(r, "            self.sql('ALTER DATABASE \"' + owned['name'] + '\" ALLOW_CONNECTIONS false')", "            self.sql('ALTER DATABASE \"' + owned['name'] + '\" ALLOW_CONNECTIONS false', mutation=('db_fence', owned))")
r = replace_once(r, "            self.sql('DROP DATABASE \"' + owned['name'] + '\" WITH (FORCE)')", "            self.sql('DROP DATABASE \"' + owned['name'] + '\" WITH (FORCE)', mutation=('db_drop', owned))")
r = replace_once(r, 'def preflight():\n', 'def preflight():\n    session = publication()\n')
r = replace_once(r, '    config = parse_inputs(raw)', '''    config = parse_inputs(raw)
    blobs = {'inputs.json': raw}
    for name, key, limit in [('approval', 'approval_sha256', 16384),
                             ('source-manifest', 'source_manifest_sha256', 262144)]:
        blob = bounded_read('/control/' + name + '.json', limit)
        require(hashlib.sha256(blob).hexdigest() == config[key], 'PUBLICATION_DOCUMENT')
        blobs[name + '.json'] = blob
    blobs['publication.json'] = bounded_read('/control/publication.json', 16384)
    approval = strict_json(blobs['approval.json'])
    require(approval.get('publication_config_sha256') == hashlib.sha256(blobs['publication.json']).hexdigest(), 'PUBLICATION_APPROVAL')
    from backend.tools.ocr_qualification_wrapper import verify_publication
    verify_publication(config, blobs, session)
    # Binding also verifies Linux endpoint enrollment through the existing host
    # controller after container start. This never bootstraps a second owner.
''')
r = replace_once(r, 'len(manifest) == 120', 'len(manifest) == 123')
r = replace_once(r, "                     'backend/tools/ocr_qualification_wrapper.py']:", "                     'backend/tools/ocr_qualification_wrapper.py', 'backend/tools/ocr_publication_policy.py',\n                     'backend/tools/ocr_publication_io.py', 'backend/tools/ocr_publication_session.py']:")
r = replace_once(r, "        durable_json('/evidence/phase-expired.json', {'status': 'PHASE_EXPIRED'})", "        publication().revoke('PHASE_EXPIRED')\n        durable_json('/evidence/phase-expired.json', {'status': 'PHASE_EXPIRED'})")
r = replace_once(r, "        migrate(engine)", "        publication().dispatch('db_migrate', owned, lambda: migrate(engine))")
r = replace_once(r, "    confirmed_files = list(Path('/evidence').glob('db-*-CREATE_CONFIRMED.json'))", "    confirmed_files = publication().names(prefix='db-', suffix='-CREATE_CONFIRMED.json')")
r = replace_once(r, "    cleanup_files = list(Path('/evidence').glob('db-*-DROPPED.json'))", "    cleanup_files = publication().names(prefix='db-', suffix='-DROPPED.json')")
r = replace_once(r, "not list(Path('/evidence').glob('db-*-QUARANTINED.json'))\n             and not Path('/evidence/lease-release-unresolved.json').exists()\n             and not Path('/evidence/phase-expired.json').exists()", "not publication().names(prefix='db-', suffix='-QUARANTINED.json')\n             and 'lease-release-unresolved.json' not in publication().names()\n             and 'phase-expired.json' not in publication().names()")
(ROOT / 'BACKEND-OCR-001-publication-runtime-18.py').write_text(r, encoding='utf-8', newline='\n')
print('Authored two UNAPPLIED successors from frozen17 text; no module import or test.')
