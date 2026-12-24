"""The articles on this site, newest first. Texts may contain HTML.

Numbers and charts come straight from the files in research/, so an article can't disagree with its measurement. If a
file changes, read the text around the numbers again: it says which model is ahead, and only some of that is worked out.
`published` and `updated` are set by hand, like the dates in content.py.
"""
import json
from pathlib import Path

from charts import bars, heat, pairs, percent

RESEARCH = Path(__file__).resolve().parents[1] / 'research'
ON_GITHUB = 'https://github.com/GhoshSrinjoy/ghoshsrinjoy.github.io/tree/main/research/'


def load(file):
    return json.loads((RESEARCH / file).read_text(encoding='utf-8'))


def link(url, text):
    return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{text}</a>'


# Why do LLMs always pick 7? --------------------------------------------------
PICKS = load('pick-a-number/results.json')['models']
CHAT = [name for name in PICKS if not PICKS[name].get('base_of')]
BEFORE = {model['base_of']: name for name, model in PICKS.items() if model.get('base_of')}


def chance(name, kind, answer, temperature=1):
    """The average chance of an answer over all wordings of a question, among valid answers."""
    total = 0
    for wording in PICKS[name][kind]:
        weights = {a: p ** (1 / temperature) for a, p in wording['share'].items() if p > 0}
        total += weights.get(str(answer), 0) / sum(weights.values())
    return total / len(PICKS[name][kind])


def favorite(name, kind):
    """The most likely answer to a question and its average chance."""
    answers = PICKS[name][kind][0]['share']
    return max(((answer, chance(name, kind, answer)) for answer in answers), key=lambda pair: pair[1])


def seven_heat(compact=False):
    order = sorted(CHAT, key=lambda name: -chance(name, 'one_to_ten', 7))
    rows = [(name, '' if compact else PICKS[name]['maker'], [chance(name, 'one_to_ten', n) for n in range(1, 11)], False) for name in order]
    return heat('' if compact else 'Model', range(1, 11), rows)


def training_heat():
    counts = load('pick-a-number/training-data.json')['counts']
    rows = []
    for phrase, name in {'my favorite number is {}.': '“My favorite number is …”', 'my lucky number is {}.': '“My lucky number is …”', 'thinking of the number {}.': '“Thinking of the number …”',
                         'picked the number {}.': '“Picked the number …”', 'chose the number {}.': '“Chose the number …”'}.items():
        found = list(counts[phrase].values())
        rows.append((name, f'{sum(found)} times', [n / sum(found) for n in found], False))
    return heat('Phrase', range(1, 11), rows)


def before_after():
    order = sorted(BEFORE, key=lambda name: -chance(name, 'one_to_ten', 7))
    return pairs([(name, PICKS[name]['maker'], chance(BEFORE[name], 'one_to_ten', 7), chance(name, 'one_to_ten', 7)) for name in order], 'Before chat training', 'After it')


def other_draws():
    rows = []
    for name in sorted(CHAT, key=lambda name: -chance(name, 'one_to_ten', 7)):
        cells = [f'{answer} ({percent(share)})' for answer, share in (favorite(name, kind) for kind in ('one_to_hundred', 'die', 'coin'))]
        rows.append([name, *(cell[0].upper() + cell[1:] for cell in cells)])
    return rows


def picks_seven():
    seven = {name: chance(name, 'one_to_ten', 7) for name in CHAT}
    sure = [name for name in CHAT if seven[name] > .99]
    assert sure == ['Qwen3 4B', 'Gemma 4 26B'] or len(sure) > 2, sure
    assert all(favorite(name, 'one_to_ten')[0] == '7' for name in CHAT), 'a model prefers another number: rewrite the text'
    first = {name: favorite(BEFORE[name], 'one_to_ten')[0] for name in BEFORE}
    assert first == {'Qwen3 4B': '1', 'OLMo 2 7B': '1', 'Llama 3.1 8B': '1', 'Ministral 3 8B': '5'}, 'a favorite before chat training has changed: rewrite the text'
    before = sorted(chance(name, 'one_to_ten', 7) for name in BEFORE.values())
    after = sorted(seven[name] for name in BEFORE)
    starts = {name: sum(wording['valid'] for wording in PICKS[BEFORE[name]]['one_to_ten']) / 10 for name in BEFORE}
    kubovy = 'https://gwern.net/doc/psychology/cognitive-bias/1976-kubovy.pdf'
    leslie = 'https://www.ian-leslie.com/p/why-are-llms-fixated-on-the-number'
    study = 'https://arxiv.org/abs/2502.19965'
    return dict(
        slug='why-llms-always-pick-7', title='Why Do LLMs Always Pick 7?', heading='Why do LLMs always pick <em>7?</em>', category='Language models',
        published='2026-12-24', updated='2026-12-24',
        description='Ask an AI for a random number from 1 to 10 and it says 7. How sure seven open models are, measured exactly, and where the habit comes from.',
        card='Ask an AI for a random number from 1 to 10, and it says 7. This is how sure seven open models are of it, and where the habit comes from.',
        picture='A table of seven language models and the numbers 1 to 10. The column of the 7 is bright in every row.',
        art=seven_heat(True),
        short=[
            f'Asked for a random number from 1 to 10, Gemma 4 and Qwen3 say 7 more than 99% of the time. It is the favorite of all {len(CHAT)} open models measured here.',
            'They don’t draw a number. A language model works out which answer is most likely to come next, and 7 is what people like to say, too.',
            f'The habit comes with chat training. Without it, four of these models give a 7 only {percent(before[0])} to {percent(before[-1])} of the time, about as often as a fair draw would. With it, they do so {percent(after[0])} to {percent(after[-1]).replace(">", "more than ")} of the time.',
            'If you need real chance, let the AI run code that draws the number.',
        ],
        body=[
            ('heading', 'How often do language models pick 7?'),
            ('text', 'A language model gives every possible next word a probability, and the chatbot then draws one of them. So there is no need to ask a thousand times. The probabilities can be read from the model directly. The table shows them for seven open models, averaged over ten ways of asking.'),
            ('chart', 'How likely each number is, in percent', seven_heat(), 'The average of ten wordings of the question. These are exact probabilities at temperature 1, so the luck of the draw plays no part.'),
            ('text', f'Gemma 4 and Qwen3 come from different companies on different continents, and yet both are all but certain. Llama 3.1 hesitates between 7 and 8. OLMo 2 spreads its picks the most, but 7 still comes first with {percent(chance("OLMo 2 7B", "one_to_ten", 7))}.'),
            ('text', f'ChatGPT, Claude, and Gemini can’t be opened up like this, but others have counted their answers. In a test by the company Springboards, {link(leslie, "reported by Ian Leslie in October 2025")}, 7 came 92 times out of 100 from GPT, 90 times from Claude, and 100 times from Gemini. A {link(study, "study from February 2025")} asked six models in seven languages, 75,600 times in all. For 1 to 10, every one of them liked 7 best.'),
            ('heading', 'Why 7?'),
            ('text', f'Because people do it, too. In the 1970s, psychologists at Yale asked for the first number between 0 and 9 that comes to mind. With ten digits, each should get 10% of the answers. {link(kubovy, "The 7 got 28%.")}'),
            ('text', 'They think that people look for an answer that seems spontaneous. 0 and 1 are at the edge, and 5 is in the middle. The even numbers belong together, and so do the multiples of 3. That leaves 7, which they call the “oddest” digit. Language models learn from text that people wrote, and with it they learn what a random number is supposed to look like.'),
            ('text', f'They don’t simply repeat the number they have read most often, though. The makers of OLMo 2 publish everything it learned from, and {link("https://infini-gram.io/", "a search engine")} can count phrases in those 4.6 trillion tokens. A 7 leads in none of these five. OLMo 2 still picks it most.'),
            ('chart', 'How often each number completes a phrase in OLMo 2’s training data, in percent', training_heat(), 'Each row adds up to 100%. Counted on December 24, 2026.'),
            ('heading', 'What does chat training change?'),
            ('text', 'A chatbot is trained in two stages. First it learns to continue any kind of text, and many continuations are possible. Then it learns to be an assistant, and answers that people or other models rate as good are rewarded, again and again.'),
            ('text', 'Four of the seven models are also published as they were after the first stage. None of these early versions prefers 7. Three like 1 best, and Ministral 3 likes 5. After the second stage, all four put 7 first. The likely reason is that 7 looks like a good random number, to the people who write and rate the answers as well.'),
            ('chart', 'How likely a 7 is, before and after chat training', before_after(), f'Both versions of a model got exactly the same text. The shares count only replies that start with a number. Before chat training that is often rare, with {percent(starts["Llama 3.1 8B"])} for Llama 3.1 and {percent(starts["Qwen3 4B"])} for Qwen3, because a model hasn’t learned to just answer yet.'),
            ('heading', 'What about 1 to 100, a die, or a coin?'),
            ('text', 'The same thing happens. Qwen3 and Gemma 4 agree here as well: 42, a 4 on the die, and heads. A fair die would show every side 17% of the time.'),
            ('table', 'The favorite answer of each model', ['Model', '1 to 100', 'A die', 'A coin'], other_draws(), 'The most likely answer and its probability, averaged over three or four wordings.'),
            ('heading', 'Does a higher temperature help?'),
            ('text', f'Not much. Temperature flattens the probabilities before the model draws a word. But even at 2, the highest setting many services allow, Qwen3 would still say 7 in {percent(chance("Qwen3 4B", "one_to_ten", 7, 2), 1)} of cases and Gemma 4 in {percent(chance("Gemma 4 26B", "one_to_ten", 7, 2))}. Phi-4 mini drops from {percent(chance("Phi-4 mini", "one_to_ten", 7))} to {percent(chance("Phi-4 mini", "one_to_ten", 7, 2))}. A fair draw would be 10%.'),
            ('heading', 'How do you get a truly random number from an AI?'),
            ('list', [
                '<strong>In a chat, ask for code.</strong> “Run Python code that draws a random number between 1 and 10.” Check that it really ran something. A model can also write down a made-up result.',
                '<strong>In your own app, draw the number yourself</strong> and hand it to the model as part of the question.',
                '<strong>Or leave the AI out.</strong> This line does the job on any computer with Python:',
            ]),
            ('code', 'python -c "import random; print(random.randint(1, 10))"'),
            ('text', 'This matters for more than party games. People ask chatbots to draw the winner of a raffle, shuffle the questions of a quiz, split a class into groups, or make up test data. The model has favorites in all of these, and you can’t tell from a single answer.'),
            ('heading', 'How this was measured'),
            ('text', f'All models ran on one PC with {link("https://github.com/ggml-org/llama.cpp", "llama.cpp")}, which returns the probability of every possible next token. A number’s probability is that of its tokens, multiplied: for 10, often a “1” and then a “0”. There were ten wordings for 1 to 10, one of them in German, three for 1 to 100, three for a die, and four for a coin. Models that can think first were told to answer right away, so thinking may change their picks.'),
            ('text', f'The {link(ON_GITHUB + "pick-a-number", "scripts, the wordings, and every number")} are on GitHub. You can run them on other models.'),
            ('heading', 'Sources'),
            ('list', [
                f'M. Kubovy and J. Psotka, {link(kubovy, "The Predominance of Seven and the Apparent Spontaneity of Numerical Choices")}, 1976',
                f'J. Coronado-Blázquez, {link(study, "Deterministic or probabilistic? The psychology of LLMs as random number generators")}, 2025',
                f'I. Leslie, {link(leslie, "Why Are LLMs Fixated on the Number 7?")}, 2025',
                f'J. Liu and others, {link("https://arxiv.org/abs/2401.17377", "Infini-gram")}, 2024, for the counts in {link("https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct", "OLMo 2")}’s training data',
            ]),
        ],
        related=[('spaces/attention-visualization/', 'See how a language model weighs words'), ('spaces/neural-network-playground/', 'See how softmax turns scores into chances')],
    )



# How to spot a ghost job before you apply ------------------------------------
VACANCIES = load('ghost-jobs/vacancy-times.json')


def vacancy_bars(names=None):
    rows = [(row['name'], '', row['days'], f"{row['days']} days") for row in VACANCIES['rows'] if not names or row['name'] in names]
    return bars(rows, max(row['days'] for row in VACANCIES['rows']))


def spots_ghost_jobs():
    days = {row['name']: row['days'] for row in VACANCIES['rows']}
    typical = round(VACANCIES['typical_days'] / 5) * 5
    assert days['Physiotherapists'] > 150 and days['Office staff'] < 60, 'the occupations moved: reread the text around the chart'
    congress = 'https://www.everycrsreport.com/reports/IF12977.html'
    greenhouse = 'https://www.greenhouse.com/uk/blog/greenhouse-2024-state-of-job-hunting-report'
    ontario = 'https://www.nortonrosefulbright.com/en/knowledge/publications/f3b6cad0/ontario-updates-rules-on-job-postings-and-more'
    new_york = 'https://natlawreview.com/article/new-york-employment-law-update-governor-signs-no-severance-ultimatums-act-and'
    google = 'https://developers.google.com/search/docs/appearance/structured-data/job-posting'
    agency = 'https://statistik.arbeitsagentur.de/DE/Navigation/Footer/Top-Produkte/Fachkraefteengpassanalyse-Nav.html'
    institute = 'https://doku.iab.de/arbeitsmarktdaten/IAB-Stellenerhebung_Indikatoren.xlsx'
    return dict(
        slug='how-to-spot-a-ghost-job', title='How to Spot a Ghost Job Before You Apply', heading='How to spot a <em>ghost job</em> before you apply', category='Job search',
        published='2026-12-24', updated='2026-12-24',
        description='A ghost job is an ad that nobody plans to fill soon. How many there are, how long real postings stay up in 15 occupations, and six checks before you apply.',
        card='Some job ads have no job behind them. This is what the numbers in the news really count, how long real postings stay up, and six checks before you apply.',
        picture='A bar chart of how many days positions stay open in Germany, from hairdressers with the longest time to office staff with the shortest.',
        art=vacancy_bars(['Hairdressers', 'Physiotherapists', 'Dentists', 'Truck drivers', 'Software developers', 'Marketing', 'Office staff']),
        short=[
            'A ghost job is an ad for a position that doesn’t exist or that nobody plans to fill soon. A hiring platform and a study of interview reviews both put the share at about one in five.',
            f'An old ad is no proof. In a typical occupation in Germany, ads come down {typical} days after the planned start. For hairdressers, it takes {days["Hairdressers"]} days.',
            'These three checks help most: find the real posting date in the page’s source, look for the job on the employer’s own site, and ask when the search began.',
        ],
        body=[
            ('heading', 'What is a ghost job?'),
            ('text', f'The research service of the US Congress defines ghost jobs as {link(congress, "“online job postings for positions that do not exist, or that employers are not planning to fill immediately.”")}'),
            ('text', 'Some are deliberate. Employers collect résumés for later, want to look as if they were growing, or have already chosen someone from inside. Others are leftovers: the job is filled, but a copy of the ad lives on at another job board.'),
            ('heading', 'How many job postings are ghost jobs?'),
            ('text', 'Nobody knows for sure. There are no official statistics, and most of the well-known numbers come from companies that sell services around hiring. They also count very different things:'),
            ('table', 'What the well-known numbers count', ['Source', 'Result', 'What was counted'], [
                ['Greenhouse, 2024', '18 to 22% of jobs', 'Jobs on its hiring platform that it classifies as ghost jobs. It doesn’t say how'],
                ['H. Ng, 2024', 'Up to 21% of job ads', '269,347 reviews of job interviews on Glassdoor, sorted by a language model'],
                ['Revelio Labs, 2023', 'Fewer than 50 hires per 100 ads', 'Hires and ads in the US. Slow searches and duplicate ads lower the number, too'],
                ['ResumeBuilder, 2024', '40% of hiring managers', 'Those who said in an online survey that their company had posted a fake job: 649 of 1,641'],
                ['StandOut CV, 2025', '34% of job ads', 'Ads on Indeed in the UK that were more than 30 days old. Nothing else was checked'],
            ], 'All five are linked under Sources.'),
            ('text', 'So “40%” and “one in five” don’t contradict each other. The first counts companies with at least one fake ad. The second counts ads.'),
            ('heading', 'How long do job postings stay up?'),
            ('text', f'Often for months, and that is why age alone proves nothing. Germany’s employment agency {link(agency, "publishes a figure for every occupation")}: the days from the start date an employer wanted until the ad is withdrawn. In a typical occupation, that was {typical} days in 2025.'),
            ('chart', 'Days from the planned start until the ad was withdrawn', vacancy_bars(), f'Germany, 2025. Each bar is the median for the skill level with the most employees. Source: {link("https://statistik.arbeitsagentur.de", "Statistik der Bundesagentur für Arbeit")}, own selection and translation.'),
            ('text', 'A practice that has been looking for a physiotherapist for half a year is nothing unusual. An ad of that age for office work needs an explanation.'),
            ('text', f'Ads are up for even longer than the chart says, because employers start looking before the planned date. In 2025, new employees in Germany had their first day {link(institute, "86 days after the search began")}, on average.'),
            ('heading', 'How do you check a job on LinkedIn or elsewhere?'),
            ('steps', [
                ('Find the real posting date', f'Open the public page of the job on a computer. Press Ctrl+U, or Option+Command+U in Chrome on a Mac, to see its source. Then search it for <code>datePosted</code>. Google {link(google, "asks for the original date there")}. On December 24, 2026, this worked on LinkedIn, Workday, Lever, SmartRecruiters, and Ashby. Greenhouse calls it <code>published_at</code>.'),
                ('Look on the employer’s own site', 'If the job is missing there, the ad is probably a leftover copy.'),
                ('Search for a sentence from the ad', 'Put it in quotation marks. If the same text was online last spring, somebody keeps posting it.'),
                ('Compare its age with the occupation', 'What is normal for a dentist would be odd for an office. The chart above shows the usual times in Germany.'),
                ('Look for dates that have passed', 'A start date or a deadline in the past means that nobody looks after the ad.'),
                ('Ask one question', '“When did the search begin, and when should the new person start?” Whoever has a real opening can answer that.'),
            ]),
            ('heading', 'Is being ghosted the same thing?'),
            ('text', f'No. Being ghosted means that an employer stops answering, and that happens with real jobs, too. In {link(greenhouse, "a survey by Greenhouse")}, 61% of job seekers said that it had happened to them after an interview.'),
            ('heading', 'Are ghost jobs illegal?'),
            ('text', f'Mostly not. In the US, a deceptive ad can violate consumer protection law, but {link(congress, "it is hard to prove what an employer intended")}. Ontario in Canada went further: since January 1, 2026, employers with 25 or more people {link(ontario, "must say whether an ad is for an existing vacancy")}. New York’s legislature passed a similar bill, but {link(new_york, "the governor vetoed it on December 19, 2026")}.'),
            ('heading', 'Can software find ghost jobs?'),
            ('text', 'Partly. <a href="../../projects/ghost-job-radar/">Ghost Job Radar</a>, a free tool from this site, does the checks above for ads in Germany. It notices when the same text comes back or when a job has left the employer’s own site, compares the age with the occupation, and shows the facts behind each grade. It can’t see what an employer intends. So a high grade means “ask first”, not “fake”.'),
            ('heading', 'Sources'),
            ('list', [
                f'Congressional Research Service, {link(congress, "“Ghost” Job Postings")}, 2025',
                f'Greenhouse, {link(greenhouse, "2024 State of Job Hunting report")}',
                f'H. Ng, {link("https://arxiv.org/abs/2410.21771", "Why is it so hard to find a job now? Enter Ghost Jobs")}, 2024',
                f'Revelio Labs, {link("https://www.reveliolabs.com/news/macro/ghost-job-postings", "Ghost Jobs")}, 2023',
                f'ResumeBuilder, {link("https://www.resumebuilder.com/3-in-10-companies-currently-have-fake-job-posting-listed/", "3 in 10 Companies Currently Have Fake Job Postings Listed")}, 2024',
                f'StandOut CV, {link("https://standout-cv.com/stats/ghost-job-listings-statistics-uk", "Ghost job listings in the UK")}, updated in 2025',
                f'Statistik der Bundesagentur für Arbeit, {link(agency, "Fachkräfteengpassanalyse 2025")}. The {link(ON_GITHUB + "ghost-jobs", "script and the selected numbers")} are on GitHub',
                f'Institut für Arbeitsmarkt- und Berufsforschung, {link(institute, "IAB-Stellenerhebung")}, table 15, preliminary figure for 2025',
            ]),
        ],
        related=[('projects/ghost-job-radar/', 'Let Ghost Job Radar grade the ads')],
    )


WRITTEN = [picks_seven(), spots_ghost_jobs()]
