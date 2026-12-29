#!/usr/bin/env python3
"""Self-test for tthp_store.py. Run: python3 scripts/test_tthp_store.py"""
import datetime as dt
import json
import pathlib
import sys
import tempfile
import unittest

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
        self.assertEqual(state['hygiene'][0]['id'], 'H1')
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

    def test_snapshots(self):
        self.event('tom.add', {'text': 'Before snapshot'})
        snap = store.create_snapshot(self.root, self.root / 'Snapshots')
        _, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], ['Snapshots/' + snap['file_name']])
        path = pathlib.Path(snap['prepared'])
        data = json.loads(path.read_text(encoding='utf-8'))
        data['state']['next_pom'] = 1
        data['state_sha256'] = store.digest(data['state'])
        store.seal(data)
        path.write_text(json.dumps(data), encoding='utf-8')
        _, info = store.replay(self.root)
        self.assertEqual(info['snapshots_verified'], [])
        self.assertTrue(any('does not match' in w for w in info['warnings']))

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
