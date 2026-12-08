import json
import unittest
from types import SimpleNamespace
import tracker
import test_tracker
from test_opportunities import Cards
from event_fixture import DIRECT, TRACKED, POSTER, EVENT_SOURCE, EVENT


class EventTests(unittest.TestCase):
    setUp = test_tracker.TrackerTests.setUp
    tearDown = test_tracker.TrackerTests.tearDown
    post = test_tracker.TrackerTests.post

    def extract(self, item=EVENT, source=EVENT_SOURCE):
        return tracker.parse_analysis(json.dumps({'opportunities': [item]}), source)['opportunities'][0]

    def test_month_first_dates_match_day_first_dates(self):
        for text in ['January 29, 2027', 'Jan 29 2027', 'Jan. 29, 27', 'January 29th, 2027']:
            with self.subTest(text=text):
                self.assertEqual(tracker.normalise_deadline(text), '2027-01-29')
        self.assertIsNone(tracker.normalise_deadline('February 30, 2027'))
        self.assertIsNone(tracker.normalise_deadline('January 29'))

    def test_time_without_year_is_not_misread_as_a_two_digit_year(self):
        for text in ['January 29, 10:00 AM', 'January 29, 10 PM', '29 January 10:00',
                     'January 29, 10 a.m.']:
            with self.subTest(text=text):
                self.assertIsNone(tracker.normalise_deadline(text))
        self.assertEqual(tracker.normalise_deadline('January 29, 2027 10:00 AM'), '2027-01-29')

    def test_approximate_event_date_is_separate_from_application_deadline(self):
        row = self.extract()
        self.assertEqual(row['deadline'], '2027-01-29')
        self.assertEqual(row['event_date_text'], 'End of February 2027 (2 Day Program)')
        self.assertIsNone(row['event_start'])
        self.assertIsNone(row['event_end'])
        self.assertEqual(row['opportunity_type'], 'event')

    def test_explicit_event_ranges_and_single_dates(self):
        for text in ['February 24–25, 2027', '24–25 February 2027',
                     'February 24, 2027 to February 25, 2027',
                     '2027-02-24 – 2027-02-25']:
            with self.subTest(text=text):
                self.assertEqual(tracker.normalise_event_dates(text), ('2027-02-24', '2027-02-25'))
                self.assertIsNone(tracker.normalise_deadline(text))
        self.assertEqual(tracker.normalise_event_dates('February 24, 2027'), ('2027-02-24', None))
        for text in ['End of February 2027', 'February 25–24, 2027', 'February 30–31, 2027',
                     'February 24, 2027 or March 1, 2027',
                     'February 24–25, 2027 and March 1, 2027',
                     'February 24-25, 2027 and March 2-3, 2027',
                     'February 24-25, 10:00 AM']:
            with self.subTest(text=text):
                self.assertEqual(tracker.normalise_event_dates(text), (None, None))

    def test_direct_source_application_link_beats_tracker_and_poster(self):
        for proposed in [TRACKED, POSTER, DIRECT, None]:
            with self.subTest(proposed=proposed):
                self.assertEqual(self.extract(dict(EVENT, application_url=proposed))['application_url'], DIRECT)

    def test_tracking_target_is_not_used_unless_direct_url_is_in_source(self):
        source = f'Discover programme. Register: {TRACKED}'
        row = self.extract(dict(EVENT, application_url_text=None), source)
        self.assertEqual(row['application_url'], TRACKED)
        self.assertIsNone(row['event_date_text'])

    def test_direct_link_is_not_stolen_from_a_different_role(self):
        other = 'https://careers.example.org/jobs/other/'
        source = f'Role A: {TRACKED}\nRole B: Apply here: {other}'
        rows = tracker.parse_analysis(json.dumps({'opportunities': [
            dict(title='Role A', category='job', application_url=TRACKED),
            dict(title='Role B', category='job', application_url=other)]}), source)['opportunities']
        self.assertEqual(rows[0]['application_url'], TRACKED)
        self.assertEqual(rows[1]['application_url'], other)

    def test_one_extracted_role_does_not_allow_global_link_replacement(self):
        own = 'https://careers.example.org/jobs/own/'
        other = 'https://careers.example.org/jobs/other/'
        source = f'Role A: {own}\nRole B: Apply here: {other}'
        row = self.extract(dict(title='Role A', category='job', application_url=own), source)
        self.assertEqual(row['application_url'], own)

    def test_ambiguous_multiple_direct_links_do_not_get_guessed(self):
        source = 'Recruiting update. Apply here: https://a.example/apply\nRegister: https://b.example/register'
        row = self.extract(dict(title='Recruiting update', application_url=POSTER), source)
        self.assertIsNone(row['application_url'])

    def test_types_distinguish_applications_from_events_and_unknown_programmes(self):
        for category, supplied, expected in [('job', None, 'career'), ('internship', None, 'career'),
                ('scholarship', None, 'career'), ('event', 'career', 'event'),
                ('programme', 'event', 'event'), ('programme', 'career', 'career'),
                ('programme', None, 'other')]:
            with self.subTest(category=category, supplied=supplied):
                row = self.extract(dict(EVENT, category=category, opportunity_type=supplied))
                self.assertEqual(row['opportunity_type'], expected)
                if expected != 'event':
                    self.assertIsNone(row['event_date_text'])

    def test_event_card_labels_registration_deadline_and_event_dates_separately(self):
        tracker.save_post(self.db, self.post(1, EVENT_SOURCE))
        group = tracker.groups(self.db)[0]
        tracker.save_analysis(self.db, group, {'opportunities': [self.extract()]})
        tracker.render_report(self.db, self.root, 'Fictional channel')
        page = (self.root / 'tracker.html').read_text(encoding='utf-8')
        card = Cards(page).cards[0]
        self.assertEqual(card['data-opportunity-type'], 'event')
        self.assertEqual(card['data-deadline'], '2027-01-29')
        self.assertIn('Registration deadline', page)
        self.assertIn('Event timing', page)
        self.assertIn('End of February 2027 (2 Day Program)', page)

    def test_telegram_anchor_labels_survive_utf16_offsets(self):
        text = '🎓 Register here'
        entity = SimpleNamespace(url=DIRECT, offset=3, length=13)
        message = SimpleNamespace(raw_text=text, entities=[entity], reply_markup=None)
        result = tracker.telegram_text(message)
        self.assertIn('Register here: ' + DIRECT, result)

    def test_version_two_results_keep_details_visible_and_queue_refresh(self):
        tracker.save_post(self.db, self.post(1, EVENT_SOURCE))
        tracker.save_analysis(self.db, tracker.groups(self.db)[0], {'opportunities': [self.extract()]})
        with self.db:
            self.db.execute('UPDATE analyses SET version=2')
        group = tracker.groups(self.db)[0]
        self.assertTrue(group['pending'])
        self.assertEqual(group['analysis']['opportunities'][0]['deadline'], '2027-01-29')


if __name__ == '__main__':
    unittest.main()
