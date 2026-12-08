"""Fictional event announcement for the demo and regression checks."""
DIRECT = 'https://careers.example.org/programs/discover-singapore/'
TRACKED = 'https://ddec.example.trendmicro.com/wis/clicktime/v1/query?url=https%3A%2F%2Fcareers.example.org%2Fprograms%2Fdiscover-singapore%2F&auth=fictional'
POSTER = 'https://example.sharepoint.com/:i:/r/shared/discovery-poster.png?web=1'
EVENT_SOURCE = f'''Example Trading: Discover Singapore 2027 (2-Day Event)
Register for a two-day insight and networking event with technology and finance teams.
When: End of February 2027 (2 Day Program). Exact dates will be shared with participants.
Venue: Singapore CBD Area
Eligibility: Students graduating between December 2028 and June 2030.
Applications Close: January 29, 2027
Poster: {POSTER}
Register: {TRACKED}
Apply here: {DIRECT}'''
EVENT = dict(title='Discover Singapore 2027 (2-Day Event)', organisation='Example Trading',
    category='programme', opportunity_type='event', location='Singapore CBD Area',
    eligibility='Students graduating between December 2028 and June 2030.',
    deadline_text='January 29, 2027', deadline='2027-02-28',
    event_date_text='End of February 2027 (2 Day Program)',
    event_start='2027-02-28', event_end='2027-03-01',
    application_url=TRACKED, application_url_text=f'Apply here: {DIRECT}',
    summary='A two-day insight and networking programme in Singapore.')
