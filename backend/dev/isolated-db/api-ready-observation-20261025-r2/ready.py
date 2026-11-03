"""Two inert boundary corrections; closed observation implementation is reused unchanged."""
import importlib.util
import json
from pathlib import Path

_BASE_PATH = Path('C:/Dev/qa-visual-automation/backend/dev/isolated-db/api-ready-observation-20261025-01/ready.py')
_spec = importlib.util.spec_from_file_location('_diag_observation_preserved', _BASE_PATH)
_base = importlib.util.module_from_spec(_spec)
exec(compile(_BASE_PATH.read_text(encoding='utf8'), str(_BASE_PATH), 'exec'), _base.__dict__)
new_record = _base.new_record
resolve_record = _base.resolve_record
predecessor_safe = _base.predecessor_safe

def _canonical_integer(token):
    # Called by the JSON decoder for INTEGER TOKENS only, never quoted strings.
    if token == '0' or (token and token[0] in '123456789' and all(c in '0123456789' for c in token)):
        return int(token)
    raise ValueError('DIAG_INTEGER_TOKEN')

def _reject_number(token):
    raise ValueError('DIAG_NUMBER_TOKEN')

def _unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError('DIAG_DUPLICATE_KEY')
        out[key] = value
    return out

def _decode(text):
    return json.loads(text, parse_int=_canonical_integer, parse_float=_reject_number,
                      parse_constant=_reject_number, object_pairs_hook=_unique)

def parse_reply(text, cycle):
    try:
        if type(text) is not str or len(text.encode('utf8')) > 4096:
            return resolve_record(None, cycle)
        return resolve_record(_decode(text), cycle)
    except BaseException:
        return resolve_record(None, cycle)

def utf16_length(text):
    """Original .NET String.Length semantics, including non-BMP and lone surrogates."""
    return len(text.encode('utf-16-le', errors='surrogatepass')) // 2

def valid_transport(reply):
    try:
        if type(reply) is not dict or type(reply['record']) is not dict:
            return False
        if type(reply['stdout']) is not str or type(reply['stderr']) is not str:
            return False
        p = reply['record']
        if any(type(p[k]) is not bool for k in ('started','parent_exit_confirmed','streams_drained',
                    'timed_out','output_limit','cleanup_failed','failed')):
            return False
        if any(type(p[k]) is not int or not -(2**31) <= p[k] < 2**31
               for k in ('attempted','native_exit','cancel_requests','stdout_chars_capped','stderr_chars_capped')):
            return False
        out_length, err_length = utf16_length(reply['stdout']), utf16_length(reply['stderr'])
        return (p['attempted'] == 1 and p['started'] and p['parent_exit_confirmed'] and p['streams_drained']
                and not any(p[k] for k in ('failed','timed_out','output_limit','cleanup_failed'))
                and p['cancel_requests'] == 0 and out_length <= 4096 and err_length <= 4096
                and p['stdout_chars_capped'] == out_length and p['stderr_chars_capped'] == err_length)
    except BaseException:
        return False

def resolve_transport(reply, cycle):
    unknown = resolve_record(None, cycle)
    if not valid_transport(reply):
        return unknown
    p = reply['record']
    if p['native_exit'] not in (0,2) or reply['stderr'] != '':
        return unknown
    result = parse_reply(reply['stdout'], cycle)
    if result['child'] is None or p['native_exit'] != (0 if result['accepted'] else 2):
        return unknown
    return result
