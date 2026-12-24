from charts import bars
from walk import recorded

# How many days an ad is usually online, worked out by the project for each occupation.
USUAL = [(name, german, int(days)) for name, german, days in (line.split(' | ') for line in recorded('ghost-job-radar/usual.txt').strip().split('\n'))]


PAGE = dict(
    title='Ghost Job Radar: Spot Ghost Jobs on LinkedIn',
    heading='Ghost Job <em>Radar.</em>', published='2026-12-23', updated='2026-12-24',
    intro='Some job ads aren’t really open. Ghost Job Radar grades job postings in Germany, from LinkedIn and other sources, by how likely they are to be ghost jobs, and shows the facts behind each grade.',
    description='Some job ads aren’t really open. Ghost Job Radar finds them: it grades postings in Germany, from LinkedIn and elsewhere, and shows the facts behind each grade.',
    links=[('Get the latest release', 'https://github.com/GhoshSrinjoy/linkedin-job-mcp/releases/latest'), ('View on GitHub', 'https://github.com/GhoshSrinjoy/linkedin-job-mcp')],
    preview='A radar chart of job postings. Marks further from the center have been online longer than usual for their occupation.',
    walk=dict(steps=[
        dict(name='Every mark is a job', show='picture', file='ghost-job-radar.webp', width=963, height=1172, focus=(50, 45), zoom=1.3, time=17, note='Screenshot with the project’s sample data.',
             alt='Radar chart of several hundred job postings. Marks further from the center have been online longer than usual for their occupation, and their shape and color show the ghost-job grade.',
             text='The further out a job is, the longer it has been online compared with other jobs of its kind. The ones at the edge deserve a second look.',
             spots=[(50, 35.8, 'The dashed line', 'Online exactly as long as usual for the occupation. Inside it, the age alone is no warning sign.'),
                    (50, 19.2, 'The edge', 'Online four times as long as usual, or even longer.'),
                    (85, 30, 'The slices', 'Where the job was found: on employers’ own sites, on LinkedIn, or on the board of the federal employment agency.'),
                    (51, 90.2, 'The grade', 'Shape and color show the risk, from a green circle for low to a red triangle for high.')]),
        dict(name='What is usual?', show='chart', title='Usual number of days online', time=14,
             html=bars([(name, german, days, str(days)) for name, german, days in USUAL], max(days for *_, days in USUAL)),
             note='Worked out by the project. Data: Statistik der Bundesagentur für Arbeit, 2025, plus 30 days because ads go up earlier.',
             text='Some jobs simply take longer to fill. After 130 days, an ad for a bricklayer is still normal, and one for an office clerk isn’t. So each job is compared with its own occupation.'),
        dict(name='From the ad to the grade', show='flow', time=15,
             text='The age is only one sign of several. Each fact adds points or takes some away.',
             nodes=[dict(id='ads', at=(1, 1), icon='search', name='Job ads', about='from several sites', text='LinkedIn, the federal job board, and employers’ own sites.'),
                    dict(id='job', at=(2, 1), icon='layers', name='One job', about='copies are merged', text='The same job on three sites counts once, and the oldest copy starts the clock.'),
                    dict(id='usual', at=(1, 2), icon='clock', name='Usual time', about='for the occupation', text='From the statistics of the federal employment agency, for the region if there’s a number for it.'),
                    dict(id='news', at=(2, 2), icon='globe', name='News', about='about the employer', text='Layoffs or an insolvency don’t go well with new job ads.'),
                    dict(id='points', at=(3, 1), icon='chart', name='Points', about='from 0 to 100', text='Every job starts with 10.'),
                    dict(id='grade', at=(3, 2), icon='check', name='Grade', about='low to high', text='Low under 25 points, moderate under 45, elevated under 65, and high above that.')],
             links=[('ads', 'job'), ('job', 'points'), ('usual', 'job'), ('news', 'points'), ('points', 'grade')]),
        dict(name='What counts how much', show='table', time=15, columns=['Sign', 'Points'],
             text='The strongest signs are a very old ad and a job that the employer has already removed from its own site. One strong sign alone is never enough for the highest grade.',
             rows=[['Online three times longer than usual', '+26'], ['Gone from the employer’s own site for two weeks', '+26'], ['Published again three times with the same text', '+22'],
                   ['Wording that only fills a talent pool', '+20'], ['The start date was three months ago', '+16'], ['The ad’s own end date was two weeks ago', '+14'], ['Layoffs or insolvency in the news', '+12'], ['Also on the employer’s own site', '−6']],
             marks=['+26', '−6'], note='The most important ones. The app explains all of them under “How it works”.'),
        dict(name='Every grade explains itself', show='picture', file='ghost-job-radar-reasons.webp', width=1674, height=960, focus=(0, 0), zoom=2.4, time=15, note='Screenshot with the project’s sample data.',
             alt='A posting with 54 of 100 points. Being online for 316 days against a usual 104 adds 26 points, and reposts and duplicate ads add the rest.',
             text='Click a job, and you see how its points add up. So you can check each fact and disagree with it.',
             spots=[(12.4, 15.2, 'The sum', '54 of 100 points: an elevated risk.'),
                    (43, 21.4, 'The main reason', 'Online for 316 days, where 104 are usual.'),
                    (43, 84.6, 'Not counted', 'Most German ads don’t name the pay, so that says nothing.'),
                    (79, 11.8, 'What it could be', 'Perhaps the job is filled already, or the ad collects applications for later.')]),
    ]),
    sections=[
        dict(kind='text', heading='What is a ghost job?', paragraphs=[
            'A ghost job is a posting without a genuinely open role behind it that someone from outside could get. The job may be filled already, kept open to collect CVs for later, meant for an internal candidate, or stuck in a hiring freeze.',
            'You can’t see that from one ad. You can see it in how the ad behaves over time, and that is what the radar measures. To check a single ad by hand, read <a href="../../articles/how-to-spot-a-ghost-job/">how to spot a ghost job</a>.',
        ]),
        dict(kind='cards', heading='The signs it looks for', items=[
            ('Online too long', 'How long the posting has been up, against the usual time for that occupation and region.'),
            ('Reposted unchanged', 'The same text published again, which resets the visible date but not the real one.'),
            ('Gone at the source', 'The job has left the employer’s own site while copies stay online elsewhere.'),
            ('Dates in the past', 'A start date, deadline, or expiry that passed long ago.'),
            ('Talent-pool wording', 'Phrases that collect applicants rather than fill a role.'),
            ('News that doesn’t fit', 'Layoffs, insolvency, or a hiring freeze while the ads keep running.'),
        ]),
        dict(kind='steps', heading='Three answers, kept apart', items=[
            ('Is the job really open?', 'The ghost-risk grade, with the dated observations behind it.'),
            ('Could you get it?', 'The number of applicants against what is normal for the field.'),
            ('Will they answer?', 'What happened to your own applications at that employer.'),
        ]),
        dict(kind='code', heading='Run it on your computer', text='You need Node.js 18 or newer and Python 3.11 or newer. The first start sets up everything else and opens the dashboard.', code='npm install -g linkedin-jobs-mcp\nlinkedin-jobs-mcp radar', after='On Windows you can also download a single app that needs no Node.js. The same package gives AI assistants LinkedIn job search through MCP, including a tool that checks one posting for you.'),
        dict(kind='text', heading='Good to know', paragraphs=[
            'The radar is built for Germany. It compares each job with the Bundesagentur für Arbeit’s vacancy times for that occupation, because a posting’s age means little by itself: filling a job in Germany takes about 86 days from the start of the search to the first day of work (IAB, 2025).',
            'A grade is an estimate from public signs, not proof that an employer is misleading anyone.',
            'Your data stays on your computer. LinkedIn’s terms don’t allow automated access without permission, so keep the volume low and use the results only for your own job search.',
        ]),
    ])
