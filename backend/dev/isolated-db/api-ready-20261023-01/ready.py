"""Owned readiness integration. Import is inert; run() requires separate PM activation."""
import asyncio
import contextlib
import importlib
import io
import json
import logging
import os
from pathlib import Path
import re
import socket
import sys
import threading
import warnings

ROOT = Path('C:/Dev/qa-visual-automation')
SOURCE = ROOT / 'backend/dev/isolated-db/api-ready-20261023-01'
STORAGE = ROOT / 'storage/prototype-api-ready-20261023-01'
HEAD = '0004_phase3_ocr_verification'
DB_RUN = 'c85d2ff4075a401a99823b6cd657459e'
ENV_KEYS = ('POSTGRES_DB','POSTGRES_USER','POSTGRES_PASSWORD','DATABASE_HOST','DATABASE_PORT','STORAGE_ROOT')
OPTIONS = '-c default_transaction_read_only=on -c statement_timeout=2000 -c lock_timeout=1000 -c idle_in_transaction_session_timeout=5000 -c timezone=UTC -c search_path=pg_catalog,public'
IDENTITY_QUERY = ("SELECT current_database(), current_user, inet_server_port(), "
    "current_setting('transaction_read_only') = 'on', "
    "current_setting('default_transaction_read_only') = 'on', "
    "current_setting('statement_timeout') = '2s', current_setting('lock_timeout') = '1s', "
    "(SELECT array_agg(version_num ORDER BY version_num) FROM public.alembic_version)")
BOOL_KEYS = ('config_confirmed','engine_target_confirmed','repository_head_confirmed','socket_bound',
    'lifespan_started','startup_confirmed','identity_confirmed','readonly_confirmed','password_used','head_confirmed',
    'response_received','status_ok','body_ok','request_id_ok','client_closed','lifespan_stopped','server_returned',
    'transports_closed','listener_closed','loop_idle','connection_checked_in','connection_closed','engine_disposed',
    'storage_absent_before','storage_absent_after','startup_timed_out','request_timed_out','shutdown_timed_out',
    'forced_cancel','cleanup_failed','failure')
COUNTS = ('request_attempts','accepted_ready_calls','http_scopes_seen','rejected_scopes','connect_attempts',
    'physical_connections','identity_queries','sa_statements')

def new_record(cycle, mode='REAL'):
    if re.fullmatch('[0-9a-f]{32}', cycle) is None or mode not in ('REAL','SYNTHETIC'):
        raise ValueError('BAD_RECORD_ID')
    r = dict(protocol_version=1, cycle=cycle, db_run=DB_RUN, mode=mode, stage='ENV',
        target='ISOLATED_5434', endpoint='LOOPBACK_READY_8003', expected_head=HEAD)
    r.update({key:False for key in BOOL_KEYS})
    r.update({key:0 for key in COUNTS})
    return r

def validate_values(values):
    fixed = dict(POSTGRES_DB='qa_visual_proto_isolated', POSTGRES_USER='qa_visual',
        DATABASE_HOST='127.0.0.1', DATABASE_PORT='5434', STORAGE_ROOT=str(STORAGE).replace('\\','/'))
    return (type(values) is dict and set(values) == set(ENV_KEYS)
        and all(type(values[k]) is str and values[k] == v for k,v in fixed.items())
        and type(values.get('POSTGRES_PASSWORD')) is str
        and re.fullmatch('[A-Za-z0-9_-]{43}',values['POSTGRES_PASSWORD']) is not None)

def decision(r, cycle, mode='REAL'):
    safe = dict(accepted=False, health_observation='UNKNOWN', lifecycle_complete=False)
    expected = set(new_record(cycle,mode))
    if type(r) is not dict or set(r) != expected:
        return safe
    if (type(r['protocol_version']) is not int or r['protocol_version'] != 1 or r['cycle'] != cycle
        or r['mode'] != mode or r['db_run'] != DB_RUN or r['target'] != 'ISOLATED_5434'
        or r['endpoint'] != 'LOOPBACK_READY_8003' or r['expected_head'] != HEAD
        or r['stage'] not in ('ENV','RUNTIME','BIND','SETTINGS','IMPORT','STARTUP','REQUEST','SHUTDOWN','COMPLETE')):
        return safe
    if any(type(r[k]) is not bool for k in BOOL_KEYS) or any(type(r[k]) is not int or not 0 <= r[k] <= 64 for k in COUNTS):
        return safe
    response = all(r[k] for k in ('response_received','status_ok','body_ok','request_id_ok'))
    safe['health_observation'] = 'PASS' if response else ('UNKNOWN' if r['request_timed_out'] else ('FAIL' if r['response_received'] else 'NOT_ATTEMPTED'))
    safe['lifecycle_complete'] = (all(r[k] for k in ('client_closed','lifespan_stopped','server_returned','transports_closed',
        'listener_closed','loop_idle','connection_checked_in','connection_closed','engine_disposed'))
        and not any(r[k] for k in ('shutdown_timed_out','forced_cancel','cleanup_failed')))
    safe['accepted'] = (r['stage'] == 'COMPLETE' and all(r[k] for k in BOOL_KEYS[:25])
        and not any(r[k] for k in BOOL_KEYS[25:])
        and tuple(r[k] for k in COUNTS[:7]) == (1,1,1,0,1,1,1) and 2 <= r['sa_statements'] <= 32)
    return safe

class RequestGate:
    def __init__(self, cycle, record, connection_gate):
        self.cycle, self.r, self.db = cycle, record, connection_gate
    def admit(self, method, path, query, tokens):
        self.r['http_scopes_seen'] = min(2,self.r['http_scopes_seen']+1)
        ok = (method == 'GET' and path == '/ready' and query == b''
            and tokens == [self.cycle.encode('ascii')] and self.r['accepted_ready_calls'] == 0)
        if not ok:
            self.r['rejected_scopes'] = min(2,self.r['rejected_scopes']+1);self.r['failure'] = True
            return False
        self.r['accepted_ready_calls'] = 1;self.db.active = True
        return True
    def finished(self):
        self.db.active = False

class ConnectionGate:
    def __init__(self, record):
        self.r = record;self.active = False;self.open_busy = False;self.cursor_busy = False
        self.raw = None;self.managed = False;self.lock = threading.RLock()
    def open(self, connect):
        with self.lock:
            self.r['connect_attempts'] = min(2,self.r['connect_attempts']+1)
            if not self.active or self.r['connect_attempts'] != 1:
                self.r['failure'] = True;raise RuntimeError('CONNECTION_CONTRACT')
            self.open_busy = True
        try:
            self.raw = connect();self.r['physical_connections'] = 1
            return self.raw
        finally:
            self.open_busy = False
    def can_dispose(self):
        return (not self.active and not self.open_busy and not self.cursor_busy
            and (self.raw is None or self.raw.closed is True or self.r['connection_checked_in'] or not self.managed))

def verify_connection(conn, r):
    if (type(conn.info.hostaddr) is not str or conn.info.hostaddr != '127.0.0.1'
        or type(conn.info.port) is not int or conn.info.port != 5434 or conn.pgconn.used_password is not True):
        raise RuntimeError('AUTH_OBSERVATION_REJECTED')
    r['password_used'] = True
    with conn.cursor() as cursor:
        r['identity_queries'] += 1
        cursor.execute(IDENTITY_QUERY)
        row = cursor.fetchone()
    if (type(row) is not tuple or len(row)!=8 or type(row[0]) is not str or type(row[1]) is not str
        or type(row[2]) is not int or any(type(v) is not bool for v in row[3:7])
        or type(row[7]) is not list or any(type(v) is not str for v in row[7])
        or row != ('qa_visual_proto_isolated','qa_visual',5432,True,True,True,True,[HEAD])):
        raise RuntimeError('IDENTITY_OR_HEAD_REJECTED')
    r['identity_confirmed'] = r['readonly_confirmed'] = r['head_confirmed'] = True

def parse_response(header, body):
    if len(header) > 4096 or not 1 <= len(body) <= 256:
        raise ValueError('FRAMING')
    lines = header.split(b'\r\n');fields = {}
    for line in lines[1:]:
        key,value = line.split(b':',1);key=key.lower()
        if key in fields:raise ValueError('DUPLICATE_HEADER')
        fields[key]=value.strip()
    if b'transfer-encoding' in fields or fields.get(b'content-length') != str(len(body)).encode():raise ValueError('FRAMING')
    def unique(pairs):
        obj={}
        for k,v in pairs:
            if k in obj:raise ValueError('DUPLICATE_KEY')
            obj[k]=v
        return obj
    obj=json.loads(body.decode('utf8'),object_pairs_hook=unique)
    return (lines[0] == b'HTTP/1.1 200 OK', obj == {'status':'ready'} and type(obj) is dict
        and fields.get(b'content-type',b'').split(b';')[0] == b'application/json',
        re.fullmatch(rb'[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}',fields.get(b'x-request-id',b'')) is not None)

class Discard(io.TextIOBase):
    def write(self,value):return len(value)
    def flush(self):return None

def plain_path(path):
    if not path.is_relative_to(ROOT):raise ValueError('PATH')
    for p in (path,*path.parents):
        if os.path.lexists(p) and p.lstat().st_file_attributes & 0x400:raise ValueError('REPARSE')

def same_url(url, password):
    return (url.get_backend_name(),url.get_driver_name(),url.host,url.port,url.database,url.username,url.password)==(
        'postgresql','psycopg','127.0.0.1',5434,'qa_visual_proto_isolated','qa_visual',password)

async def observe(app, sock, cycle, r, uvicorn, gate):
    server = task = writer = None
    requests = RequestGate(cycle,r,gate)
    try:
        class ScopedApp:
            async def __call__(self, scope, receive, send):
                if scope['type'] == 'lifespan':
                    async def report(message):
                        if message['type'] == 'lifespan.startup.complete':r['lifespan_started']=True
                        elif message['type'] == 'lifespan.shutdown.complete':r['lifespan_stopped']=True
                        elif message['type'] in ('lifespan.startup.failed','lifespan.shutdown.failed'):r['failure']=True
                        await send(message)
                    return await app(scope,receive,report)
                if scope['type'] != 'http':
                    r['failure']=True;raise RuntimeError('READY_SCOPE')
                tokens=[v for k,v in scope.get('headers',[]) if k == b'x-qa-ready-cycle']
                if not requests.admit(scope.get('method'),scope.get('path'),scope.get('query_string'),tokens):
                    await send({'type':'http.response.start','status':404,'headers':[(b'content-length',b'0')]})
                    return await send({'type':'http.response.body','body':b''})
                try:return await app(scope,receive,send)
                finally:requests.finished()
        r['stage']='STARTUP'
        config=uvicorn.Config(ScopedApp(),host='127.0.0.1',port=8003,loop='asyncio',http='h11',ws='none',
            lifespan='on',interface='asgi3',reload=False,workers=1,factory=False,env_file=None,log_config=None,
            access_log=False,use_colors=False,proxy_headers=False,server_header=False,date_header=False,
            backlog=16,limit_max_requests=1,limit_max_requests_jitter=0,timeout_keep_alive=1,timeout_graceful_shutdown=None)
        server=uvicorn.Server(config);task=asyncio.create_task(server.serve(sockets=[sock]))
        deadline=asyncio.get_running_loop().time()+2
        while not server.started:
            if task.done():raise RuntimeError('STARTUP_ENDED')
            if asyncio.get_running_loop().time() >= deadline:
                r['startup_timed_out']=True;raise RuntimeError('STARTUP_TIMEOUT')
            await asyncio.sleep(0.02)
        if task.done() or not r['lifespan_started']:raise RuntimeError('STARTUP_UNKNOWN')
        r['startup_confirmed']=True;r['stage']='REQUEST';r['request_attempts']=1
        try:
            async with asyncio.timeout(10):
                reader,writer=await asyncio.open_connection('127.0.0.1',8003,limit=4096)
                writer.write(b'GET /ready HTTP/1.1\r\nHost: 127.0.0.1:8003\r\nConnection: close\r\nX-QA-Ready-Cycle: '+cycle.encode('ascii')+b'\r\n\r\n')
                await writer.drain();header=await reader.readuntil(b'\r\n\r\n')
                if len(header)>4096:raise ValueError('HEADER')
                r['response_received']=True
                lengths=[line.split(b':',1)[1].strip() for line in header[:-4].split(b'\r\n')[1:] if line.lower().startswith(b'content-length:')]
                if len(lengths)!=1 or not lengths[0].isdigit() or not 1<=int(lengths[0])<=256:raise ValueError('LENGTH')
                body=await reader.readexactly(int(lengths[0]))
                if await reader.read(1)!=b'':raise ValueError('EXTRA')
                r['status_ok'],r['body_ok'],r['request_id_ok']=parse_response(header[:-4],body)
                if not (r['status_ok'] and r['body_ok'] and r['request_id_ok']):r['failure']=True
        except TimeoutError:
            r['request_timed_out']=True;raise
    except BaseException:r['failure']=True
    finally:
        if writer is not None:
            try:
                writer.close();await asyncio.wait_for(writer.wait_closed(),1);r['client_closed']=True
            except BaseException:r['cleanup_failed']=True
        if server is not None:server.should_exit=True
        if task is not None:
            try:
                await asyncio.wait_for(asyncio.shield(task),4)
                r['server_returned']=not task.cancelled() and task.exception() is None
                r['transports_closed']=(r['server_returned'] and all(not s.is_serving() for s in server.servers)
                    and not server.server_state.connections and not server.server_state.tasks)
            except BaseException:
                r['shutdown_timed_out']=not task.done();r['forced_cancel']=True;r['cleanup_failed']=True
                server.force_exit=True;task.cancel();await asyncio.wait({task},timeout=0.5)
        r['loop_idle']=not any(t is not asyncio.current_task() and not t.done() for t in asyncio.all_tasks())

def run():
    cycle=os.environ.pop('QA_READY_CYCLE','');db_run=os.environ.pop('QA_READY_DB_RUN','');mode=os.environ.pop('QA_READY_MODE','')
    r=new_record(cycle if re.fullmatch('[0-9a-f]{32}',cycle) else '0'*32)
    values={key:os.environ.pop(key,None) for key in ENV_KEYS}
    gate=ConnectionGate(r);sock=db=None;password=None
    logging.disable(logging.CRITICAL);warnings.filterwarnings('ignore')
    with contextlib.redirect_stdout(Discard()),contextlib.redirect_stderr(Discard()):
        try:
            if not validate_values(values) or cycle != r['cycle'] or db_run != DB_RUN or mode != 'REAL':raise ValueError('ENV')
            if any(k.upper().startswith('PG') for k in os.environ) or os.environ.get('PSYCOPG_IMPL')!='binary':raise ValueError('AMBIENT')
            r['stage']='RUNTIME'
            if (sys.version_info[:3]!=(3,12,10) or os.name!='nt' or not sys.flags.isolated or not sys.flags.no_site
                or not sys.dont_write_bytecode or Path(__file__).resolve()!=SOURCE/'ready.py'):raise ValueError('RUNTIME')
            prefix=SOURCE/'UNUSED-BYTECODE-CACHE';plain_path(prefix);plain_path(STORAGE)
            if os.path.lexists(prefix) or os.path.lexists(STORAGE):raise ValueError('PRESERVE')
            r['storage_absent_before']=True;sys.pycache_prefix=str(prefix)
            sys.path[:0]=[str(ROOT),str(ROOT/'.venv/Lib/site-packages')]
            r['stage']='SETTINGS';password=values['POSTGRES_PASSWORD']
            from sqlalchemy import Engine,event
            def connect(dialect,record,args,params):
                if (args or dialect.name!='postgresql' or dialect.driver!='psycopg'
                    or any(params.get(k)!=v for k,v in dict(host='127.0.0.1',port=5434,dbname='qa_visual_proto_isolated',user='qa_visual',password=password).items())):
                    r['failure']=True;raise RuntimeError('CONNECT_TARGET')
                fixed=dict(host='127.0.0.1',hostaddr='127.0.0.1',port=5434,dbname='qa_visual_proto_isolated',user='qa_visual',password=password,
                    connect_timeout=5,client_encoding='utf8',options=OPTIONS,sslmode='disable',gssencmode='disable',channel_binding='disable',passfile=os.devnull,autocommit=True)
                raw=gate.open(lambda:dialect.connect(**fixed))
                try:
                    gate.cursor_busy=True
                    try:verify_connection(raw,r)
                    finally:gate.cursor_busy=False
                    raw.autocommit=False;gate.managed=True
                    return raw
                except BaseException:
                    r['failure']=True
                    try:raw.close();r['connection_closed']=raw.closed is True
                    except BaseException:r['cleanup_failed']=True
                    raise
            event.listen(Engine,'do_connect',connect)
            if 'backend.app.db' in sys.modules or 'backend.app.main' in sys.modules:raise ValueError('PREIMPORTED')
            cfg=importlib.import_module('backend.app.config')
            if Path(cfg.__file__).resolve()!=ROOT/'backend/app/config.py' or cfg.get_settings.cache_info().currsize!=0:raise ValueError('CACHE')
            cfg.Settings.model_config['env_file']=None;cfg.Settings.model_config['secrets_dir']=None
            os.environ.update(values)
            try:settings=cfg.get_settings()
            finally:
                for key in ENV_KEYS:os.environ.pop(key,None)
            if settings.storage_root!=str(STORAGE).replace('\\','/') or not same_url(settings.database_url,password):raise ValueError('SETTINGS')
            r['config_confirmed']=True
            from alembic.script import ScriptDirectory
            if set(ScriptDirectory(str(ROOT/'backend/migrations')).get_heads())!={HEAD}:raise ValueError('REPOSITORY_HEAD')
            r['repository_head_confirmed']=True;r['stage']='IMPORT'
            db=importlib.import_module('backend.app.db')
            if not same_url(db.engine.url,password):raise ValueError('ENGINE')
            checkouts=[0]
            def checkout(raw,record,proxy):
                checkouts[0]+=1;r['connection_checked_in']=False
                if raw is not gate.raw or checkouts[0]!=1:r['failure']=True;raise RuntimeError('CHECKOUT')
            def checkin(raw,record):
                if raw is gate.raw and raw is not None:r['connection_checked_in']=True
            def before(conn,cursor,statement,parameters,context,many):
                r['sa_statements']=min(33,r['sa_statements']+1)
                if (not gate.active or conn.connection.driver_connection is not gate.raw or many or r['sa_statements']>32
                    or not statement.lstrip().upper().startswith(('SELECT ','SHOW '))):
                    r['failure']=True;raise RuntimeError('READONLY_STATEMENT')
                gate.cursor_busy=True
            def after(*args):gate.cursor_busy=False
            def error(*args):gate.cursor_busy=False;r['failure']=True
            event.listen(db.engine,'checkout',checkout);event.listen(db.engine,'checkin',checkin)
            event.listen(db.engine,'before_cursor_execute',before);event.listen(db.engine,'after_cursor_execute',after)
            event.listen(db.engine,'handle_error',error)
            module=importlib.import_module('backend.app.main')
            if module.engine is not db.engine:raise ValueError('APP_ENGINE')
            r['engine_target_confirmed']=True;r['stage']='BIND'
            sock=socket.socket(socket.AF_INET,socket.SOCK_STREAM);sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
            sock.bind(('127.0.0.1',8003));sock.setblocking(False);r['socket_bound']=sock.getsockname()==('127.0.0.1',8003)
            import uvicorn
            asyncio.run(observe(module.app,sock,cycle,r,uvicorn,gate))
            plain_path(STORAGE);r['storage_absent_after']=not os.path.lexists(STORAGE)
        except BaseException:r['failure']=True
        finally:
            # Never equate async cancellation with completion of synchronous DB work.
            if db is not None and gate.can_dispose():
                try:
                    db.engine.dispose();r['engine_disposed']=True
                    if gate.raw is not None:r['connection_closed']=gate.raw.closed is True
                except BaseException:r['cleanup_failed']=True
            elif db is not None:r['cleanup_failed']=True
            if sock is not None:
                try:sock.close();r['listener_closed']=sock.fileno()==-1
                except BaseException:r['cleanup_failed']=True
            values.clear();password=None
    if all(r[k] for k in BOOL_KEYS[:25]) and not any(r[k] for k in BOOL_KEYS[25:]):r['stage']='COMPLETE'
    accepted=decision(r,cycle)['accepted']
    sys.stdout.write(json.dumps(r,separators=(',',':'),ensure_ascii=True));sys.stdout.flush()
    return 0 if accepted else 2

if __name__=='__main__':
    raise SystemExit(run())
