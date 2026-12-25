from walk import excerpt

REPO = 'https://github.com/GhoshSrinjoy/News_bot'
CODE = 'news-bot-main.py.txt'


def part(name, about, first, last, marks, note):
    return dict(name=name, about=about, screen=dict(show='window', code=True, title=f'main.py, lines {first} to {last}', body=excerpt(CODE, first, last), marks=marks, note=note))


PAGE = dict(
    title='News Bot: A NewsAPI Example in Python With a Desktop Window',
    heading='News <em>Bot.</em>', published='2026-12-24', updated='2026-12-24',
    intro='News Bot is a small desktop window for searching the news. You type a topic and choose the period, the order, and the language. It is one short Python file, so it is also an example of how to use NewsAPI with PyQt5.',
    description='A NewsAPI example in Python: a small PyQt5 window that searches the news by topic, period, order, and language. One file, explained step by step.',
    links=[('View on GitHub', REPO)],
    preview='The window of News Bot with fields for the topic, the time frame, the order, and the language, and a Fetch News button.',
    walk=dict(steps=[
        dict(name='Fill in the window', show='picture', file='news-bot.webp', width=1200, height=800, focus=(0, 30), zoom=1.7, time=12, note='The real window before a search, on Windows.',
             alt='A plain window with four fields, filled in with AI regulation, Weekly, relevancy, and en, a Fetch News button, and an empty area for the results.',
             text='One text field, three lists, and a button. The large white area is for the results.',
             spots=[(30, 10.2, 'Topic', 'Anything you would type into a search engine.'),
                    (30, 21.4, 'Time frame', 'The last day, week, month, or year.'),
                    (30, 32.6, 'Sort by', 'Closest match, best-known sources, or newest first.'),
                    (30, 44, 'Language', 'English, Spanish, French, German, or Italian.'),
                    (60, 50.7, 'Fetch News', 'Sends one request to NewsAPI.')]),
        dict(name='It becomes a request', show='pick', top=True, ask='Choose a field', time=14,
             text='Every field of the window turns into one parameter of the request. This is the code that does it.',
             items=[part('Topic', 'becomes q', 92, 99, ["'q': topic,"], 'NewsAPI looks for the topic in titles, descriptions, and texts.'),
                    part('Time frame', 'becomes from', 83, 90, ["elif time_frame == 'Weekly':", 'timedelta(days=7)'], 'The window counts back from today. Weekly means 7 days, Yearly 365.'),
                    part('Sort by', 'becomes sortBy', 92, 99, ["'sortBy': sort_by,"], 'relevancy, popularity, or publishedAt. These are NewsAPI’s own names.'),
                    part('Language', 'becomes language', 92, 99, ["'language': language,"], 'Two letters, such as en for English.'),
                    part('Your key', 'becomes apiKey', 92, 99, ["'apiKey': API_KEY"], 'You get the key from newsapi.org and paste it into the file once.')]),
        dict(name='NewsAPI answers', show='flow',
             text='The window waits for one answer. It is JSON, a text format that Python turns into lists and dictionaries.',
             nodes=[dict(id='window', at=(1, 1), icon='document', name='Window', about='PyQt5', text='Your topic, period, order, and language.'),
                    dict(id='request', at=(2, 1), icon='swap', name='Request', about='requests.get', text='One line of Python sends the address together with all parameters.'),
                    dict(id='api', at=(3, 1), icon='search', name='NewsAPI', about='/v2/everything', text='Searches its articles and returns up to 100 of them.'),
                    dict(id='json', at=(3, 2), icon='code', name='Answer', about='JSON', text='A list of articles, or an error message.'),
                    dict(id='list', at=(1, 2), icon='diagram', name='Result', about='title, description, link', text='The window writes the articles into its large text area.')],
             links=[('window', 'request'), ('request', 'api'), ('api', 'json'), ('json', 'list')]),
        dict(name='Read the list', show='window', code=True, title='main.py, lines 104 to 112', body=excerpt(CODE, 104, 112), marks=['Title: ', 'Description: ', 'URL: ', "news_data['message']"], pace=260, time=9,
             text='For every article, the window shows the title, the description, and the address. If something goes wrong, for example because the key is missing, it shows the message from NewsAPI instead.'),
    ]),
    sections=[
        dict(kind='steps', heading='Try it yourself', items=[
            ('Get a key', 'Sign up at newsapi.org and copy your API key.'),
            ('Install two packages', 'You need Python 3, PyQt5 for the window, and requests for the connection: pip install PyQt5 requests'),
            ('Paste the key', 'Open main.py and put the key where API_KEY is.'),
            ('Start it', 'Run python main.py, type a topic, and press Fetch News.'),
        ]),
        dict(kind='questions', heading='Questions about NewsAPI', text='According to NewsAPI’s <a href="https://newsapi.org/pricing" target="_blank" rel="noopener noreferrer">price list</a> and <a href="https://newsapi.org/docs/endpoints/everything" target="_blank" rel="noopener noreferrer">documentation</a> on December 24, 2026.', items=[
            ('Is NewsAPI free?', 'For development and testing, yes. The free plan allows 100 requests a day, and its articles arrive 24 hours late. An app that other people use needs a paid plan.'),
            ('Why do I get no news from last year?', 'A free key only reaches back one month. With it, Daily, Weekly, and Monthly work, and Yearly returns an error message.'),
            ('Which languages can I search?', 'The window offers five. NewsAPI knows more, such as Dutch, Portuguese, and Russian. To add one, put its two letters into the list in main.py.'),
            ('What does NewsAPI send for each article?', 'More than the window shows. This project uses the title, the description, and the address, and leaves out the rest.'),
        ]),
        dict(kind='text', heading='Good to know', paragraphs=[
            'This is a small project for learning, and the whole program is one file. The window doesn’t react while it waits for the answer, because the request runs in the same thread.',
        ]),
    ])
