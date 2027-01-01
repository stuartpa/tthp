#!/usr/bin/env python3
"""TTHP store helper: offline validation, replay, event and snapshot creation, and page rendering.

Works on a local copy of a TTHP home folder (its Events/ and Snapshots/ subfolders).
Python 3.8+ standard library only. It never reads or writes cloud storage and never
changes an existing file: every new file is created with exclusive-create. Upload what
it prepares with your file tools, then read the uploaded file back to verify it.

Commands:
  init             prepare the bootstrap.initialize event for a new TTHP
  replay           validate and replay every event; print a JSON summary
  create-event     prepare one new event, checked against the current state
  create-snapshot  prepare a snapshot of the current replayed state
  render           print a Markdown view of a page or of one numbered item
  help             show the read-only command vocabulary
  parse            parse a capture prefix without writing an event
"""
import argparse
import copy
import datetime as dt
import hashlib
import json
import pathlib
import re
import sys
import uuid

SCHEMA_VERSION = 1  # state and snapshot files
EVENT_SCHEMA_VERSION = 2  # new events; schema 1 events written by 2.x still replay
VOCABULARY_PATH = pathlib.Path(__file__).resolve().parents[1] / 'references' / 'vocabulary.json'
PREFIX_HANDLERS = {
    'TOM': 'tom.add', 'TL': 'timeline.add', 'HY': 'hygiene.add', 'P': 'priority.add',
    'SL': 'swim_lane.create', 'MEM': 'memory.create', 'IDEA': 'idea.create',
    'READ': 'read.create', 'POD': 'pod.create',
}
CANONICAL = 'sort_keys=true,separators=(comma,colon),ensure_ascii=false'
TARGET = 'tthp'
MASTER_PAGE = 'TTHP'
ITEM_PREFIX = {'priorities': 'P', 'top_of_mind': 'TOM', 'timeline': 'TL', 'hygiene': 'HY'}
ADD_OPS = {'priority.add': 'priorities', 'tom.add': 'top_of_mind',
           'timeline.add': 'timeline', 'hygiene.add': 'hygiene'}
STRIKABLE = ('priorities', 'top_of_mind', 'timeline')
LISTS = ('priorities', 'top_of_mind', 'timeline', 'hygiene', 'swim_lanes', 'poms')
GRADES = ('A', 'B', 'C', 'D', 'E', 'F', '?')
LANE_STATUS = ('active', 'parked', 'done')
READING_STATUS = ('queued', 'in progress', 'done', 'dropped')
# operation family: (state list, ID prefix, statuses with the default first)
COLLECTIONS = {
    'memory': ('memories', 'MEM', ()),
    'idea': ('ideas', 'IDEA', ('open', 'exploring', 'adopted', 'parked', 'dropped')),
    'read': ('reads', 'READ', READING_STATUS),
    'pod': ('pods', 'POD', READING_STATUS),
}
CLOSED_STATUS = ('adopted', 'done', 'dropped')
SECTIONS = (('idea', 'Ideas'), ('read', 'Read'), ('pod', 'Listen/Watch'), ('memory', 'Memories'))
PROTECTED = {'id', 'status', 'completed_on', 'archived_cycle'}
DEFAULT_SETTINGS = {
    'home': 'Documents/TTHP', 'excluded_paths': ['Documents/documents/Copilot/Created'],
    'time_zone': None, 'working_hours': None, 'daily_refresh': None,
    'top_of_mind_limit': 7, 'manager': None, 'key_people': [],
    'handoff_partner': None, 'handoff_partner_time_zone': None, 'handoff_channel': None,
}


class StoreError(Exception):
    """A problem that stops all work: the state cannot be trusted or nothing can be written."""


class Rejected(Exception):
    """A file or event that is skipped; replay carries on without it."""


# ------------------------------------------------------------------ basics

def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def digest(obj):
    return hashlib.sha256(canonical(obj).encode('utf-8')).hexdigest()


def seal(obj):
    """Add a SHA-256 integrity block computed over everything except the block itself."""
    body = {k: v for k, v in obj.items() if k != 'integrity'}
    obj['integrity'] = {'algorithm': 'sha256', 'canonical_json': CANONICAL, 'digest': digest(body)}
    return obj


def verify_seal(obj):
    """True if sealed and intact, False if unsealed; raises Rejected if the content changed."""
    integrity = obj.get('integrity')
    if integrity is None:
        return False
    if not isinstance(integrity, dict) or integrity.get('algorithm') != 'sha256':
        raise Rejected('unsupported integrity block')
    if integrity.get('canonical_json', CANONICAL) != CANONICAL:
        raise Rejected('unsupported canonical JSON form')
    if integrity.get('digest') != digest({k: v for k, v in obj.items() if k != 'integrity'}):
        raise Rejected('integrity check failed (the file changed after it was written)')
    return True


def parse_utc(value):
    if not isinstance(value, str) or not value.endswith('Z'):
        raise ValueError('timestamps must be UTC ISO 8601 ending in Z')
    return dt.datetime.fromisoformat(value[:-1] + '+00:00')


def format_utc(moment):
    return moment.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def utc_now():
    return format_utc(dt.datetime.now(dt.timezone.utc))


def file_stamp(timestamp):
    return parse_utc(timestamp).strftime('%Y%m%dT%H%M%SZ')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def vocabulary():
    return read_json(VOCABULARY_PATH)


def render_vocabulary_section():
    data = vocabulary()
    lines = ['<!-- BEGIN GENERATED VOCABULARY -->']
    entries = data['prefixes'] + data['commands']
    groups = list(dict.fromkeys(entry['group'] for entry in entries))
    for group in groups:
        lines += ['', f'### {group}']
        for entry in entries:
            if entry['group'] == group:
                phrase = entry.get('prefix') or entry['phrase']
                operation = f" Operation: `{entry['operation']}`." if entry.get('operation') else ''
                lines.append(f"- **{phrase}** — {entry['syntax']}; ID: `{entry['id_format']}`."
                             f"{operation} "
                             f"Example: `{entry['example']}`. **{entry['status']}**.")
    lines += ['', '<!-- END GENERATED VOCABULARY -->']
    return '\n'.join(lines)


def render_help(prefix=None):
    data = vocabulary()
    if prefix:
        normalized = prefix.strip().upper().rstrip(':') + ':'
        entry = next((item for item in data['prefixes'] if item['prefix'] == normalized), None)
        if entry is None:
            raise StoreError(f'unknown prefix {prefix!r}; run TTHP help')
        return (f"{entry['prefix']} — {entry['target']} — ID: {entry['id_format']}\n"
                f"Syntax: {entry['syntax']}\nExample: {entry['example']}\n"
                f"Status: {entry['status']}")
    entries = data['prefixes'] + data['commands']
    groups = list(dict.fromkeys(entry['group'] for entry in entries))
    lines = ['TTHP vocabulary (read-only help)']
    for group in groups:
        lines += ['', f'{group}:']
        for entry in entries:
            if entry['group'] == group:
                phrase = entry.get('prefix') or entry['phrase']
                lines.append(f"- {phrase} — {entry['example']} [{entry['status']}]")
    return '\n'.join(lines)


def parse_prefix(text):
    """Parse a capture prefix into an operation and payload without writing an event."""
    data = vocabulary()
    match = re.match(r'^\s*([A-Za-z]+):\s*(.*?)\s*$', text, re.DOTALL)
    if not match:
        raise StoreError('expected a capture prefix; run TTHP help')
    prefix, value = match.group(1).upper(), match.group(2).strip()
    if prefix == 'H':
        raise StoreError('Hygiene uses HY:')
    entry = next((item for item in data['prefixes'] if item['prefix'] == prefix + ':'), None)
    if entry is None:
        raise StoreError(f'unknown prefix {prefix}:; run TTHP help')
    if entry['status'] == 'retired':
        raise StoreError(f"{prefix}: is retired; use MEM: instead")
    operation = PREFIX_HANDLERS.get(prefix)
    if operation != entry.get('operation'):
        raise StoreError(f'{prefix}: is not available; run TTHP help')
    if not value:
        raise StoreError(f'{prefix}: needs a value; syntax: {entry["syntax"]}')
    if prefix in ('TOM', 'IDEA', 'MEM', 'P'):
        payload = {'text': value}
    elif prefix == 'TL':
        fields = value.split('|', 1)
        if len(fields) != 2 or not fields[0].strip() or not fields[1].strip():
            raise StoreError('TL: syntax is TL: <date> | <text>')
        payload = {'date': fields[0].strip(), 'text': fields[1].strip()}
    elif prefix == 'HY':
        fields = value.split('|', 1)
        payload = {'text': fields[0].strip()}
        if not payload['text']:
            raise StoreError('HY: item text is required')
        if len(fields) == 2:
            if not fields[1].strip():
                raise StoreError('HY: cadence after | cannot be empty')
            payload['cadence'] = fields[1].strip()
    elif prefix == 'SL':
        payload = {'title': value}
    else:
        url_match = re.search(r'(https?://\S+)\s*$', value)
        if not url_match:
            raise StoreError(f'{prefix}: syntax is {entry["syntax"]}')
        note = value[:url_match.start()].strip()
        if not note:
            raise StoreError(f'{prefix}: include an owner note before the URL')
        payload = {'text': note, 'title': '?', 'links': [url_match.group(1)]}
    return {'operation': operation, 'payload': payload}


def parse_command(text):
    """Parse help, capture and retired commands without creating or changing an event."""
    if re.match(r'^\s*(?:tthp\s+help(?:\s+([A-Za-z]+):?)?|tthp\s+\?|what\s+can\s+i\s+say\??)\s*$',
                text, re.IGNORECASE):
        match = re.match(r'^\s*tthp\s+help(?:\s+([A-Za-z]+):?)?', text, re.IGNORECASE)
        return {'status': 'help', 'text': render_help(match.group(1) if match else None)}
    if re.match(r'^\s*(?:new\s+pom\b|log\s+pom\d*\b|pom\s*:)', text, re.IGNORECASE):
        return {'status': 'retired', 'message': 'POMs are retired; use MEM: to save a memory.'}
    return parse_prefix(text)


def write_new(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as handle:  # exclusive create: never overwrite
        handle.write(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
    return path


def target_path(output, prefix, timestamp, ident):
    output = pathlib.Path(output)
    if output.is_dir():
        return output / f'{prefix}-{file_stamp(timestamp)}-{ident}.json'
    return output


# ------------------------------------------------------------------ state rules

def number_of(ident, prefix):
    match = re.fullmatch(re.escape(prefix) + r'([1-9][0-9]*)', str(ident))
    return int(match.group(1)) if match else None


def next_number(items, prefix, floor):
    numbers = []
    for item in items:
        number = number_of(item.get('id'), prefix)
        if number is None:
            raise Rejected(f"invalid {prefix} id {item.get('id')!r}")
        numbers.append(number)
    if len(numbers) != len(set(numbers)):
        raise Rejected(f'duplicate {prefix} id')
    return max([0, int(floor or 0)] + numbers) + 1


def next_item_id(items, prefix):
    numbers = [number_of(item.get('id'), prefix) for item in items]
    return prefix + str(max([0] + [n for n in numbers if n]) + 1)


def hygiene_id(ident):
    if isinstance(ident, str) and re.fullmatch(r'H[0-9]+', ident):
        return 'HY' + ident[1:]
    return ident


def normalize_hygiene(state):
    items = state.get('hygiene')
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict) and 'id' in item:
                item['id'] = hygiene_id(item['id'])
    return state


def next_collection_id(state, family):
    """The next MEM, IDEA, READ or POD id; also checks the ids already in that list."""
    key, prefix, _ = COLLECTIONS[family]
    items = state.get(key, [])
    if not isinstance(items, list) or not all(isinstance(x, dict) for x in items):
        raise Rejected(f'{key} must be a list of objects')
    matches = [re.fullmatch(prefix + r'([0-9]{4,})', str(item.get('id'))) for item in items]
    if not all(matches):
        raise Rejected(f'invalid {prefix} id')
    numbers = [int(match.group(1)) for match in matches]
    if len(numbers) != len(set(numbers)):
        raise Rejected(f'duplicate {prefix} id')
    floor = int(state.get(f'highest_allocated_{prefix.lower()}') or 0)
    return f'{prefix}{max([0, floor] + numbers) + 1:04d}'


def recount(state):
    state['next_sl'] = next_number(state['swim_lanes'], 'SL', state.get('highest_allocated_sl', 0))
    state['next_pom'] = next_number(state['poms'], 'POM', state.get('historical_max_pom', 0))


def check_state(state):
    if state.get('schema_version') != SCHEMA_VERSION:
        raise Rejected('state is not schema version 1')
    for key in LISTS:
        if not isinstance(state.get(key), list) or not all(isinstance(x, dict) for x in state[key]):
            raise Rejected(f'state needs a {key} list of objects')
    if not isinstance(state.get('settings'), dict):
        raise Rejected('state needs a settings object')
    for key in ITEM_PREFIX:
        ids = [item.get('id') for item in state[key]]
        if None in ids or len(ids) != len(set(ids)):
            raise Rejected(f'missing or duplicate id in {key}')
    lanes = {lane['id'] for lane in state['swim_lanes']}
    for item in state['priorities'] + state['poms']:
        if item.get('swim_lane_id') and item['swim_lane_id'] not in lanes:
            raise Rejected(f"{item['id']} points to unknown swim lane {item['swim_lane_id']}")
    for family in COLLECTIONS:
        next_collection_id(state, family)
    applied = state.get('applied_event_ids')
    if not isinstance(applied, list) or len(applied) != len(set(applied)):
        raise Rejected('applied_event_ids must be a list without repeats')


def prepare_bootstrap(event):
    state = copy.deepcopy(event['payload'].get('state'))
    if not isinstance(state, dict):
        raise StoreError('the bootstrap event has no state')
    try:
        recount(state)
        state['applied_event_ids'] = [event['event_id']]
        check_state(state)
        normalize_hygiene(state)
        check_state(state)
    except (Rejected, KeyError, TypeError, ValueError) as exc:
        raise StoreError(f'the bootstrap state is invalid: {exc}') from None
    return state


def page_of(item):
    return item.get('page') or MASTER_PAGE


def is_live(item, page):
    return page_of(item) == page and 'archived_cycle' not in item


def page_entry(state, name, create=False):
    for entry in state.get('pages', []):
        if entry.get('name') == name:
            return entry
    if create:
        entry = {'name': name}
        state.setdefault('pages', []).append(entry)
        return entry
    raise Rejected(f'unknown page {name!r}; create it with page.create first')


def page_cycle(state, name):
    if name == MASTER_PAGE:
        return int(state.get('cycle', 1) or 1)
    return int(page_entry(state, name).get('cycle', 1) or 1)


def need_text(payload, key='text'):
    value = payload.get(key)
    if not isinstance(value, str) or not value.strip():
        raise Rejected(f'{key} is required')
    return value.strip()


def find(state, collection, ident):
    items = state.get(collection)
    if not isinstance(items, list):
        raise Rejected(f'unknown collection {collection!r}')
    if collection == 'hygiene':
        ident = hygiene_id(ident)
    hits = [item for item in items if item.get('id') == ident]
    if len(hits) != 1:
        raise Rejected(f'{ident!r} not found in {collection}')
    return hits[0]


def check_refs(state, item):
    if item.get('swim_lane_id'):
        find(state, 'swim_lanes', item['swim_lane_id'])
    if item.get('priority_id'):
        find(state, 'priorities', item['priority_id'])
    for ident in item.get('priority_ids') or []:
        find(state, 'priorities', ident)
    if item.get('page') not in (None, '', MASTER_PAGE):
        page_entry(state, item['page'])


def check_links(state, item):
    check_refs(state, item)
    for ident in item.get('swim_lane_ids') or []:
        find(state, 'swim_lanes', ident)


def need_changes(payload, forbidden):
    changes = payload.get('changes')
    if not isinstance(changes, dict) or not changes:
        raise Rejected('changes must be a non-empty object')
    blocked = sorted(set(changes) & set(forbidden))
    if blocked:
        raise Rejected(f"{', '.join(blocked)} cannot be changed this way")
    return copy.deepcopy(changes)


# ------------------------------------------------------------------ operations

def apply_collection(state, family, action, payload, day):
    """create, update and log for memories, ideas, reads and pods."""
    key, _, statuses = COLLECTIONS[family]
    items = state.setdefault(key, [])
    if action == 'create':
        ident = next_collection_id(state, family)
        wanted = payload.get('id')
        if wanted and wanted != ident:
            raise Rejected(f'{wanted} is no longer the next free number (it is now {ident}); create it again')
        item = {k: copy.deepcopy(v) for k, v in payload.items() if k not in ('id', 'superseded_by')}
        item['id'] = ident
        item['text'] = need_text(payload)
        item.setdefault('created_on', day)
        item.setdefault('links', [])
        item.setdefault('log', [])
        if statuses:
            item.setdefault('status', statuses[0])
            if item['status'] not in statuses:
                raise Rejected(f"{family} status must be one of: {', '.join(statuses)}")
        elif 'status' in item:
            raise Rejected('a memory has no status; it can only be superseded by a newer memory')
        if family in ('read', 'pod'):
            item.setdefault('title', '?')
        if family == 'memory' and item.get('supersedes'):
            old = find(state, key, item['supersedes'])
            if old.get('superseded_by'):
                raise Rejected(f"{old['id']} is already superseded by {old['superseded_by']}")
            old['superseded_by'] = ident
        check_links(state, item)
        items.append(item)
    elif action == 'update':
        item = find(state, key, payload.get('id'))
        forbidden = {'id', 'supersedes', 'superseded_by'} | (set() if statuses else {'status'})
        changes = need_changes(payload, forbidden)
        if 'text' in changes:
            changes['text'] = need_text(changes)
        if 'status' in changes and changes['status'] not in statuses:
            raise Rejected(f"{family} status must be one of: {', '.join(statuses)}")
        item.update(changes)
        check_links(state, item)
    else:
        item = find(state, key, payload.get('id'))
        item.setdefault('log', []).append({'date': payload.get('date') or day, 'text': need_text(payload)})


def apply_operation(state, op, payload, event, notes):
    if not isinstance(payload, dict):
        raise Rejected('payload must be an object')
    day = event['timestamp'][:10]
    schema = event['schema_version']
    family, _, action = str(op).partition('.')

    if family == 'pom' and schema >= 2:
        raise Rejected('POMs are retired in TTHP 3.0: save this as a memory instead '
                       '(MEM, memory.create, with runbook true for a procedure)')

    if family in COLLECTIONS and action in ('create', 'update', 'log'):
        if schema < 2:
            raise Rejected(f'{op} needs schema_version 2')
        apply_collection(state, family, action, payload, day)

    elif op in ADD_OPS:
        collection = ADD_OPS[op]
        item = copy.deepcopy(payload)
        item['text'] = need_text(payload)
        wanted = item.pop('id', None)
        if collection == 'hygiene':
            wanted = hygiene_id(wanted)
        item['id'] = next_item_id(state[collection], ITEM_PREFIX[collection])
        if wanted and wanted != item['id']:
            notes.append(f"{wanted} was already taken, saved as {item['id']}")
        for key in PROTECTED - {'id', 'status'}:
            item.pop(key, None)
        if collection == 'priorities':
            item.setdefault('origin', 'Decision')
            item.setdefault('status', 'open')
        elif collection == 'top_of_mind':
            item.setdefault('status', 'active')
            item.setdefault('captured_on', day)
        elif collection == 'hygiene':
            item.pop('status', None)
            for key in ('cadence', 'grade', 'last_checked'):
                item.setdefault(key, None)
            if item['grade'] not in (None,) + GRADES:
                raise Rejected('grade must be one of A-F or ?')
        if item.get('status') == 'done':
            raise Rejected('new items cannot start as done')
        check_refs(state, item)
        state[collection].append(item)

    elif op == 'note.add':
        note = {'date': payload.get('date') or day, 'text': need_text(payload)}
        if payload.get('page') not in (None, '', MASTER_PAGE):
            page_entry(state, payload['page'])
            note['page'] = payload['page']
        state.setdefault('notes', []).append(note)

    elif op == 'item.strike':
        collection = payload.get('collection')
        if collection == 'hygiene':
            raise Rejected('hygiene items are recurring and are never struck')
        if collection not in STRIKABLE:
            raise Rejected('collection must be priorities, top_of_mind or timeline')
        item = find(state, collection, payload.get('id'))
        if item.get('status') == 'done':
            raise Rejected(f"{item['id']} is already struck")
        item['status'] = 'done'
        item['completed_on'] = payload.get('completed_on') or day

    elif op == 'item.status':
        collection = payload.get('collection')
        if collection not in STRIKABLE:
            raise Rejected('collection must be priorities, top_of_mind or timeline')
        item = find(state, collection, payload.get('id'))
        status = need_text(payload, 'status')
        if status == 'done':
            raise Rejected('use item.strike to mark an item done')
        item['status'] = status
        item.pop('completed_on', None)
        item.pop('archived_cycle', None)
        if status == 'waiting' and payload.get('waiting_on'):
            item['waiting_on'] = payload['waiting_on']
        elif status != 'waiting':
            item.pop('waiting_on', None)

    elif op == 'item.update':
        collection = payload.get('collection')
        if collection not in ITEM_PREFIX:
            raise Rejected('collection must be priorities, top_of_mind, timeline or hygiene')
        item = find(state, collection, payload.get('id'))
        changes = need_changes(payload, PROTECTED)
        if 'text' in changes:
            changes['text'] = need_text(changes)
        if collection == 'hygiene' and 'grade' in changes and changes['grade'] not in (None,) + GRADES:
            raise Rejected('grade must be one of A-F or ?')
        item.update(changes)
        check_refs(state, item)

    elif op == 'hygiene.grade':
        if payload.get('collection', 'hygiene') != 'hygiene':
            raise Rejected('hygiene.grade only applies to hygiene items')
        item = find(state, 'hygiene', payload.get('id'))
        if payload.get('grade') not in GRADES:
            raise Rejected('grade must be one of A, B, C, D, E, F or ?')
        item['grade'] = payload['grade']
        item['last_checked'] = payload.get('last_checked') or day

    elif op == 'priority.reorder':
        page = payload.get('page') or MASTER_PAGE
        ids = payload.get('ids')
        if not isinstance(ids, list) or len(ids) != len(set(ids)):
            raise Rejected('ids must be a list without repeats')
        items = state['priorities']
        slots = [i for i, item in enumerate(items) if is_live(item, page) and item.get('status') != 'done']
        live = {items[i]['id'] for i in slots}
        if set(ids) != live:
            raise Rejected(f'ids must list every open priority on {page} exactly once '
                           f'(missing {sorted(live - set(ids))}, unexpected {sorted(set(ids) - live)})')
        lookup = {item['id']: item for item in items}
        reordered = list(items)
        for slot, ident in zip(slots, ids):
            reordered[slot] = lookup[ident]
        state['priorities'] = reordered

    elif op in ('swim_lane.create', 'pom.create'):
        lane = op == 'swim_lane.create'
        collection, prefix, counter = ('swim_lanes', 'SL', 'next_sl') if lane else ('poms', 'POM', 'next_pom')
        label = str(payload.get('title') or payload.get('name') or '').strip()
        if not label:
            raise Rejected('a title is required')
        ident = prefix + str(state[counter])
        wanted = payload.get('id')
        if wanted and wanted != ident:
            raise Rejected(f'{wanted} is no longer the next free number (it is now {ident}); create it again')
        item = {k: copy.deepcopy(v) for k, v in payload.items() if k not in ('id', 'title', 'name')}
        item['id'] = ident
        if lane:
            item['name'] = label
            item.setdefault('status', 'active')
            if item['status'] not in LANE_STATUS:
                raise Rejected('swim lane status must be active, parked or done')
            item.setdefault('created_on', day)
        else:
            item['title'] = label
            item.setdefault('started_on', day)
            item.setdefault('timebox_minutes', state['settings'].get('pom_timebox_minutes', 25))
        check_refs(state, item)
        state[collection].append(item)

    elif op in ('swim_lane.update', 'pom.update'):
        lane = op == 'swim_lane.update'
        item = find(state, 'swim_lanes' if lane else 'poms', payload.get('id'))
        changes = need_changes(payload, {'id'})
        if lane and 'status' in changes and changes['status'] not in LANE_STATUS:
            raise Rejected('swim lane status must be active, parked or done')
        item.update(changes)
        check_refs(state, item)

    elif op in ('swim_lane.log', 'pom.log'):
        item = find(state, 'swim_lanes' if op == 'swim_lane.log' else 'poms', payload.get('id'))
        item.setdefault('log', []).append({'date': payload.get('date') or day, 'text': need_text(payload)})

    elif op == 'page.create':
        name = need_text(payload, 'name')
        if not name.startswith(MASTER_PAGE + ' '):
            raise Rejected("forum pages are named 'TTHP <forum>'")
        if any(entry.get('name') == name for entry in state.get('pages', [])):
            raise Rejected(f'page {name!r} already exists')
        entry = {'name': name}
        entry.update({k: copy.deepcopy(v) for k, v in payload.items() if k not in ('name', 'cycle')})
        entry.setdefault('cadence', 'adhoc')
        entry['cycle'] = 1
        state.setdefault('pages', []).append(entry)

    elif op == 'page.update':
        name = need_text(payload, 'name')
        changes = need_changes(payload, {'name', 'cycle'})
        page_entry(state, name, create=(name == MASTER_PAGE)).update(changes)

    elif op == 'page.rollover':
        name = payload.get('page') or MASTER_PAGE
        cycle = page_cycle(state, name)
        for collection in STRIKABLE:
            for item in state[collection]:
                if is_live(item, name) and item.get('status') == 'done':
                    item['archived_cycle'] = cycle
        if name == MASTER_PAGE:
            state['cycle'] = cycle + 1
        else:
            page_entry(state, name)['cycle'] = cycle + 1
        record = {'page': name, 'closed_cycle': cycle, 'date': day}
        if payload.get('snapshot_ref'):
            record['snapshot_ref'] = payload['snapshot_ref']
        state.setdefault('rollovers', []).append(record)

    elif op == 'settings.update':
        state['settings'].update(need_changes(payload, set()))

    elif op == 'bootstrap.initialize':
        raise Rejected('a TTHP has exactly one bootstrap; this one is ignored')

    else:
        raise Rejected(f'unknown operation {op!r}')


def apply_event(state, event, notes):
    """Apply one event to a copy of the state; all or nothing."""
    result = copy.deepcopy(state)
    op, payload = event['operation'], event['payload']
    steps = [(op, payload)]
    if op == 'batch':
        parts = payload.get('events')
        if not isinstance(parts, list) or not parts:
            raise Rejected('batch needs a non-empty events list')
        steps = []
        for part in parts:
            if not isinstance(part, dict) or part.get('operation') in (None, 'batch', 'bootstrap.initialize'):
                raise Rejected('each batch step needs an operation (no nested batch or bootstrap)')
            steps.append((part['operation'], part.get('payload', {})))
    for number, (step_op, step_payload) in enumerate(steps, 1):
        try:
            apply_operation(result, step_op, step_payload, event, notes)
            recount(result)
        except Rejected as exc:
            if op == 'batch':
                raise Rejected(f'step {number} ({step_op}): {exc}') from None
            raise
    result['applied_event_ids'].append(event['event_id'])
    check_state(result)
    return result


# ------------------------------------------------------------------ loading and replay

def check_event(event):
    if not isinstance(event, dict) or event.get('schema_version') not in (SCHEMA_VERSION, EVENT_SCHEMA_VERSION):
        raise Rejected('not a schema 1 or 2 event')
    try:
        uuid.UUID(str(event['event_id']))
        parse_utc(event['timestamp'])
    except (KeyError, ValueError) as exc:
        raise Rejected(f'invalid event_id or timestamp ({exc})') from None
    if not isinstance(event.get('operation'), str) or not isinstance(event.get('payload'), dict):
        raise Rejected('an event needs an operation and a payload object')
    if event.get('target', TARGET) != TARGET:
        raise Rejected(f"unknown target {event.get('target')!r}")
    verify_seal(event)


def load_events(root, warnings, skip=(), unread=None, file_names=None, encountered=None, conflicting=None,
                allow_empty=False):
    folder = pathlib.Path(root) / 'Events'
    if not folder.is_dir():
        if allow_empty:
            return []
        raise StoreError(f'there is no Events folder in {root}')
    copies = {}
    for path in sorted(folder.rglob('*.json')):
        name = path.relative_to(root).as_posix()
        if name in skip:
            continue
        try:
            for attempt in range(3):
                try:
                    event = read_json(path)
                    break
                except OSError:
                    if attempt == 2:
                        raise
            if (isinstance(event, dict) and isinstance(event.get('schema_version'), int)
                    and event['schema_version'] > EVENT_SCHEMA_VERSION):
                if unread is not None:
                    unread.append(name)
                warnings.append(f'{name}: unsupported event schema; cannot read')
                continue
            check_event(event)
        except OSError:
            if unread is not None:
                unread.append(name)
            warnings.append(f'{name}: could not be opened after three attempts')
            continue
        except (ValueError, Rejected) as exc:
            warnings.append(f'{name}: skipped, {exc}')
            continue
        copies.setdefault(event['event_id'], []).append(event)
        if encountered is not None:
            encountered.add(event['event_id'])
        if file_names is not None:
            file_names[event['event_id']] = name
    events = []
    for event_id, found in copies.items():
        if any(other != found[0] for other in found[1:]):
            if conflicting is not None:
                conflicting.add(event_id)
            warnings.append(f'event {event_id} is in {len(found)} files with different content; none of them is applied')
            continue
        if len(found) > 1:
            warnings.append(f'event {event_id} is saved in {len(found)} files; it is applied once')
        events.append(found[0])
    events.sort(key=lambda e: (parse_utc(e['timestamp']), e['event_id']))
    return events


def snapshot_paths(root):
    folder = pathlib.Path(root) / 'Snapshots'
    if not folder.is_dir():
        return []
    return sorted(list(folder.rglob('*.json')) + list(folder.rglob('*.md')))


def snapshot_filename_key(root, path):
    match = re.fullmatch(r'tthp-snapshot-(\d{8}T\d{12}Z)-([0-9a-f]+)-'
                         r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\.md',
                         path.name)
    if not match:
        return None
    try:
        timestamp = dt.datetime.strptime(match[1], '%Y%m%dT%H%M%S%fZ').replace(tzinfo=dt.timezone.utc)
        event_id = bytes.fromhex(match[2]).decode('utf-8')
        return timestamp, event_id, path.relative_to(root).as_posix()
    except (ValueError, UnicodeDecodeError):
        return None


def load_snapshots(root, warnings, paths=None):
    found = []
    for path in snapshot_paths(root) if paths is None else paths:
        name = path.relative_to(root).as_posix()
        try:
            for attempt in range(3):
                try:
                    text = path.read_text(encoding='utf-8-sig')
                    break
                except OSError:
                    if attempt == 2:
                        raise
            if path.suffix == '.md':
                openings = list(re.finditer(r'(?m)^```json[ \t]*\r?$', text))
                if not openings:
                    raise Rejected('no fenced JSON snapshot')
                body = text[openings[-1].end():]
                closing = re.search(r'(?m)^```[ \t]*\r?$', body)
                if not closing:
                    raise Rejected('unclosed fenced JSON snapshot')
                snap = json.loads(body[:closing.start()])
            else:
                snap = json.loads(text)
            if not isinstance(snap, dict) or snap.get('schema_version') != SCHEMA_VERSION:
                raise Rejected('not a schema 1 snapshot')
            verify_seal(snap)
            ids = snap.get('included_event_ids')
            if not isinstance(ids, list) or not ids or len(ids) != len(set(ids)) or not isinstance(snap.get('state'), dict):
                raise Rejected('a snapshot needs a state and a non-empty list of unique event ids')
            if 'state_sha256' in snap and snap['state_sha256'] != digest(snap['state']):
                raise Rejected('state checksum does not match')
            parse_utc(snap.get('created_at'))
        except (OSError, ValueError, Rejected, TypeError) as exc:
            warnings.append(f'{name}: skipped, {exc}')
            continue
        found.append((name, snap))
    return found


def replay(root, unread_files=(), missing_files=()):
    """Return (state, info). Raises StoreError only when nothing can be trusted."""
    warnings = []
    unread = list(unread_files) + list(missing_files)
    file_names = {}
    paths = snapshot_paths(root)
    indexed = sorted(((snapshot_filename_key(root, path), path) for path in paths
                      if snapshot_filename_key(root, path) is not None), reverse=True)
    legacy = [path for path in paths if snapshot_filename_key(root, path) is None]
    snapshots = load_snapshots(root, warnings, legacy)
    candidates = []

    def candidate(name, snap):
        manifest = snap.get('event_files')
        try:
            if (not verify_seal(snap) or snap.get('state_sha256') != digest(snap['state'])
                    or not isinstance(manifest, list) or not manifest
                    or not all(isinstance(p, str) and p.startswith('Events/') and
                               '..' not in pathlib.PurePosixPath(p).parts for p in manifest)
                    or len(manifest) != len(set(manifest))):
                return None
            check_state(snap['state'])
            check_state(normalize_hygiene(copy.deepcopy(snap['state'])))
            parse_utc(snap['head_timestamp'])
            return (parse_utc(snap['head_timestamp']), snap['included_event_ids'][-1], name, snap)
        except (KeyError, ValueError, Rejected, TypeError):
            return None

    for name, snap in snapshots:
        item = candidate(name, snap)
        if item:
            candidates.append(item)
    for key, path in indexed:
        if candidates and key <= max(candidates)[:3]:
            break
        loaded = load_snapshots(root, warnings, [path])
        snapshots.extend(loaded)
        if loaded:
            name, snap = loaded[0]
            item = candidate(name, snap)
            if item and item[:3] == key:
                candidates.append(item)
            elif item:
                warnings.append(f'{name}: snapshot filename does not match its head; ignored')
    selected = max(candidates, default=None)
    skip = set(selected[3]['event_files']) if selected else set()
    encountered, conflicting = set(), set()
    events = load_events(root, warnings, skip, unread, file_names, encountered, conflicting,
                         allow_empty=bool(selected))
    if selected:
        head_time, head_id, name, snap = selected
        if (set(snap['included_event_ids']) & (encountered | conflicting)
                or any((parse_utc(e['timestamp']), e['event_id']) <= (head_time, head_id) for e in events)):
            warnings.append(f'{name}: earlier or conflicting events found; replaying full history')
            missing = [p for p in skip if not (pathlib.Path(root) / p).is_file()]
            if missing:
                raise StoreError('full replay required but historical files were not supplied: ' + ', '.join(sorted(missing)))
            events = load_events(root, warnings, unread=unread, file_names=file_names)
            selected = None
    if selected:
        unread = [path for path in unread if path not in skip or path in missing_files]
        state = normalize_hygiene(copy.deepcopy(snap['state']))
        processed = list(snap['included_event_ids'])
        if unread:
            warnings.append('may be incomplete: unread files: ' + ', '.join(sorted(set(unread))))
            events = []
        for event in events:
            notes = []
            try:
                state = apply_event(state, event, notes)
                warnings.extend(f"event {event['event_id']}: {note}" for note in notes)
            except Rejected as exc:
                state.setdefault('rejected_events', []).append(
                    {'event_id': event['event_id'], 'operation': event['operation'], 'reason': str(exc)})
            precondition = event.get('precondition')
            if isinstance(precondition, dict) and precondition.get('head_event_id') not in (None, processed[-1]):
                warnings.append(f"event {event['event_id']} was written without seeing event {processed[-1]} "
                                '(two devices wrote at about the same time)')
            processed.append(event['event_id'])
        info = {'events': processed, 'head_event_id': processed[-1],
                'head_timestamp': events[-1]['timestamp'] if events else snap['head_timestamp'],
                'snapshots_verified': [name], 'snapshots_found': len(paths), 'warnings': warnings,
                'head_event_file': file_names.get(processed[-1], snap.get('head_event_file')),
                'unread_files': sorted(set(unread)), 'event_files': sorted(skip | {
                    p.relative_to(root).as_posix() for p in (pathlib.Path(root) / 'Events').rglob('*.json')})}
        return state, info
    if unread:
        raise StoreError('cannot replay without a verified snapshot; unread files: ' + ', '.join(sorted(set(unread))))
    loaded_names = {name for name, _ in snapshots}
    remaining = [path for _, path in indexed if path.relative_to(root).as_posix() not in loaded_names]
    snapshots.extend(load_snapshots(root, warnings, remaining))
    if not events:
        raise StoreError('Events/ holds no readable events: this TTHP has not been set up')
    boots = [e for e in events if e['operation'] == 'bootstrap.initialize']
    if not boots:
        raise StoreError('Events/ holds events but no bootstrap.initialize: stop and ask the owner')
    boot = boots[0]
    wanted = {snap['included_event_ids'][-1] for _, snap in snapshots}
    state = prepare_bootstrap(boot)
    processed, at = [boot['event_id']], {}
    if boot['event_id'] in wanted:
        at[boot['event_id']] = copy.deepcopy(state)
    boot_key = (parse_utc(boot['timestamp']), boot['event_id'])
    for event in events:
        if event is boot:
            continue
        notes = []
        try:
            if (parse_utc(event['timestamp']), event['event_id']) < boot_key:
                raise Rejected('it is older than the bootstrap')
            state = apply_event(state, event, notes)
            warnings.extend(f"event {event['event_id']}: {note}" for note in notes)
        except Rejected as exc:
            state.setdefault('rejected_events', []).append(
                {'event_id': event['event_id'], 'operation': event['operation'], 'reason': str(exc)})
        precondition = event.get('precondition')
        if isinstance(precondition, dict) and precondition.get('head_event_id') not in (None, processed[-1]):
            warnings.append(f"event {event['event_id']} was written without seeing event {processed[-1]} "
                            '(two devices wrote at about the same time)')
        processed.append(event['event_id'])
        if event['event_id'] in wanted:
            at[event['event_id']] = copy.deepcopy(state)
    position = {event_id: i for i, event_id in enumerate(processed)}
    verified = []
    for name, snap in snapshots:
        ids = snap['included_event_ids']
        missing = [i for i in ids if i not in position]
        if missing:
            warnings.append(f'{name} lists {len(missing)} event(s) that are not in Events/: '
                            'the listing may be incomplete or files were removed')
        elif ids != processed[:len(ids)]:
            warnings.append(f'{name} is out of step with the events and was ignored')
        elif normalize_hygiene(copy.deepcopy(snap['state'])) != at.get(ids[-1]):
            warnings.append(f'{name} does not match the replayed state and was ignored')
        else:
            verified.append(name)
    head = events[-1]
    info = {'events': processed, 'head_event_id': processed[-1], 'head_timestamp': head['timestamp'],
            'snapshots_verified': verified, 'snapshots_found': len(snapshots), 'warnings': warnings,
            'head_event_file': file_names.get(processed[-1]),
            'unread_files': [], 'event_files': sorted(
                p.relative_to(root).as_posix() for p in (pathlib.Path(root) / 'Events').rglob('*.json'))}
    return state, info


def summary(state, info):
    rejected = state.get('rejected_events', [])
    open_priorities = [p for p in state['priorities'] if p.get('status') != 'done' and 'archived_cycle' not in p]
    return {
        'ok': True,
        'events': len(info['events']),
        'applied': len(state['applied_event_ids']),
        'rejected_count': len(rejected),
        'latest_rejected': rejected[-5:],
        'snapshots_found': info['snapshots_found'],
        'snapshots_verified': info['snapshots_verified'],
        'warnings': info['warnings'],
        'unread_files': info['unread_files'],
        'open_priorities': len(open_priorities),
        'top_of_mind': len([t for t in state['top_of_mind'] if t.get('status') != 'done' and 'archived_cycle' not in t]),
        'timeline': len([t for t in state['timeline'] if t.get('status') != 'done' and 'archived_cycle' not in t]),
        'hygiene': len(state['hygiene']),
        'swim_lanes': len(state['swim_lanes']),
        'poms': len(state['poms']),
        **{key: len(state.get(key, [])) for key, _, _ in COLLECTIONS.values()},
        'pages': [MASTER_PAGE] + [p.get('name') for p in state.get('pages', []) if p.get('name') != MASTER_PAGE],
        'cycle': state.get('cycle', 1),
        'next_sl': state['next_sl'],
        **{f'next_{prefix.lower()}': next_collection_id(state, family)
           for family, (_, prefix, _) in COLLECTIONS.items()},
        'head_event_id': info['head_event_id'],
    }


# ------------------------------------------------------------------ writing new files

def new_ids(before, after):
    created = []
    for key in list(ITEM_PREFIX) + ['swim_lanes'] + [key for key, _, _ in COLLECTIONS.values()]:
        old = {item.get('id') for item in before.get(key, [])}
        created += [item['id'] for item in after.get(key, []) if item.get('id') not in old]
    return created


def pin_numbers(state, operation, payload):
    """Record the numbers about to be announced, so a clash is rejected, not renumbered."""
    steps = payload.get('events', []) if operation == 'batch' else [{'operation': operation, 'payload': payload}]
    next_sl = state['next_sl']
    upcoming = {family: next_collection_id(state, family) for family in COLLECTIONS}
    for step in steps:
        if not isinstance(step, dict) or not isinstance(step.get('payload'), dict):
            continue
        family, _, action = str(step.get('operation')).partition('.')
        if step.get('operation') == 'swim_lane.create':
            step['payload'].setdefault('id', f'SL{next_sl}')
            next_sl += 1
        elif family in COLLECTIONS and action == 'create':
            ident = upcoming[family]
            step['payload'].setdefault('id', ident)
            prefix = COLLECTIONS[family][1]
            upcoming[family] = f'{prefix}{int(ident[len(prefix):]) + 1:04d}'


def create_event(root, operation, payload, output, event_id=None, timestamp=None, unread_files=(), missing_files=()):
    if operation == 'bootstrap.initialize':
        raise StoreError('use init to create the bootstrap')
    if not isinstance(payload, dict):
        raise StoreError('the payload must be a JSON object')
    state, info = replay(root, unread_files, missing_files)
    if info['unread_files']:
        raise StoreError('cannot write: read may be incomplete; unread files: ' + ', '.join(info['unread_files']))
    payload = copy.deepcopy(payload)
    pin_numbers(state, operation, payload)
    missing_settings = {key: copy.deepcopy(DEFAULT_SETTINGS[key]) for key in ('home', 'excluded_paths')
                        if key not in state['settings']}
    if missing_settings:
        migration = {'operation': 'settings.update', 'payload': {'changes': missing_settings}}
        if operation != 'batch':
            payload = {'events': [migration, {'operation': operation, 'payload': payload}]}
            operation = 'batch'
        elif isinstance(payload.get('events'), list) and payload['events']:
            payload['events'].insert(0, migration)
    event_id = event_id or str(uuid.uuid4())
    if event_id in info['events']:
        raise StoreError('that event_id is already used')
    moment = parse_utc(timestamp or utc_now())
    newest = parse_utc(info['head_timestamp'])
    if moment <= newest:  # keep history in causal order even if this clock is behind
        moment = newest + dt.timedelta(seconds=1)
    event = {'schema_version': EVENT_SCHEMA_VERSION, 'event_id': event_id, 'timestamp': format_utc(moment),
             'operation': operation, 'target': TARGET, 'payload': payload,
             'precondition': {'head_event_id': info['head_event_id']}}
    seal(event)
    notes = []
    try:
        after = apply_event(state, event, notes)
    except Rejected as exc:
        raise StoreError(f'this change would be rejected: {exc}') from None
    path = write_new(target_path(output, 'tthp-event', event['timestamp'], event_id), event)
    return {'prepared': str(path), 'file_name': path.name, 'event_id': event_id,
            'new_ids': new_ids(state, after), 'notes': notes,
            'latest_snapshot': pathlib.PurePosixPath(info['snapshots_verified'][-1]).name if info['snapshots_verified'] else None,
            'head_event': path.name}


def create_snapshot(root, output, unread_files=(), missing_files=()):
    state, info = replay(root, unread_files, missing_files)
    if info['unread_files']:
        raise StoreError('cannot create snapshot: read may be incomplete; unread files: ' + ', '.join(info['unread_files']))
    snap = {'schema_version': SCHEMA_VERSION, 'snapshot_id': str(uuid.uuid4()), 'created_at': utc_now(),
            'source': 'full replay by tthp_store.py', 'included_event_ids': info['events'],
            'state': state, 'state_sha256': digest(state), 'head_timestamp': info['head_timestamp'],
            'event_files': info['event_files'], 'head_event_file': info['head_event_file']}
    seal(snap)
    if pathlib.Path(output).is_dir():
        stamp = parse_utc(snap['head_timestamp']).strftime('%Y%m%dT%H%M%S%fZ')
        head = info['head_event_id'].encode('utf-8').hex()
        path = pathlib.Path(output) / f"tthp-snapshot-{stamp}-{head}-{snap['snapshot_id']}.md"
    else:
        path = pathlib.Path(output)
        if path.suffix != '.md':
            raise StoreError('snapshot output file must have a .md extension')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as handle:
        handle.write(render_page(state, info) + '\n## Snapshot data\n\n```json\n' +
                     json.dumps(snap, ensure_ascii=False, indent=2) + '\n```\n')
    return {'prepared': str(path), 'file_name': path.name, 'snapshot_id': snap['snapshot_id'],
            'head_event': pathlib.PurePosixPath(info['head_event_file']).name if info['head_event_file'] else None,
            'included_events': len(info['events']), 'warnings': info['warnings']}


def init(root, config, output):
    events = pathlib.Path(root) / 'Events'
    if events.is_dir() and any(events.rglob('*.json')):
        raise StoreError('Events/ already holds events; a TTHP is set up only once')
    if not isinstance(config, dict):
        raise StoreError('the setup file must be a JSON object')
    settings = dict(DEFAULT_SETTINGS)
    settings.update(config.get('settings') or {})
    state = {'schema_version': SCHEMA_VERSION, 'owner': config.get('owner') or '?', 'cycle': 1,
             'priorities': [], 'top_of_mind': [], 'timeline': [], 'hygiene': [],
             'swim_lanes': [], 'poms': [], 'notes': [], 'settings': settings,
             'historical_max_pom': int(config.get('historical_max_pom') or 0),
             'highest_allocated_sl': int(config.get('highest_allocated_sl') or 0)}
    for number, entry in enumerate(config.get('hygiene') or [], 1):
        item = dict(entry) if isinstance(entry, dict) else {'text': str(entry)}
        if not str(item.get('text') or '').strip():
            raise StoreError('every hygiene item needs text')
        item['id'] = f'HY{number}'
        item.setdefault('cadence', None)
        item.setdefault('grade', '?')
        item.setdefault('last_checked', None)
        state['hygiene'].append(item)
    for _, prefix, _ in COLLECTIONS.values():
        floor = f'highest_allocated_{prefix.lower()}'
        if config.get(floor):
            state[floor] = int(config[floor])
    pages = []
    for entry in config.get('forums') or []:
        entry = dict(entry) if isinstance(entry, dict) else {'name': str(entry)}
        name = str(entry.get('name') or '').strip()
        if not name:
            raise StoreError('every forum needs a name')
        entry['name'] = name if name.startswith(MASTER_PAGE + ' ') else f'{MASTER_PAGE} {name}'
        entry.setdefault('cadence', 'adhoc')
        entry['cycle'] = 1
        pages.append(entry)
    if pages:
        state['pages'] = pages
    event = {'schema_version': EVENT_SCHEMA_VERSION, 'event_id': str(uuid.uuid4()), 'timestamp': utc_now(),
             'operation': 'bootstrap.initialize', 'target': TARGET,
             'payload': {'state': state, 'provenance': {'source': 'tthp_store.py init'}}}
    seal(event)
    prepare_bootstrap(event)
    path = write_new(target_path(output, 'tthp-event', event['timestamp'], event['event_id']), event)
    return {'prepared': str(path), 'file_name': path.name, 'event_id': event['event_id']}


# ------------------------------------------------------------------ rendering

WEEKDAYS = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')
CADENCE_DAYS = {'daily': 1, 'weekly': 7, 'fortnightly': 14, 'biweekly': 14, 'monthly': 31, 'quarterly': 92}
ORIGIN = {'tom': 'ToM', 'top of mind': 'ToM', 'tl': 'TL', 'timeline': 'TL', 'hyg': 'Hyg', 'hygiene': 'Hyg',
          'decision': 'Decision'}
PREFIX = {'blocked': 'BLOCKED: ', 'risk': 'RISK: '}


def as_date(value):
    try:
        return dt.date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def day_label(value):
    day = as_date(value)
    return f'{day.isoformat()} {WEEKDAYS[day.weekday()]}' if day else str(value or '?')


def countdown(value, today):
    day = as_date(value)
    if not day:
        return 'T-?'
    days = (day - today).days
    return f'T-{days}' if days >= 0 else f'T+{-days}'


def local_today(settings):
    zone = settings.get('time_zone')
    if zone:
        try:
            from zoneinfo import ZoneInfo
            return dt.datetime.now(ZoneInfo(zone)).date()
        except Exception:  # unknown zone or no zone database: fall back to UTC
            pass
    return dt.datetime.now(dt.timezone.utc).date()


def links_of(item):
    return [str(link) for link in item.get('links') or []]


def line_for(item, extra=()):
    text = f"{item['id']} {item.get('text', '?')}"
    status = item.get('status')
    if status == 'done':
        head = f"~~{text}~~ ✓ {item.get('completed_on', '?')}"
    else:
        prefix = PREFIX.get(status, '')
        if status == 'waiting':
            prefix = f"WAITING on {item['waiting_on']}: " if item.get('waiting_on') else 'WAITING: '
        head = prefix + text
    if item.get('owner'):
        head += f" ({item['owner']})"
    parts = [head] + [part for part in extra if part] + links_of(item)
    return ' · '.join(parts)


def collection_line(item):
    parts = [item['id']]
    if 'title' in item:
        parts[0] += f" {item['title'] or '?'} —"
    parts[0] += f" {item.get('text', '?')}"
    if item.get('status'):
        parts.append(item['status'])
    if item.get('runbook'):
        parts.append('runbook: yes')
    linked = (item.get('priority_ids') or []) + (item.get('swim_lane_ids') or [])
    if linked:
        parts.append(', '.join(linked))
    return '- ' + ' — '.join(parts) + ''.join(f' · {link}' for link in links_of(item))


def render_page(state, info, page=MASTER_PAGE, today=None, poms=False):
    today = today or local_today(state['settings'])
    meta = next((p for p in state.get('pages', []) if p.get('name') == page), None)
    if page != MASTER_PAGE and meta is None:
        raise StoreError(f'unknown page {page!r}')
    meta = meta or {}
    cycle = page_cycle(state, page)
    out = [f'# {page} · cycle {cycle} · {day_label(today.isoformat())}', '']
    if info.get('unread_files'):
        out.extend(['**May be incomplete** — unread files: ' + ', '.join(info['unread_files']), ''])
    target = meta.get('countdown') if isinstance(meta.get('countdown'), dict) else None
    heading = '## Priorities'
    if target and target.get('date'):
        heading += f" ({countdown(target['date'], today)} to {target['date']} {target.get('text', '')})".rstrip()
    out.append(heading.rstrip())
    shown = 0
    for item in state['priorities']:
        if is_live(item, page):
            shown += 1
            origin = ORIGIN.get(str(item.get('origin', '')).lower(), item.get('origin'))
            extra = (f"due {day_label(item['due'])}" if item.get('due') else '', item.get('swim_lane_id'),
                     f'← {origin}' if origin else '')
            out.append(f'{shown}. ' + line_for(item, extra))
    if not shown:
        out.append('- None yet.')
    out += ['', '## Top of Mind']
    items = [t for t in state['top_of_mind'] if is_live(t, page)]
    limit = state['settings'].get('top_of_mind_limit') or 7
    for item in items:
        source = ', '.join(str(x) for x in (item.get('source'), item.get('captured_on')) if x)
        out.append('- ' + line_for(item, (f'_({source})_' if source else '',)))
    if not items:
        out.append('- None yet.')
    open_count = len([t for t in items if t.get('status') != 'done'])
    if open_count > int(limit):
        out.append(f'- ⚠️ {open_count} open items, above the limit of {limit}: demote, merge or strike some.')
    out += ['', '## Timeline']
    items = sorted((t for t in state['timeline'] if is_live(t, page)),
                   key=lambda t: (as_date(t.get('date')) or dt.date.max, t['id']))
    for item in items:
        when = day_label(item.get('date'))
        extra = (countdown(item.get('date'), today) if item.get('status') != 'done' else '',
                 'unconfirmed' if item.get('confirmed') is False else '')
        out.append(f'- {when} — ' + line_for(item, extra))
    if not items:
        out.append('- No dated commitments yet.')
    out += ['', '## Hygiene']
    items = [h for h in state['hygiene'] if page_of(h) == page]
    for item in items:
        flags = []
        last = as_date(item.get('last_checked'))
        days = CADENCE_DAYS.get(str(item.get('cadence') or '').lower())
        if item.get('grade') in (None, '?', 'D', 'E', 'F'):
            flags.append('low or unknown grade')
        if days and (not last or (today - last).days > days):
            flags.append('overdue')
        line = (f"- {item['id']} {item.get('text', '?')} — cadence: {item.get('cadence') or '?'} — "
                f"grade: {item.get('grade') or '?'} — last: {item.get('last_checked') or '?'}")
        out.append(line + (f" ⚠️ {', '.join(flags)}" if flags else ''))
    if not items:
        out.append('- None yet.')
    if page == MASTER_PAGE:
        out += ['', '## Swim Lanes']
        for lane in state['swim_lanes']:
            parts = [f"{lane['id']} {lane.get('name', '?')}", lane.get('status', 'active')]
            if lane.get('next_action'):
                parts.append(f"next: {lane['next_action']}")
            out.append('- ' + ' — '.join(parts) + ''.join(f' · {link}' for link in links_of(lane)))
        if not state['swim_lanes']:
            out.append(f"- None yet. Next: SL{state['next_sl']}.")
        for family, heading in SECTIONS:
            out += ['', f'## {heading}']
            shown = [collection_line(item) for item in state.get(COLLECTIONS[family][0], [])
                     if item.get('status') not in CLOSED_STATUS and not item.get('superseded_by')]
            out += shown or [f'- Nothing open. Next: {next_collection_id(state, family)}.']
    out += ['', '## Notes']
    since = max([r.get('date', '') for r in state.get('rollovers', []) if r.get('page') == page] or [''])
    dated = {}
    for note in state.get('notes', []):
        if isinstance(note, str):
            if page == MASTER_PAGE and not since:
                dated.setdefault('undated', []).append(note)
            continue
        if (note.get('page') or MASTER_PAGE) == page and str(note.get('date', '')) >= since:
            dated.setdefault(str(note.get('date', '?')), []).append(note.get('text', ''))
    if not dated:
        out.append('- None yet.')
    for day in sorted(dated, reverse=True):
        out.append(f'### {day_label(day) if day != "undated" else "Earlier"}')
        out += [f'- {text}' for text in dated[day]]
    if poms:
        out += ['', '## Legacy POMs']
        out += [f"- {p['id']} {p.get('title', '?')} — started {p.get('started_on', '?')}"
                + ''.join(f' · {link}' for link in links_of(p))
                for p in state['poms'] if page == MASTER_PAGE] or ['- None.']
    out += ['', footer(state, info)]
    return '\n'.join(out) + '\n'


def footer(state, info):
    bits = [f"State: {len(info['events'])} events", f"next SL{state['next_sl']}"]
    bits += [f'next {next_collection_id(state, family)}' for family in COLLECTIONS]
    if info['warnings']:
        bits.append(f"⚠️ {len(info['warnings'])} warning(s)")
    if state.get('rejected_events'):
        bits.append(f"{len(state['rejected_events'])} rejected event(s)")
    return '_' + ' · '.join(bits) + '_'


def render_item(state, info, ident):
    prefixes = {'SL': 'swim_lanes', 'POM': 'poms', 'HY': 'hygiene',
                **{prefix: key for key, prefix, _ in COLLECTIONS.values()}}
    ident = hygiene_id(ident)
    collection = next((key for prefix, key in prefixes.items() if ident.startswith(prefix)), None)
    if not collection:
        raise StoreError(f"item views are for {', '.join(prefixes)} ids")
    try:
        item = find(state, collection, ident)
    except Rejected as exc:
        raise StoreError(str(exc)) from None
    label_key = {'swim_lanes': 'name', 'poms': 'title'}.get(collection, 'text')
    out = [f'# {ident} {item.get(label_key) or "?"}', '']
    if info.get('unread_files'):
        out.extend(['**May be incomplete** — unread files: ' + ', '.join(info['unread_files']), ''])
    skip = {'id', label_key, 'log', 'links'}
    for key, value in item.items():
        if key not in skip and value not in (None, '', []):
            if key == 'runbook' and isinstance(value, bool):
                value = 'yes' if value else 'no'
            out.append(f"- **{key.replace('_', ' ')}:** {value}")
    if collection == 'swim_lanes':
        linked = [p['id'] for p in state['priorities'] if p.get('swim_lane_id') == ident]
        poms = [p['id'] for p in state['poms'] if p.get('swim_lane_id') == ident]
        if linked:
            out.append(f"- **priorities:** {', '.join(linked)}")
        if poms:
            out.append(f"- **POMs:** {', '.join(poms)}")
    for link in links_of(item):
        out.append(f'- {link}')
    out += ['', '## Log']
    log = sorted(item.get('log') or [], key=lambda entry: str(entry.get('date', '')), reverse=True)
    out += [f"- {entry.get('date', '?')} {entry.get('text', '')}" for entry in log] or ['- No entries yet.']
    out += ['', footer(state, info)]
    return '\n'.join(out) + '\n'


# ------------------------------------------------------------------ command line

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    cmd = commands.add_parser('init', help='prepare the bootstrap event for a new TTHP')
    cmd.add_argument('--root', required=True, help='local copy of the (empty) home folder')
    cmd.add_argument('--config', required=True, help='setup JSON: owner, settings, hygiene, forums, highest numbers')
    cmd.add_argument('--output', required=True, help='folder (gets the standard file name) or file path')
    cmd = commands.add_parser('replay', help='validate and replay all events')
    cmd.add_argument('--root', required=True)
    cmd.add_argument('--state-out', help='also write the replayed state to this new file')
    cmd.add_argument('--unread', action='append', default=[], help='discovered file that could not be opened; repeat as needed')
    cmd.add_argument('--missing', action='append', default=[], help='manifest file missing from discovery; repeat as needed')
    cmd = commands.add_parser('create-event', help='prepare one new event')
    cmd.add_argument('--root', required=True)
    cmd.add_argument('--operation', required=True)
    cmd.add_argument('--payload', required=True, help='JSON file holding the payload object')
    cmd.add_argument('--output', required=True, help='folder (gets the standard file name) or file path')
    cmd.add_argument('--event-id')
    cmd.add_argument('--timestamp')
    cmd.add_argument('--unread', action='append', default=[])
    cmd.add_argument('--missing', action='append', default=[])
    cmd = commands.add_parser('create-snapshot', help='prepare a snapshot of the replayed state')
    cmd.add_argument('--root', required=True)
    cmd.add_argument('--output', required=True)
    cmd.add_argument('--unread', action='append', default=[])
    cmd.add_argument('--missing', action='append', default=[])
    cmd = commands.add_parser('render', help='print a Markdown view')
    cmd.add_argument('--root', required=True)
    cmd.add_argument('--page', default=MASTER_PAGE, help="'TTHP' or 'TTHP <forum>'")
    cmd.add_argument('--item', help='HY<n>, SL<n>, MEM<nnnn>, IDEA<nnnn>, READ<nnnn>, POD<nnnn> or a legacy POM<n>')
    cmd.add_argument('--poms', action='store_true', help='also list legacy POMs (hidden by default)')
    cmd.add_argument('--today', help='YYYY-MM-DD; defaults to today in the configured time zone')
    cmd.add_argument('--unread', action='append', default=[])
    cmd.add_argument('--missing', action='append', default=[])
    cmd = commands.add_parser('help', aliases=['?', 'what-can-i-say'], help='show the vocabulary (read-only)')
    cmd.add_argument('prefix', nargs='?', help='show details for one capture prefix')
    cmd = commands.add_parser('parse', help='parse a capture prefix without writing an event')
    cmd.add_argument('--text', required=True, help='the complete user utterance')
    args = parser.parse_args(argv)
    root = pathlib.Path(args.root) if hasattr(args, 'root') else None
    try:
        if args.command in ('help', '?', 'what-can-i-say'):
            print(render_help(args.prefix))
            return 0
        if args.command == 'parse':
            result = parse_command(args.text)
        elif args.command == 'init':
            result = init(root, read_json(pathlib.Path(args.config)), args.output)
        elif args.command == 'replay':
            state, info = replay(root, args.unread, args.missing)
            if args.state_out:
                write_new(pathlib.Path(args.state_out), state)
            result = summary(state, info)
        elif args.command == 'create-event':
            result = create_event(root, args.operation, read_json(pathlib.Path(args.payload)), args.output,
                                  args.event_id, args.timestamp, args.unread, args.missing)
        elif args.command == 'create-snapshot':
            result = create_snapshot(root, args.output, args.unread, args.missing)
        else:
            state, info = replay(root, args.unread, args.missing)
            today = as_date(args.today) if args.today else None
            if args.item:
                sys.stdout.write(render_item(state, info, args.item))
            else:
                sys.stdout.write(render_page(state, info, args.page, today, args.poms))
            return 0
    except (StoreError, OSError, ValueError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
