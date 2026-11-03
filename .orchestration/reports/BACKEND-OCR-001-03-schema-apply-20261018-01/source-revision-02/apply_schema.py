"""Runtime ONLY after independent08 review and separate PM exact activation."""
import contextlib
import importlib.util
import io
import json
import logging
import os
from pathlib import Path
import re
import sys
import warnings

ROOT = Path('C:/Dev/qa-visual-automation')
SOURCE = ROOT / 'backend/dev/isolated-db/schema-apply-20261018-01'
VERSIONS = ROOT / 'backend/migrations/versions'
DB_RUN = 'c85d2ff4075a401a99823b6cd657459e'
TARGET = '0004_phase3_ocr_verification'
CHAIN = ('0001_bootstrap', '0002_phase1_domain', '0003_phase2_upload_receipts', TARGET)
FILES = ('0001_bootstrap.py', '0002_phase1_domain_phase1_domain.py',
         '0003_phase2_upload_receipts.py', '0004_phase3_ocr_verification.py')
ENV_KEYS = ('POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD', 'DATABASE_HOST', 'DATABASE_PORT', 'STORAGE_ROOT')
GUARD_FLAGS = ('identity_ok', 'server_profile_ok', 'encoding_ok', 'search_path_ok', 'write_mode_ok', 'timeouts_ok',
    'default_namespaces_ok', 'public_owner_ok', 'plpgsql_ok', 'core_functions_ok', 'create_privileges_ok',
    'version_present', 'relations_present', 'routines_present', 'types_present', 'namespace_extras_present',
    'unexpected_schemas_present', 'extensions_ambiguous', 'languages_ambiguous', 'global_objects_present',
    'normal_oid_objects_present', 'normal_dependencies_present')
VERIFY_FLAGS = ('revision_ok', 'tables_ok', 'relation_kinds_ok', 'functions_ok', 'triggers_ok',
    'key_fks_ok', 'constraints_ok', 'namespaces_ok', 'target_profile_ok')
OPTIONS = ('-c default_transaction_read_only=off -c statement_timeout=5000 -c lock_timeout=1000 '
           '-c idle_in_transaction_session_timeout=5000 -c timezone=UTC -c search_path=public,pg_catalog')


class DiscardText(io.TextIOBase):
    def write(self, text):
        return len(text)

    def flush(self):
        return None


def run():
    nonce = os.environ.pop('QA_APPLY_CHECK', '')
    db_run = os.environ.pop('QA_APPLY_DB_RUN', '')
    values = {key: os.environ.pop(key, None) for key in ENV_KEYS}
    r = dict(protocol_version=1, apply_run=nonce if re.fullmatch('[0-9a-f]{32}', nonce) else 'UNVERIFIED',
        db_run=DB_RUN, target='ISOLATED_5434', revision=TARGET, stage='ENV',
        connect_attempts=0, execute_attempts=0, upgrade_attempts=0, commit_attempts=0, rollback_attempts=0,
        graph_confirmed=False, password_used=False, identity_confirmed=False, transaction_started=False,
        advisory_lock=False, guard_confirmed=False, upgrade_completed=False, verification_passed=False,
        commit_confirmed=False, rollback_confirmed=False, connection_closed=False, close_failed=False,
        contract_violation=False, guard=None, verification=None)
    raw = connection = engine = transaction = None
    phase = 'PREPARE'
    driver_commits = 0
    sink = DiscardText()
    logging.disable(logging.CRITICAL)
    warnings.filterwarnings('ignore')
    with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
        try:
            if not re.fullmatch('[0-9a-f]{32}', nonce) or db_run != DB_RUN:
                raise ValueError()
            fixed = dict(POSTGRES_DB='qa_visual_proto_isolated', POSTGRES_USER='qa_visual',
                DATABASE_HOST='127.0.0.1', DATABASE_PORT='5434',
                STORAGE_ROOT='C:/Dev/qa-visual-automation/storage/prototype-isolated-20261014')
            if any(values[k] != v for k, v in fixed.items()):
                raise ValueError()
            password = values['POSTGRES_PASSWORD']
            if not isinstance(password, str) or not re.fullmatch('[A-Za-z0-9_-]{43}', password):
                raise ValueError()
            if any(k.upper().startswith('PG') for k in os.environ) or os.environ.get('PSYCOPG_IMPL') != 'binary':
                raise ValueError()
            r['stage'] = 'RUNTIME'
            if (sys.version_info[:3] != (3, 12, 10) or not sys.flags.isolated or not sys.flags.no_site
                    or not sys.dont_write_bytecode or Path(__file__).resolve() != SOURCE / 'apply_schema.py'):
                raise ValueError()
            # -B prevents writes; redirect bytecode lookup to an absent owned path.
            # Existing versions/__pycache__ is preserved and never used as revision code.
            cache_prefix = SOURCE / 'UNUSED-BYTECODE-CACHE'
            if cache_prefix.exists():
                raise ValueError()
            sys.pycache_prefix = str(cache_prefix)
            sys.path.insert(0, str(ROOT / '.venv/Lib/site-packages'))
            r['stage'] = 'IMPORT'
            settings_file = ROOT / 'backend/app/config.py'
            spec = importlib.util.spec_from_file_location('_isolated_apply_settings', settings_file)
            if spec is None or spec.loader is None or Path(spec.origin).resolve() != settings_file:
                raise ValueError()
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            import psycopg
            from psycopg.pq import TransactionStatus
            from sqlalchemy import create_engine
            from sqlalchemy.pool import NullPool
            from alembic import command
            from alembic.config import Config
            from alembic.script import ScriptDirectory
            if psycopg.pq.__impl__ != 'binary':
                raise ValueError()
            r['stage'] = 'SETTINGS'
            settings = module.Settings(postgres_db=values['POSTGRES_DB'], postgres_user=values['POSTGRES_USER'],
                postgres_password=password, database_host=values['DATABASE_HOST'], database_port=int(values['DATABASE_PORT']),
                storage_root=values['STORAGE_ROOT'], _env_file=None, _secrets_dir=None)
            url = settings.database_url
            if (url.get_backend_name(), url.get_driver_name(), url.host, url.port, url.database, url.username) != (
                    'postgresql', 'psycopg', '127.0.0.1', 5434, 'qa_visual_proto_isolated', 'qa_visual') or url.password != password:
                raise ValueError()
            cfg = Config(str(SOURCE / 'alembic-isolated.ini'), stdout=sink, output_buffer=sink)
            r['stage'] = 'GRAPH'
            entries = tuple(VERSIONS.iterdir())
            if any(p.stat(follow_symlinks=False).st_file_attributes & 0x400 for p in entries):
                raise ValueError()
            if any(p.is_dir() and p.name != '__pycache__' for p in entries):
                raise ValueError()
            if set(p.name for p in entries if p.is_file()) != set(FILES):
                raise ValueError()
            script = ScriptDirectory.from_config(cfg)
            revisions = tuple(reversed(tuple(script.walk_revisions(base='base', head=TARGET))))
            if script.get_heads() != [TARGET] or script.get_bases() != [CHAIN[0]] or len(revisions) != 4:
                raise ValueError()
            for i, rev in enumerate(revisions):
                if (rev.revision != CHAIN[i] or rev.down_revision != (CHAIN[i - 1] if i else None)
                        or rev.branch_labels or rev.dependencies or Path(rev.path).resolve() != VERSIONS / FILES[i]):
                    raise ValueError()
            r['graph_confirmed'] = True
            guard_sql = (SOURCE / 'fresh-guard.sql').read_text(encoding='utf-8')
            verify_sql = (SOURCE / 'verify.sql').read_text(encoding='utf-8')

            class CountedCursor(psycopg.Cursor):
                def execute(self, query, params=None, *, prepare=None, binary=None):
                    if r['execute_attempts'] >= 512:
                        raise RuntimeError('STATEMENT_BUDGET')
                    r['execute_attempts'] += 1
                    return super().execute(query, params, prepare=prepare, binary=binary)

                def executemany(self, *args, **kwargs):
                    r['contract_violation'] = True
                    raise RuntimeError('NO_BULK_OPERATION')

            class OwnedConnection(psycopg.Connection):
                def commit(self):
                    nonlocal driver_commits
                    if phase != 'COMMIT' or r['commit_attempts'] != 1 or driver_commits != 0:
                        r['contract_violation'] = True
                        raise RuntimeError('NO_EARLY_COMMIT')
                    driver_commits += 1
                    return super().commit()

                def rollback(self):
                    # Dialect startup may rollback BEFORE the owned root transaction.
                    if phase not in ('CONNECT', 'ROLLBACK'):
                        r['contract_violation'] = True
                        raise RuntimeError('NO_UNOWNED_ROLLBACK')
                    return super().rollback()

            def creator():
                nonlocal raw
                if r['connect_attempts'] != 0:
                    raise RuntimeError('NO_SECOND_CONNECTION')
                r['connect_attempts'] = 1
                raw = OwnedConnection.connect(host=url.host, hostaddr='127.0.0.1', port=url.port,
                    dbname=url.database, user=url.username, password=password, connect_timeout=5,
                    client_encoding='utf8', options=OPTIONS, sslmode='disable', gssencmode='disable',
                    channel_binding='disable', passfile=os.devnull, autocommit=False,
                    cursor_factory=CountedCursor, prepare_threshold=None)
                if raw.info.hostaddr != '127.0.0.1' or raw.info.port != 5434 or raw.pgconn.used_password is not True:
                    raise ValueError()
                r['password_used'] = True
                return raw

            r['stage'] = 'CONNECT'
            phase = 'CONNECT'
            # No secret URL; one creator, NullPool, no ping/reconnect/reset fallback.
            engine = create_engine('postgresql+psycopg://', creator=creator, poolclass=NullPool,
                pool_pre_ping=False, pool_reset_on_return=None, echo=False, hide_parameters=True)
            connection = engine.connect()
            if raw is None or raw.closed or raw.broken or raw.info.transaction_status != TransactionStatus.IDLE:
                raise ValueError()
            transaction = connection.begin()
            r['transaction_started'] = True
            phase = 'GUARD'
            r['stage'] = 'GUARD'
            lock = connection.exec_driver_sql('SELECT pg_catalog.pg_try_advisory_xact_lock(1610185434001)').scalar_one()
            if type(lock) is not bool or not lock:
                raise ValueError()
            r['advisory_lock'] = True

            def bool_row(sql, flags):
                result = connection.exec_driver_sql(sql)
                try:
                    if tuple(result.keys()) != flags:
                        raise ValueError()
                    row = result.fetchone()
                    if row is None or len(row) != len(flags) or any(type(v) is not bool for v in row) or result.fetchone() is not None:
                        raise ValueError()
                    return dict(zip(flags, row))
                finally:
                    result.close()

            r['guard'] = bool_row(guard_sql, GUARD_FLAGS)
            if not all(r['guard'][k] for k in GUARD_FLAGS[:11]) or any(r['guard'][k] for k in GUARD_FLAGS[11:]):
                raise ValueError()
            if (raw.info.transaction_status != TransactionStatus.INTRANS or not transaction.is_active
                    or connection.get_transaction() is not transaction):
                raise ValueError()
            r['identity_confirmed'] = True
            r['guard_confirmed'] = True
            token = object()
            connection.info['schema_apply_guard'] = token
            cfg.attributes.update(connection=connection, owned_transaction=transaction, guard_token=token, guard_passed=True)
            r['stage'] = 'UPGRADE'
            phase = 'UPGRADE'
            r['upgrade_attempts'] = 1
            command.upgrade(cfg, '0004_phase3_ocr_verification')
            if connection.get_transaction() is not transaction or not transaction.is_active or r['contract_violation']:
                raise ValueError()
            r['upgrade_completed'] = True
            r['stage'] = 'VERIFY'
            phase = 'VERIFY'
            r['verification'] = bool_row(verify_sql, VERIFY_FLAGS)
            if not all(r['verification'].values()):
                raise ValueError()
            if raw.info.transaction_status != TransactionStatus.INTRANS or not transaction.is_active:
                raise ValueError()
            r['verification_passed'] = True
            r['stage'] = 'COMMIT'
            phase = 'COMMIT'
            # Set BEFORE the root call: exceptions must never look like precommit failure.
            r['commit_attempts'] = 1
            transaction.commit()
            r['commit_confirmed'] = True
            r['stage'] = 'COMPLETE'
        except BaseException:
            if transaction is not None and r['commit_attempts'] == 0:
                phase = 'ROLLBACK'
                r['rollback_attempts'] = 1
                try:
                    rollback_owned = bool(connection.get_transaction() is transaction and transaction.is_active
                        and raw is not None and not raw.closed and not raw.broken
                        and raw.info.transaction_status in (TransactionStatus.INTRANS, TransactionStatus.INERROR))
                    transaction.rollback()
                    r['rollback_confirmed'] = bool(rollback_owned and raw is not None and not raw.closed and not raw.broken
                        and raw.info.transaction_status == TransactionStatus.IDLE and not connection.in_transaction())
                except BaseException:
                    pass
        finally:
            phase = 'CLOSE'
            # After unknown commit invalidate/close, never explicitly rollback or retry it.
            if connection is not None:
                try:
                    if r['commit_attempts'] and not r['commit_confirmed']:
                        connection.invalidate()
                    connection.close()
                except BaseException:
                    r['close_failed'] = True
            if raw is not None:
                try:
                    raw.close()
                    r['connection_closed'] = raw.closed is True
                except BaseException:
                    r['close_failed'] = True
            if engine is not None:
                try:
                    engine.dispose()
                except BaseException:
                    r['close_failed'] = True
            values.clear()
            password = url = settings = raw = connection = transaction = engine = None
    sys.stdout.write(json.dumps(r, separators=(',', ':'), ensure_ascii=True))
    sys.stdout.flush()
    return 0 if (r['commit_confirmed'] and r['verification_passed'] and r['connection_closed']
                 and not r['close_failed'] and not r['contract_violation']) else 2


if __name__ == '__main__':
    raise SystemExit(run())
