"""Fictional examples, matching the structure of a multi-role announcement."""
SOURCE = '''INTERNSHIPS
Banks (International)
Example Bank Singapore
Technology - Application Development, Summer Analyst, Singapore 2027
ID: bank-example-001
Deadline: 18 Dec 26 Summer Internship 27
UG - SoC

Distribution, Logistics & Supply Chain
Example Services Ltd
Apron Training Intern
ID: services-example-001
Deadline: 13 Nov 2026
UG - FoS (DSA), SoC (BA, CS, IS)

Intern, AIC (Apron)
ID: services-example-002
Deadline: 13 Nov 2026
UG - CDE Eng (ISE), SoC (BA, IS)

Intern, Workforce Transformation
ID: services-example-003
Deadline: 13 Nov 2026
UG - SoC (BA, IS)'''

OPPORTUNITIES = [
    dict(title='Technology - Application Development, Summer Analyst, Singapore 2027',
         organisation='Example Bank Singapore', reference_id='bank-example-001',
         category='internship', location='Singapore', eligibility='UG - SoC',
         deadline_text='18 Dec 26', deadline='2027-12-18', application_url=None,
         summary='Application development summer internship.'),
    dict(title='Apron Training Intern', organisation='Example Services Ltd',
         reference_id='services-example-001', category='internship',
         eligibility='UG - FoS (DSA), SoC (BA, CS, IS)', deadline_text='13 Nov 2026',
         summary='Apron training internship.'),
    dict(title='Intern, AIC (Apron)', organisation='Example Services Ltd',
         reference_id='services-example-002', category='internship',
         eligibility='UG - CDE Eng (ISE), SoC (BA, IS)', deadline_text='13 Nov 2026',
         summary='AIC internship.'),
    dict(title='Intern, Workforce Transformation', organisation='Example Services Ltd',
         reference_id='services-example-003', category='internship',
         eligibility='UG - SoC (BA, IS)', deadline_text='13 Nov 2026',
         summary='Workforce transformation internship.'),
]
