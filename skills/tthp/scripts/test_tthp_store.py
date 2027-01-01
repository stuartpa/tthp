#!/usr/bin/env python3
"""Self-test for tthp_store.py. Run: python3 scripts/test_tthp_store.py"""
import datetime as dt
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tthp_store as store  # noqa: E402


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name) / 'home'
        (self.root / 'Events').mkdir(parents=True)
        (self.root / 'Snapshots').mkdir()
        config = {'owner': 'Alex Example', 'settings': {'time_zone': 'UTC'},
                  'historical_max_pom': 41, 'highest_allocated_sl': 2,
                  'hygiene': [{'text': 'Inbox triage', 'cadence': 'daily'}], 'forums': ['Weekly sync']}
        store.init(self.root, config, self.root / 'Events')
        self.clock = dt.datetime(2030, 1, 7, 8, 0, 0, tzinfo=dt.timezone.utc)

    def event(self, operation, payload):
        self.clock += dt.timedelta(minutes=1)
        return store.create_event(self.root, operation, payload, self.root / 'Events',
                                  timestamp=store.format_utc(self.clock))

    def manual(self, name, operation, payload, minutes, event_id, schema=1):
        moment = self.clock + dt.timedelta(minutes=minutes)
        event = {'schema_version': schema, 'event_id': event_id, 'timestamp': store.format_utc(moment),
                 'operation': operation, 'target': 'tthp', 'payload': payload}
        (self.root / 'Events' / name).write_text(json.dumps(event), encoding='utf-8')
        return event

    def test_bootstrap_counters_and_pages(self):
        state, info = store.replay(self.root)
        self.assertEqual((state['next_sl'], state['next_pom']), (3, 42))
        self.assertEqual(state['settings']['home'], 'Documents/TTHP')
        self.assertEqual(state['settings']['excluded_paths'], ['Documents/documents/Copilot/Created'])
        self.assertEqual(state['hygiene'][0]['id'], 'HY1')
        self.assertEqual(state['pages'][0]['name'], 'TTHP Weekly sync')
        self.assertEqual(info['warnings'], [])

    def test_init_only_once(self):
        with self.assertRaises(store.StoreError):
            store.init(self.root, {'owner': 'Someone'}, self.root / 'Events')

    def test_capture_prioritise_strike_reorder(self):
        self.assertEqual(self.event('tom.add', {'text': 'Budget decision open', 'source': 'owner'})['new_ids'], ['TOM1'])
        for text in ('Write plan', 'Book venue', 'Review draft'):
            self.event('priority.add', {'text': text, 'origin': 'ToM'})
        self.event('priority.reorder', {'ids': ['P3', 'P1', 'P2']})
        self.event('item.strike', {'collection': 'priorities', 'id': 'P1'})
        self.event('priority.reorder', {'ids': ['P2', 'P3']})
        state, _ = store.replay(self.root)
        self.assertEqual([p['id'] for p in state['priorities']], ['P2', 'P1', 'P3'])
        self.assertEqual(state['priorities'][1]['status'], 'done')

    def test_numbers_are_pinned_and_clashes_rejected(self):
        self.assertEqual(self.event('swim_lane.create', {'title': 'Data migration'})['new_ids'], ['SL3'])
        state, _ = store.replay(self.root)
        self.assertEqual(state['next_sl'], 4)
        # a second device announced SL3 too: the late event is rejected, never renumbered
        self.manual('other-device.json', 'swim_lane.create', {'title': 'Other device', 'id': 'SL3'}, 30,
                    '00000000-0000-4000-8000-000000000042')
        state, _ = store.replay(self.root)
        self.assertEqual([lane['id'] for lane in state['swim_lanes']], ['SL3'])
        self.assertIn('no longer the next free number', state['rejected_events'][0]['reason'])

    def test_collections_allocate_four_digit_ids_and_reject_clashes(self):
        for number, (family, (key, prefix, _)) in enumerate(store.COLLECTIONS.items(), 1):
            with self.subTest(prefix):
                first = self.event(f'{family}.create', {'text': 'First'})
                self.assertEqual(first['new_ids'], [f'{prefix}0001'])
                self.assertEqual(self.event(f'{family}.create', {'text': 'Second'})['new_ids'], [f'{prefix}0002'])
                with self.assertRaises(store.StoreError):
                    self.event(f'{family}.create', {'text': 'Stale', 'id': f'{prefix}0001'})
                self.manual(f'{family}.json', f'{family}.create', {'text': 'Other device', 'id': f'{prefix}0002'}, 1,
                            f'00000000-0000-4000-8000-00000000010{number}', schema=2)
                self.clock += dt.timedelta(minutes=2)
                state, info = store.replay(self.root)
                self.assertEqual([item['id'] for item in state[key]], [f'{prefix}0001', f'{prefix}0002'])
                self.assertIn('no longer the next free number', state['rejected_events'][-1]['reason'])
                self.assertEqual(store.summary(state, info)[f'next_{prefix.lower()}'], f'{prefix}0003')
        result = self.event('batch', {'events': [{'operation': 'idea.create', 'payload': {'text': 'A'}},
                                                 {'operation': 'idea.create', 'payload': {'text': 'B'}}]})
        self.assertEqual(result['new_ids'], ['IDEA0003', 'IDEA0004'])

    def test_collection_update_log_status_and_links(self):
        self.event('priority.add', {'text': 'Ship it'})
        self.event('read.create', {'text': 'this paper', 'links': ['https://example.com/p'], 'priority_ids': ['P1']})
        self.event('read.update', {'id': 'READ0001', 'changes': {'status': 'in progress'}})
        self.event('read.log', {'id': 'READ0001', 'text': 'Halfway', 'date': '2030-01-08'})
        self.event('read.log', {'id': 'READ0001', 'text': 'Started', 'date': '2030-01-07'})
        for payload in ({'id': 'READ0001', 'changes': {'status': 'open'}},
                        {'id': 'READ0001', 'changes': {'swim_lane_ids': ['SL99']}}):
            with self.assertRaises(store.StoreError):
                self.event('read.update', payload)
        state, info = store.replay(self.root)
        item = state['reads'][0]
        self.assertEqual((item['title'], item['status'], item['created_on']), ('?', 'in progress', '2030-01-07'))
        view = store.render_item(state, info, 'READ0001')
        self.assertLess(view.index('Halfway'), view.index('Started'))
        self.event('read.update', {'id': 'READ0001', 'changes': {'status': 'done'}})
        state, info = store.replay(self.root)
        self.assertNotIn('this paper', store.render_page(state, info, today=self.clock.date()))

    def test_memory_superseding(self):
        self.event('memory.create', {'text': 'Old procedure', 'runbook': True})
        with self.assertRaises(store.StoreError):
            self.event('memory.create', {'text': 'With status', 'status': 'open'})
        with self.assertRaises(store.StoreError):
            self.event('memory.update', {'id': 'MEM0001', 'changes': {'superseded_by': 'MEM0009'}})
        self.event('memory.create', {'text': 'New procedure', 'supersedes': 'MEM0001'})
        with self.assertRaises(store.StoreError):
            self.event('memory.create', {'text': 'Too late', 'supersedes': 'MEM0001'})
        state, info = store.replay(self.root)
        self.assertEqual(state['memories'][0]['superseded_by'], 'MEM0002')
        view = store.render_page(state, info, today=self.clock.date())
        self.assertNotIn('Old procedure', view)
        self.assertIn('MEM0002 New procedure', view)

    def test_replay_of_2x_history_with_poms(self):
        self.manual('a.json', 'pom.create', {'title': 'Old work', 'id': 'POM42'}, 1,
                    '00000000-0000-4000-8000-000000000001')
        self.manual('b.json', 'pom.log', {'id': 'POM42', 'text': 'Done'}, 2, '00000000-0000-4000-8000-000000000002')
        self.manual('c.json', 'pom.update', {'id': 'POM42', 'changes': {'outcome': 'Fixed'}}, 3,
                    '00000000-0000-4000-8000-000000000003')
        state, info = store.replay(self.root)
        self.assertNotIn('rejected_events', state)
        self.assertEqual(info['warnings'], [])
        self.assertEqual((state['poms'][0]['outcome'], state['next_pom']), ('Fixed', 43))
        for key, _, _ in store.COLLECTIONS.values():
            self.assertNotIn(key, state)  # so snapshots written by 2.x still match
        self.assertNotIn('Old work', store.render_page(state, info, today=self.clock.date()))
        self.assertIn('Old work', store.render_page(state, info, today=self.clock.date(), poms=True))
        self.assertIn('Old work', store.render_item(state, info, 'POM42'))

    def test_new_pom_events_are_rejected(self):
        for operation in ('pom.create', 'pom.update', 'pom.log'):
            with self.assertRaisesRegex(store.StoreError, 'MEM'):
                self.event(operation, {'title': 'New', 'id': 'POM42', 'text': 'x'})
        self.manual('new.json', 'pom.create', {'title': 'By hand'}, 1, '00000000-0000-4000-8000-000000000001',
                    schema=2)
        state, _ = store.replay(self.root)
        self.assertEqual(state['poms'], [])
        self.assertIn('retired', state['rejected_events'][0]['reason'])
        self.assertNotIn('pom_timebox_minutes', state['settings'])

    def test_vocabulary_matches_prefix_handlers_and_skill(self):
        data = store.vocabulary()
        prefix_fields = {'prefix', 'group', 'target', 'id_format', 'operation', 'syntax', 'example', 'status'}
        command_fields = {'phrase', 'group', 'target', 'id_format', 'syntax', 'example', 'status'}
        self.assertTrue(all(prefix_fields <= entry.keys() for entry in data['prefixes']))
        self.assertTrue(all(command_fields <= entry.keys() for entry in data['commands']))
        supported = {entry['prefix'][:-1]: entry['operation'] for entry in data['prefixes']
                     if entry['status'] == 'supported'}
        self.assertEqual(supported, store.PREFIX_HANDLERS)
        skill = (pathlib.Path(__file__).resolve().parents[1] / 'SKILL.md').read_text(encoding='utf-8')
        block = skill.split('<!-- BEGIN GENERATED VOCABULARY -->', 1)[1].split(
            '<!-- END GENERATED VOCABULARY -->', 1)[0].strip()
        self.assertEqual(block, store.render_vocabulary_section().split(
            '<!-- BEGIN GENERATED VOCABULARY -->', 1)[1].split(
                '<!-- END GENERATED VOCABULARY -->', 1)[0].strip())
        self.assertEqual({entry['prefix'] for entry in data['prefixes'] if entry['status'] == 'retired'},
                         {'POM:'})

    def test_every_capture_prefix_parses(self):
        cases = {
            'TOM: Budget, hiring, and reviews': ('tom.add', {'text': 'Budget, hiring, and reviews'}),
            'TL: 2030-01-19 | Release review, if ready': (
                'timeline.add', {'date': '2030-01-19', 'text': 'Release review, if ready'}),
            'HY: Inbox triage, weekly review': ('hygiene.add', {'text': 'Inbox triage, weekly review'}),
            'HY: Inbox triage | weekly': (
                'hygiene.add', {'text': 'Inbox triage', 'cadence': 'weekly'}),
            'P: Finish design, then send it': ('priority.add', {'text': 'Finish design, then send it'}),
            'SL: Data migration, phase 2': ('swim_lane.create', {'title': 'Data migration, phase 2'}),
            'MEM: Session summary, decision and follow-up': (
                'memory.create', {'text': 'Session summary, decision and follow-up'}),
            'IDEA: Abstract Factory for Azure Databases, with provider adapters': (
                'idea.create', {'text': 'Abstract Factory for Azure Databases, with provider adapters'}),
            'READ: this paper https://example.com/paper?q=one,two': (
                'read.create', {'text': 'this paper', 'title': '?', 'links': ['https://example.com/paper?q=one,two']}),
            'POD: watch this podcast https://example.com/episode': (
                'pod.create', {'text': 'watch this podcast', 'title': '?', 'links': ['https://example.com/episode']}),
        }
        for utterance, expected in cases.items():
            with self.subTest(utterance=utterance):
                result = store.parse_prefix(utterance)
                self.assertEqual((result['operation'], result['payload']), expected)

    def test_help_and_parse_are_read_only_and_pom_redirects(self):
        events_before = sorted(path.name for path in (self.root / 'Events').glob('*.json'))
        all_help = io.StringIO()
        with contextlib.redirect_stdout(all_help):
            self.assertEqual(store.main(['help']), 0)
        self.assertIn('TOM:', all_help.getvalue())
        self.assertIn('TL:', all_help.getvalue())
        self.assertIn('HY:', all_help.getvalue())
        self.assertIn('P:', all_help.getvalue())
        self.assertIn('POM:', all_help.getvalue())
        self.assertIn('retired', all_help.getvalue())
        self.assertEqual(store.parse_command('TTHP ?')['status'], 'help')
        self.assertEqual(store.parse_command('what can I say?')['status'], 'help')
        self.assertIn('READ: <title or note> <URL>', store.parse_command('TTHP help READ')['text'])
        for alias in ('?', 'what-can-i-say'):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(store.main([alias]), 0)
        detail = store.render_help('READ')
        self.assertIn('READ0001', detail)
        self.assertIn('READ: <title or note> <URL>', detail)
        self.assertEqual(store.parse_command('POM: old work')['status'], 'retired')
        for utterance in ('new POM Investigate', 'log POM42: done'):
            with self.subTest(utterance=utterance):
                result = store.parse_command(utterance)
                self.assertEqual(result['status'], 'retired')
                self.assertIn('MEM:', result['message'])
        parsed = io.StringIO()
        with contextlib.redirect_stdout(parsed):
            self.assertEqual(store.main(['parse', '--text', 'TOM: no event']), 0)
        self.assertEqual(json.loads(parsed.getvalue())['payload']['text'], 'no event')
        self.assertEqual(sorted(path.name for path in (self.root / 'Events').glob('*.json')), events_before)

    def test_invalid_prefix_syntax_is_rejected(self):
        for utterance in ('TL: missing separator', 'HY: | weekly', 'READ: no url', 'POM: retired'):
            with self.subTest(utterance=utterance):
                with self.assertRaises(store.StoreError):
                    store.parse_prefix(utterance)

    def test_unsealed_manual_event_is_accepted(self):
        self.manual('manual.json', 'tom.add', {'text': 'Written by hand'}, 5, '00000000-0000-4000-8000-000000000001')
        state, info = store.replay(self.root)
        self.assertEqual(state['top_of_mind'][0]['text'], 'Written by hand')
        self.assertEqual(info['warnings'], [])

    def test_tampered_event_is_skipped_with_warning(self):
        path = pathlib.Path(self.event('tom.add', {'text': 'Original'})['prepared'])
        data = json.loads(path.read_text(encoding='utf-8'))
        data['payload']['text'] = 'Changed later'
        path.write_text(json.dumps(data), encoding='utf-8')
        state, info = store.replay(self.root)
        self.assertEqual(state['top_of_mind'], [])
        self.assertTrue(any('integrity check failed' in w for w in info['warnings']))

    def test_unreadable_file_is_skipped(self):
        (self.root / 'Events' / 'broken.json').write_text('{not json', encoding='utf-8')
        _, info = store.replay(self.root)
        self.assertTrue(any('broken.json' in w for w in info['warnings']))

    def test_duplicate_files(self):
        path = pathlib.Path(self.event('tom.add', {'text': 'Once'})['prepared'])
        (self.root / 'Events' / 'copy.json').write_bytes(path.read_bytes())
        state, info = store.replay(self.root)
        self.assertEqual(len(state['top_of_mind']), 1)
        data = json.loads(path.read_text(encoding='utf-8'))
        data['payload']['text'] = 'Different'
        del data['integrity']
        (self.root / 'Events' / 'clash.json').write_text(json.dumps(data), encoding='utf-8')
        state, info = store.replay(self.root)
        self.assertEqual(state['top_of_mind'], [])
        self.assertTrue(any('different content' in w for w in info['warnings']))

    def test_batch_is_all_or_nothing(self):
        good = {'operation': 'tom.add', 'payload': {'text': 'Fine'}}
        bad = {'operation': 'item.strike', 'payload': {'collection': 'hygiene', 'id': 'H1'}}
        with self.assertRaises(store.StoreError):
            self.event('batch', {'events': [good, bad]})
        self.manual('batch.json', 'batch', {'events': [good, bad]}, 5, '00000000-0000-4000-8000-000000000007')
        state, _ = store.replay(self.root)
        self.assertEqual(state['top_of_mind'], [])
        self.assertIn('step 2', state['rejected_events'][0]['reason'])
        result = self.event('batch', {'events': [good, {'operation': 'swim_lane.create', 'payload': {'title': 'A'}},
                                                 {'operation': 'swim_lane.create', 'payload': {'title': 'B'}}]})
        self.assertEqual(result['new_ids'], ['TOM1', 'SL3', 'SL4'])

    def test_hygiene_is_never_struck_but_graded(self):
        with self.assertRaises(store.StoreError):
            self.event('item.strike', {'collection': 'hygiene', 'id': 'H1'})
        self.event('hygiene.grade', {'id': 'H1', 'grade': 'B'})
        state, _ = store.replay(self.root)
        self.assertEqual(state['hygiene'][0]['grade'], 'B')
        self.assertEqual(state['hygiene'][0]['last_checked'], self.clock.date().isoformat())

    def test_legacy_hygiene_replays_and_snapshots_as_hy(self):
        boot_path = next((self.root / 'Events').glob('*.json'))
        boot = json.loads(boot_path.read_text(encoding='utf-8'))
        boot['payload']['state']['hygiene'][0]['id'] = 'H1'
        store.seal(boot)
        boot_path.write_text(json.dumps(boot), encoding='utf-8')
        self.manual('legacy-add.json', 'hygiene.add', {'id': 'H2', 'text': 'Old'}, 1,
                    '00000000-0000-4000-8000-000000000001')
        self.manual('legacy-grade.json', 'hygiene.grade', {'id': 'H2', 'grade': 'A'}, 2,
                    '00000000-0000-4000-8000-000000000002')
        self.clock += dt.timedelta(minutes=2)
        before = {p.name: p.read_bytes() for p in (self.root / 'Events').glob('*.json')}
        state, info = store.replay(self.root)
        self.assertEqual([item['id'] for item in state['hygiene']], ['HY1', 'HY2'])
        self.assertEqual(info['warnings'], [])
        self.assertEqual(state['hygiene'][1]['grade'], 'A')
        self.assertIn('HY2 Old', store.render_page(state, info, today=self.clock.date()))
        self.assertIn('# HY2 Old', store.render_item(state, info, 'H2'))
        self.assertEqual(self.event('hygiene.add', {'text': 'New'})['new_ids'], ['HY3'])
        for ident, grade in [('HY2', 'B'), ('H2', 'C')]:
            self.event('hygiene.grade', {'id': ident, 'grade': grade})
        self.event('item.update', {'collection': 'hygiene', 'id': 'H2', 'changes': {'text': 'Edited'}})
        state, _ = store.replay(self.root)
        self.assertEqual((state['hygiene'][1]['text'], state['hygiene'][1]['grade']), ('Edited', 'C'))
        snap = store.create_snapshot(self.root, self.root / 'Snapshots')
        saved = store.load_snapshots(self.root, [])[0][1]
        self.assertEqual([item['id'] for item in saved['state']['hygiene']], ['HY1', 'HY2', 'HY3'])
        self.assertIn('HY2 Edited', pathlib.Path(snap['prepared']).read_text(encoding='utf-8'))
        self.assertEqual(before, {name: (self.root / 'Events' / name).read_bytes() for name in before})

    def test_old_hygiene_snapshots_are_normalized_after_verification(self):
        state, info = store.replay(self.root)
        state['hygiene'][0]['id'] = 'H1'
        snap = {'schema_version': 1, 'snapshot_id': 'old', 'created_at': store.utc_now(),
                'included_event_ids': info['events'], 'state': state}
        (self.root / 'Snapshots' / 'old.json').write_text(json.dumps(snap), encoding='utf-8')
        state, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], ['Snapshots/old.json'])
        self.assertEqual(state['hygiene'][0]['id'], 'HY1')
        checkpoint = store.create_snapshot(self.root, self.root / 'Snapshots')
        path = pathlib.Path(checkpoint['prepared'])
        text = path.read_text(encoding='utf-8')
        snap = store.load_snapshots(self.root, [])[1][1]
        snap['state']['hygiene'][0]['id'] = 'H1'
        snap['state_sha256'] = store.digest(snap['state'])
        store.seal(snap)
        path.write_text(text[:text.rfind('```json') + len('```json')] + '\n' +
                        json.dumps(snap) + '\n```\n', encoding='utf-8')
        with mock.patch.object(store, 'prepare_bootstrap', side_effect=AssertionError('opened history')):
            state, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], ['Snapshots/' + path.name])
        self.assertEqual(state['hygiene'][0]['id'], 'HY1')
        missing = ['Events/' + next((self.root / 'Events').iterdir()).name]
        state, info = store.replay(self.root, missing_files=missing)
        self.assertEqual(state['hygiene'][0]['id'], 'HY1')
        self.assertEqual(info['unread_files'], missing)
        with self.assertRaisesRegex(store.StoreError, 'cannot write'):
            store.create_event(self.root, 'tom.add', {'text': 'No'}, self.root / 'Events', missing_files=missing)
        self.assertEqual(self.event('hygiene.add', {'text': 'Next'})['new_ids'], ['HY2'])

    def test_legacy_hygiene_numbering_continues_after_gaps(self):
        boot_path = next((self.root / 'Events').glob('*.json'))
        boot = json.loads(boot_path.read_text(encoding='utf-8'))
        boot['payload']['state']['hygiene'][0]['id'] = 'H4'
        store.seal(boot)
        boot_path.write_text(json.dumps(boot), encoding='utf-8')
        self.assertEqual(self.event('hygiene.add', {'text': 'Next'})['new_ids'], ['HY5'])

    def test_h_prefix_redirects_without_capture(self):
        with self.assertRaisesRegex(store.StoreError, 'Hygiene uses HY:'):
            store.parse_command('H: something')

    def test_snapshots(self):
        self.event('tom.add', {'text': 'Before snapshot'})
        snap = store.create_snapshot(self.root, self.root / 'Snapshots')
        _, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], ['Snapshots/' + snap['file_name']])
        path = pathlib.Path(snap['prepared'])
        self.assertEqual(path.suffix, '.md')
        text = path.read_text(encoding='utf-8')
        self.assertIn('Before snapshot', text)
        path.write_text(text.replace('"next_pom": 42', '"next_pom": 1'), encoding='utf-8')
        _, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], [])
        self.assertTrue(any('integrity check failed' in w for w in info['warnings']))

    def test_batch_snapshot_backfills_and_tail_matches_full_replay(self):
        self.assertEqual(list((self.root / 'Snapshots').iterdir()), [])
        self.event('batch', {'events': [
            {'operation': 'tom.add', 'payload': {'text': 'First'}},
            {'operation': 'tom.add', 'payload': {'text': 'Second'}}]})
        expected, expected_info = store.replay(self.root)
        snap = store.create_snapshot(self.root, self.root / 'Snapshots')
        saved = store.load_snapshots(self.root, [])[0][1]
        self.assertTrue(store.verify_seal(saved))
        self.assertEqual(saved['state'], expected)
        self.assertEqual(saved['state_sha256'], store.digest(expected))
        self.assertEqual(saved['event_files'], expected_info['event_files'])
        self.assertEqual(saved['head_timestamp'], expected_info['head_timestamp'])
        self.event('tom.add', {'text': 'Tail'})
        checkpoint_state, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], ['Snapshots/' + snap['file_name']])
        pathlib.Path(snap['prepared']).unlink()
        full_state, _ = store.replay(self.root)
        self.assertEqual(checkpoint_state, full_state)

    def test_snapshot_with_wrong_state_digest_falls_back_to_full_replay(self):
        self.event('tom.add', {'text': 'Valid history'})
        expected, _ = store.replay(self.root)
        snap = store.create_snapshot(self.root, self.root / 'Snapshots')
        path = pathlib.Path(snap['prepared'])
        text = path.read_text(encoding='utf-8')
        saved = store.load_snapshots(self.root, [])[0][1]
        saved['state_sha256'] = '0' * 64
        store.seal(saved)
        path.write_text(text[:text.rfind('```json')] + '```json\n' +
                        json.dumps(saved) + '\n```\n', encoding='utf-8')
        state, info = store.replay(self.root)
        self.assertEqual(state, expected)
        self.assertEqual(info['snapshots_verified'], [])
        self.assertTrue(any('state checksum does not match' in w for w in info['warnings']))

    def test_missing_manifest_file_degrades_and_blocks_writes(self):
        store.create_snapshot(self.root, self.root / 'Snapshots')
        missing = ['Events/' + next((self.root / 'Events').iterdir()).name]
        state, info = store.replay(self.root, missing_files=missing)
        self.assertEqual(state['owner'], 'Alex Example')
        self.assertEqual(info['unread_files'], missing)
        self.assertTrue(any('may be incomplete' in w for w in info['warnings']))
        with self.assertRaisesRegex(store.StoreError, 'cannot write'):
            store.create_event(self.root, 'tom.add', {'text': 'No'}, self.root / 'Events', missing_files=missing)
        with self.assertRaisesRegex(store.StoreError, 'cannot create snapshot'):
            store.create_snapshot(self.root, self.root / 'Snapshots', missing_files=missing)

    def test_newer_event_schema_degrades_to_snapshot_and_blocks_writes(self):
        self.event('tom.add', {'text': 'Covered'})
        store.create_snapshot(self.root, self.root / 'Snapshots')
        self.manual('future.json', 'tom.add', {'text': 'Unknown'}, 1,
                    '00000000-0000-4000-8000-000000000099', schema=3)
        state, info = store.replay(self.root)
        self.assertEqual([item['text'] for item in state['top_of_mind']], ['Covered'])
        self.assertEqual(info['unread_files'], ['Events/future.json'])
        with self.assertRaisesRegex(store.StoreError, 'cannot write'):
            self.event('tom.add', {'text': 'No'})

    def test_legacy_json_snapshot_still_verified_by_full_replay(self):
        state, info = store.replay(self.root)
        snap = {'schema_version': 1, 'snapshot_id': 'old', 'created_at': store.utc_now(),
                'included_event_ids': info['events'], 'state': state}
        store.seal(snap)
        (self.root / 'Snapshots' / 'old.json').write_text(json.dumps(snap), encoding='utf-8')
        _, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], ['Snapshots/old.json'])
        snap['state']['next_pom'] = 1
        store.seal(snap)
        (self.root / 'Snapshots' / 'old.json').write_text(json.dumps(snap), encoding='utf-8')
        _, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], [])
        self.assertTrue(any('does not match' in warning for warning in info['warnings']))

    def test_snapshot_page_can_contain_another_json_fence(self):
        self.event('tom.add', {'text': 'Note\n```json\n{}\n```'})
        snap = store.create_snapshot(self.root, self.root / 'Snapshots')
        state, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], ['Snapshots/' + snap['file_name']])
        self.assertEqual(state['top_of_mind'][0]['text'], 'Note\n```json\n{}\n```')

    def test_snapshot_first_replays_new_schema_events_without_opening_history(self):
        self.manual('old.json', 'pom.create', {'title': 'Legacy'}, 1,
                    '00000000-0000-4000-8000-000000000001')
        self.event('tom.add', {'text': 'Before'})
        snap = store.create_snapshot(self.root, self.root / 'Snapshots')
        self.event('tom.add', {'text': 'After'})
        original_read = store.read_json
        history = set(store.load_snapshots(self.root, [])[0][1]['event_files'])

        def read(path):
            if path.relative_to(self.root).as_posix() in history:
                raise AssertionError('snapshot history was opened')
            return original_read(path)

        with mock.patch.object(store, 'read_json', side_effect=read):
            state, info = store.replay(self.root)
        self.assertEqual([x['text'] for x in state['top_of_mind']], ['Before', 'After'])
        self.assertEqual(state['poms'][0]['title'], 'Legacy')
        self.assertEqual(info['snapshots_verified'], ['Snapshots/' + snap['file_name']])

    def test_conflicting_tail_copies_of_snapshot_id_force_full_replay(self):
        event = self.event('tom.add', {'text': 'Covered'})
        store.create_snapshot(self.root, self.root / 'Snapshots')
        original = json.loads(pathlib.Path(event['prepared']).read_text(encoding='utf-8'))
        for number in (1, 2):
            conflict = dict(original)
            conflict['payload'] = {'text': f'Conflict {number}'}
            store.seal(conflict)
            (self.root / 'Events' / f'conflict-{number}.json').write_text(json.dumps(conflict), encoding='utf-8')
        state, info = store.replay(self.root)
        self.assertTrue(any('replaying full history' in warning for warning in info['warnings']))
        for path in (self.root / 'Snapshots').iterdir():
            path.unlink()
        full_state, _ = store.replay(self.root)
        self.assertEqual(state, full_state)
        self.assertEqual(state['top_of_mind'], [])

    def test_snapshot_only_copy_allows_empty_delta(self):
        import shutil
        self.event('tom.add', {'text': 'Saved'})
        store.create_snapshot(self.root, self.root / 'Snapshots')
        shutil.rmtree(self.root / 'Events')
        state, info = store.replay(self.root)
        self.assertEqual(state['top_of_mind'][0]['text'], 'Saved')
        self.assertEqual(info['unread_files'], [])
        (self.root / 'Events').mkdir()
        self.assertEqual(store.replay(self.root)[0], state)
        shutil.rmtree(self.root / 'Snapshots')
        shutil.rmtree(self.root / 'Events')
        with self.assertRaisesRegex(store.StoreError, 'no Events folder'):
            store.replay(self.root)

    def test_covered_unread_file_does_not_degrade_tail(self):
        covered = self.event('tom.add', {'text': 'Covered'})
        store.create_snapshot(self.root, self.root / 'Snapshots')
        self.event('tom.add', {'text': 'Later'})
        unread = ['Events/' + covered['file_name']]
        state, info = store.replay(self.root, unread)
        self.assertEqual([x['text'] for x in state['top_of_mind']], ['Covered', 'Later'])
        self.assertEqual(info['unread_files'], [])
        store.create_event(self.root, 'tom.add', {'text': 'Writable'}, self.root / 'Events', unread_files=unread)

    def test_legacy_settings_migrate_only_on_accepted_write(self):
        bootstrap_path = next((self.root / 'Events').glob('*.json'))
        bootstrap = json.loads(bootstrap_path.read_text(encoding='utf-8'))
        settings = bootstrap['payload']['state']['settings']
        settings.pop('home')
        settings.pop('excluded_paths')
        store.seal(bootstrap)
        bootstrap_path.write_text(json.dumps(bootstrap), encoding='utf-8')
        original = bootstrap_path.read_bytes()
        state, _ = store.replay(self.root)
        self.assertNotIn('home', state['settings'])
        self.assertNotIn('excluded_paths', state['settings'])
        with self.assertRaises(store.StoreError):
            self.event('item.strike', {'collection': 'hygiene', 'id': 'H1'})
        self.assertEqual(list((self.root / 'Events').glob('*.json')), [bootstrap_path])
        result = self.event('batch', {'events': [
            {'operation': 'settings.update', 'payload': {'changes': {'home': 'My/Home'}}},
            {'operation': 'idea.create', 'payload': {'text': 'Migrated'}}]})
        saved = json.loads(pathlib.Path(result['prepared']).read_text(encoding='utf-8'))
        self.assertEqual(saved['payload']['events'][0]['operation'], 'settings.update')
        self.assertEqual(result['new_ids'], ['IDEA0001'])
        state, _ = store.replay(self.root)
        self.assertEqual(state['settings']['home'], 'My/Home')
        self.assertEqual(state['settings']['excluded_paths'], store.DEFAULT_SETTINGS['excluded_paths'])
        self.assertEqual(bootstrap_path.read_bytes(), original)
        following = self.event('tom.add', {'text': 'Next'})
        next_event = json.loads(pathlib.Path(following['prepared']).read_text(encoding='utf-8'))
        self.assertEqual(next_event['operation'], 'tom.add')

    def test_single_write_migrates_only_missing_setting(self):
        bootstrap_path = next((self.root / 'Events').glob('*.json'))
        bootstrap = json.loads(bootstrap_path.read_text(encoding='utf-8'))
        settings = bootstrap['payload']['state']['settings']
        settings['home'] = 'Existing/Home'
        del settings['excluded_paths']
        store.seal(bootstrap)
        bootstrap_path.write_text(json.dumps(bootstrap), encoding='utf-8')
        result = self.event('idea.create', {'text': 'Single'})
        saved = json.loads(pathlib.Path(result['prepared']).read_text(encoding='utf-8'))
        self.assertEqual(saved['operation'], 'batch')
        self.assertEqual(saved['payload']['events'][0]['payload']['changes'],
                         {'excluded_paths': store.DEFAULT_SETTINGS['excluded_paths']})
        state, _ = store.replay(self.root)
        self.assertEqual(state['settings']['home'], 'Existing/Home')
        self.assertEqual(result['new_ids'], ['IDEA0001'])

    def test_failed_open_degrades_snapshot_and_blocks_writes(self):
        self.event('tom.add', {'text': 'Safe'})
        store.create_snapshot(self.root, self.root / 'Snapshots')
        event = self.event('tom.add', {'text': 'Unread'})
        path = pathlib.Path(event['prepared'])
        original_read = store.read_json

        def read(candidate):
            if candidate == path:
                raise OSError('open failed')
            return original_read(candidate)

        with mock.patch.object(store, 'read_json', side_effect=read) as opening:
            state, info = store.replay(self.root)
            self.assertEqual(opening.call_count, 3)
            self.assertEqual([x['text'] for x in state['top_of_mind']], ['Safe'])
            self.assertIn('May be incomplete', store.render_page(state, info))
            self.assertIn(path.name, store.render_page(state, info))
            with self.assertRaisesRegex(store.StoreError, 'cannot write.*incomplete'):
                self.event('tom.add', {'text': 'Must not write'})
            with self.assertRaisesRegex(store.StoreError, 'cannot create snapshot'):
                store.create_snapshot(self.root, self.root / 'Snapshots')
        with self.assertRaisesRegex(store.StoreError, 'cannot write.*incomplete'):
            store.create_event(self.root, 'tom.add', {'text': 'No'}, self.root / 'Events',
                               unread_files=['Events/cloud-failure.json'])
        state, info = store.replay(self.root)
        self.assertEqual([x['text'] for x in state['top_of_mind']], ['Safe', 'Unread'])
        self.assertEqual(info['unread_files'], [])

    def test_item_view_shows_incomplete_banner(self):
        self.event('idea.create', {'text': 'Saved'})
        store.create_snapshot(self.root, self.root / 'Snapshots')
        state, info = store.replay(self.root, ['Events/unread.json'])
        view = store.render_item(state, info, 'IDEA0001')
        self.assertIn('**May be incomplete**', view)
        self.assertIn('Events/unread.json', view)

    def test_snapshot_filename_and_head_are_reported(self):
        first = self.event('tom.add', {'text': 'First'})
        snap = store.create_snapshot(self.root, self.root / 'Snapshots')
        self.assertEqual(snap['head_event'], first['file_name'])
        second = self.event('tom.add', {'text': 'Second'})
        self.assertEqual(second['latest_snapshot'], snap['file_name'])
        self.assertEqual(second['head_event'], second['file_name'])
        snap2 = store.create_snapshot(self.root, self.root / 'Snapshots')
        self.assertEqual(snap2['head_event'], second['file_name'])

    def test_checkpoint_discovery_is_lazy_and_falls_back(self):
        self.event('tom.add', {'text': 'First'})
        first = pathlib.Path(store.create_snapshot(self.root, self.root / 'Snapshots')['prepared'])
        self.event('tom.add', {'text': 'Second'})
        second = pathlib.Path(store.create_snapshot(self.root, self.root / 'Snapshots')['prepared'])
        self.event('tom.add', {'text': 'Third'})
        third = pathlib.Path(store.create_snapshot(self.root, self.root / 'Snapshots')['prepared'])
        original_read = pathlib.Path.read_text
        opened = []

        def read(path, *args, **kwargs):
            if path.parent == self.root / 'Snapshots':
                opened.append(path)
            return original_read(path, *args, **kwargs)

        with mock.patch.object(pathlib.Path, 'read_text', read):
            state, info = store.replay(self.root)
        self.assertEqual(opened, [third])
        self.assertEqual(info['snapshots_verified'], ['Snapshots/' + third.name])
        self.assertEqual(len(state['top_of_mind']), 3)
        third.write_text('broken', encoding='utf-8')
        opened.clear()
        with mock.patch.object(pathlib.Path, 'read_text', read):
            state, info = store.replay(self.root)
        self.assertEqual(opened, [third, second])
        self.assertNotIn(first, opened)
        self.assertEqual(info['snapshots_verified'], ['Snapshots/' + second.name])
        self.assertEqual(len(state['top_of_mind']), 3)

    def test_custom_legacy_checkpoint_keeps_latest_head_selection(self):
        self.event('tom.add', {'text': 'First'})
        first = pathlib.Path(store.create_snapshot(self.root, self.root / 'Snapshots')['prepared'])
        self.event('tom.add', {'text': 'Second'})
        custom = self.root / 'Snapshots' / 'custom.md'
        store.create_snapshot(self.root, custom)
        state, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], ['Snapshots/custom.md'])
        self.assertEqual(len(state['top_of_mind']), 2)
        self.assertTrue(first.exists())

    def test_out_of_order_event_requires_full_history(self):
        self.event('tom.add', {'text': 'Checkpoint'})
        store.create_snapshot(self.root, self.root / 'Snapshots')
        historical = list((self.root / 'Events').glob('*.json'))
        self.manual('late-discovery.json', 'tom.add', {'text': 'Earlier'}, -5,
                    '00000000-0000-4000-8000-000000000008')
        state, info = store.replay(self.root)
        self.assertTrue(any('replaying full history' in w for w in info['warnings']))
        self.assertEqual([x['text'] for x in state['top_of_mind']], ['Earlier', 'Checkpoint'])
        historical[0].unlink()
        with self.assertRaisesRegex(store.StoreError, 'full replay required.*historical files'):
            store.replay(self.root)

    def test_snapshot_listing_missing_event_warns(self):
        state, info = store.replay(self.root)
        snap = {'schema_version': 1, 'snapshot_id': 'x', 'created_at': '2030-01-07T09:00:00Z',
                'included_event_ids': info['events'] + ['00000000-0000-4000-8000-00000000dead'], 'state': state}
        (self.root / 'Snapshots' / 'ahead.json').write_text(json.dumps(snap), encoding='utf-8')
        _, info = store.replay(self.root)
        self.assertTrue(any('not in Events/' in w for w in info['warnings']))

    def test_rollover_archives_struck_items(self):
        self.event('priority.add', {'text': 'Ship it'})
        self.event('priority.add', {'text': 'Still open'})
        self.event('item.strike', {'collection': 'priorities', 'id': 'P1'})
        self.event('page.rollover', {'page': 'TTHP'})
        state, info = store.replay(self.root)
        self.assertEqual(state['cycle'], 2)
        self.assertEqual(state['priorities'][0]['archived_cycle'], 1)
        view = store.render_page(state, info, today=self.clock.date())
        self.assertNotIn('Ship it', view)
        self.assertIn('Still open', view)

    def test_forum_pages(self):
        self.event('tom.add', {'text': 'Raise the hiring plan', 'page': 'TTHP Weekly sync'})
        with self.assertRaises(store.StoreError):
            self.event('tom.add', {'text': 'Unknown forum', 'page': 'TTHP Nowhere'})
        state, info = store.replay(self.root)
        self.assertIn('Raise the hiring plan', store.render_page(state, info, 'TTHP Weekly sync', self.clock.date()))
        self.assertNotIn('Raise the hiring plan', store.render_page(state, info, 'TTHP', self.clock.date()))

    def test_render_order_and_countdown(self):
        self.event('timeline.add', {'text': 'Release review', 'date': '2030-01-19', 'confirmed': True})
        self.event('note.add', {'text': 'DECISION: ship behind a flag'})
        state, info = store.replay(self.root)
        view = store.render_page(state, info, today=dt.date(2030, 1, 7))
        order = [view.index(h) for h in ('## Priorities', '## Top of Mind', '## Timeline', '## Hygiene',
                                         '## Swim Lanes', '## Ideas', '## Read', '## Listen/Watch',
                                         '## Memories', '## Notes')]
        self.assertEqual(order, sorted(order))
        self.assertIn('T-12', view)
        self.assertIn('next SL3 · next MEM0001 · next IDEA0001 · next READ0001 · next POD0001', view)
        self.assertNotIn('next POM', view)

    def test_no_bootstrap_is_fatal_and_files_never_overwritten(self):
        empty = pathlib.Path(self.tmp.name) / 'empty'
        (empty / 'Events').mkdir(parents=True)
        with self.assertRaises(store.StoreError):
            store.replay(empty)
        target = self.root / 'Events' / 'taken.json'
        target.write_text('{}', encoding='utf-8')
        with self.assertRaises(FileExistsError):
            store.write_new(target, {'a': 1})


if __name__ == '__main__':
    unittest.main(verbosity=1)
