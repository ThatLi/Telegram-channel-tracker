import json
from html.parser import HTMLParser
from pathlib import Path
import unittest

import tracker
import test_tracker
from example_fixture import SOURCE, OPPORTUNITIES


class Cards(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.cards = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == 'article':
            self.cards.append(dict(attrs))


class OpportunityTests(unittest.TestCase):
    setUp = test_tracker.TrackerTests.setUp
    tearDown = test_tracker.TrackerTests.tearDown
    post = test_tracker.TrackerTests.post
    def extracted(self):
        return tracker.parse_analysis(json.dumps({'opportunities': OPPORTUNITIES}), SOURCE)

    def save_example(self):
        tracker.save_post(self.db, self.post(10, SOURCE))
        tracker.save_analysis(self.db, tracker.groups(self.db)[0], self.extracted())

    def test_explicit_short_year_overrides_incorrect_model_deadline(self):
        rows = self.extracted()['opportunities']
        self.assertEqual(rows[0]['deadline'], '2026-12-18')
        self.assertTrue(all(row['deadline'] == '2026-11-13' for row in rows[1:]))

    def test_dates_require_unambiguous_explicit_year_and_valid_calendar_day(self):
        cases = [('18 Dec 26', '2026-12-18'), ('18 December 2026', '2026-12-18'),
                 ('18 Dec ’26', '2026-12-18'), ('2026-12-18', '2026-12-18'),
                 ('18 Dec', None), ('03/04/26', None), ('31 Feb 26', None),
                 ('18 Dec 26 to 19 Dec 26', None), ('18 Dec 99', '2099-12-18')]
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(tracker.normalise_deadline(text), expected)

    def test_reference_id_is_retained_only_if_present_as_a_whole_source_token(self):
        self.assertEqual(self.extracted()['opportunities'][0]['reference_id'], 'bank-example-001')
        for reference in ['invented-id', 'bank-example-00']:
            with self.subTest(reference=reference):
                result = tracker.parse_analysis(json.dumps({'opportunities': [
                    dict(OPPORTUNITIES[0], reference_id=reference)]}), SOURCE)
                self.assertIsNone(result['opportunities'][0]['reference_id'])

    def test_reference_id_followed_by_sentence_punctuation_is_preserved(self):
        result = tracker.parse_analysis(json.dumps({'opportunities': [
            dict(title='Intern', reference_id='ref-example-123')]}),
            'Intern. ID: ref-example-123. Apply soon.')
        self.assertEqual(result['opportunities'][0]['reference_id'], 'ref-example-123')

    def test_four_roles_have_separate_cards_and_scoped_search_and_eligibility(self):
        self.save_example()
        tracker.render_report(self.db, self.root, 'Example career channel', demo=True)
        cards = Cards((self.root / 'tracker.html').read_text(encoding='utf-8')).cards
        self.assertEqual(len(cards), 4)
        bank = next(c for c in cards if 'bank-example-001' in c['data-search'])
        self.assertNotIn('Workforce Transformation', bank['data-search'])
        self.assertNotIn('services-example-001', bank['data-search'])
        self.assertEqual(bank['data-eligibility'], 'UG - SoC')
        self.assertEqual(bank['data-deadline'], '2026-12-18')

    def test_legacy_results_remain_visible_but_refresh_and_cannot_fill_new_cache(self):
        self.save_example()
        with self.db:
            self.db.execute('UPDATE analyses SET version=1')
        group = tracker.groups(self.db)[0]
        self.assertTrue(group['pending'])
        self.assertEqual(len(group['analysis']['opportunities']), 4)
        tracker.save_post(self.db, self.post(11, SOURCE))
        def unavailable(_):
            raise tracker.GatewayError(503)
        self.assertEqual(tracker.analyse_pending(self.db, unavailable)['failed'], 1)
        self.assertTrue(all(g['pending'] for g in tracker.groups(self.db)))
        self.assertEqual(len(tracker.groups(self.db)[0]['analysis']['opportunities']), 4)

    def test_old_database_gets_version_column_without_losing_source(self):
        import sqlite3
        path = self.root / 'old.sqlite3'
        old = sqlite3.connect(path)
        old.execute('CREATE TABLE analyses (group_id TEXT PRIMARY KEY, fingerprint TEXT, text_hash TEXT, result TEXT, error TEXT, attempted TEXT)')
        old.execute("INSERT INTO analyses VALUES ('p1','x','x','{\"opportunities\":[]}',NULL,'2026-12-01')")
        old.commit()
        old.close()
        migrated = tracker.open_db(path)
        try:
            self.assertEqual(migrated.execute('SELECT version FROM analyses').fetchone()[0], 1)
        finally:
            migrated.close()

    def test_rebuild_saved_archive_works_without_credentials_or_network(self):
        self.save_example()
        self.db.close()
        (self.root / 'test.sqlite3').rename(self.root / 'archive.sqlite3')
        (self.root / 'config.json').write_text(json.dumps({'channel_title': 'Example'}))
        from unittest.mock import patch
        with patch.object(tracker, 'DATA', self.root):
            tracker.rebuild_report()
        self.assertEqual(len(Cards((self.root / 'tracker.html').read_text(encoding='utf-8')).cards), 4)
        self.db = tracker.open_db(self.root / 'test.sqlite3')

    def test_unprocessed_repost_keeps_saved_role_cards_during_offline_rebuild(self):
        self.save_example()
        with self.db:
            self.db.execute('UPDATE analyses SET version=1')
        tracker.save_post(self.db, self.post(11, SOURCE))
        tracker.render_report(self.db, self.root, 'Example')
        page = (self.root / 'tracker.html').read_text(encoding='utf-8')
        cards = Cards(page).cards
        self.assertEqual(len(cards), 4)
        self.assertTrue(all(card['data-kind'] == 'opportunity' for card in cards))
        self.assertIn('https://t.me/c/123/10', page)
        self.assertIn('https://t.me/c/123/11', page)


if __name__ == '__main__':
    unittest.main()
