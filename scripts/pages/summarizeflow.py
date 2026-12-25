from re import split
from textwrap import shorten

from walk import excerpt, recorded

REPO = 'https://github.com/GhoshSrinjoy/SummarizeFlow'
PANELS = dict(show='picture', width=1760, height=1288, zoom=2, bare=True)
PANEL = dict(show='picture', width=848, height=1288, zoom=1.06, bare=True)
SOURCES = (5.2, 80.2, 31, 84, 'Its sources', 'Every answer names the files it is based on. Click one to see it in its folder.')


def part(number, about, first, last):
    """What the model was reminded of before a part of the novel, cut to a line each, and which sentences it wrote down about it."""
    parts = recorded('summarizeflow/novel.txt').split('\n\n== ')
    before, after = next(p for p in parts if p.lstrip('= ').startswith(f'Part {number} of ')).split('\n', 1)[1].split('\n\nIt writes down\n')
    before = '\n'.join(shorten(line, 72, placeholder=' …') for line in before.split('\n'))
    sentences = split(r'(?<=\.) ', after)
    after = '… ' * (first > 1) + ' '.join(sentences[first - 1:last]) + ' …' * (last < len(sentences))
    return dict(name=f'Part {number}', about=about, screen=dict(show='window', title=f'The Time Machine, part {number} of {len(parts)}', body=f'{before}\n\nIt writes down\n{after}', marks=['It remembers', 'It writes down']))


def answer(question, about, file):
    return dict(name=question, about=about, screen=dict(PANEL, file=f'summarizeflow-{file}.webp', alt=f'The answer to the question “{question}”, with the files it is based on.', spots=[SOURCES]))


PAGE = dict(
    title='SummarizeFlow: Understand Any Codebase With a Local AI',
    heading='<em>SummarizeFlow.</em>', published='2026-12-24', updated='2026-12-25',
    intro='SummarizeFlow is a small bubble on your desktop that explains code. Drop a folder on it, and an AI describes every file, shows how they fit together, and answers your questions. The AI can run entirely on your computer.',
    description='Drop a folder on a desktop bubble, and a local AI explains every file, how the code fits together, and answers questions. Works with Ollama. Free, open source.',
    links=[('View on GitHub', REPO)],
    preview='SummarizeFlow with the overview of a project: what it is, how its parts fit together, and which files to read first.',
    walk=dict(steps=[
        dict(PANELS, name='Drop a folder on the bubble', file='summarizeflow-folder.webp', focus=(24, 40), time=16,
             alt='On the left, the round bubble of SummarizeFlow, on its own and with a blue ring that shows progress. On the right, its window lists 31 files with 33 links between them.',
             text='The bubble floats on your desktop. Drop a folder on it, and you see how many files there are, how many links there are between them, and what it leaves out. Here, the folder is the app’s own code.',
             spots=[(24.1, 45.7, 'The bubble', 'It stays on top of your other windows. Drag it wherever you like, or click it to open the window.'),
                    (33.8, 75.5, 'The ring', 'While it reads, the ring shows how far it is. Once it is full, the overview is ready.'),
                    (54.4, 22.5, 97.4, 25.6, 'Links between files', 'It finds out which file uses which, so that it can read the basics first.'),
                    (54.4, 26.6, 97.4, 29.7, 'Skipped', 'Pictures, generated files, and anything over 2 MB. Files that your .gitignore lists are left out without being counted, and files that look like they hold passwords or keys are never sent to a model.'),
                    (54.4, 32.8, 78.2, 36.6, 'Where your files go', 'The window says so before it starts.')]),
        dict(name='Long functions get shorter', show='pick', top=True, ask='Compare', time=16,
             text='A model can only read so much at once. So the app cuts long functions down to how each step begins, and notes what is missing. For its own code, that saves 37 percent.',
             items=[dict(name='The real function', about='23 lines', screen=dict(show='window', code=True, title='src/panel.ts, lines 128 to 150', body=excerpt('summarizeflow/panel.ts.txt', 128, 150))),
                    dict(name='What the model gets', about='14 lines', screen=dict(show='window', code=True, title='The same function, shortened', file='summarizeflow/load-short.txt', lines=(1, 14), marks=['/* … 4 lines, calling say, asFail */', '/* … 5 lines, calling drawTop, drawControls */']))]),
        dict(name='Long files are read to the end', show='pick', ask='Choose a part', time=20, note='Where you see …, the text is shortened here.',
             text='What is still too long gets read in parts that overlap a little. Before each part, the model is reminded of what came before. Here, it reads a whole novel by H. G. Wells.',
             items=[part(1, 'The dinner party', 1, 4), part(6, 'Weena and the Morlocks', 2, 3), part(10, 'The forest fire', 1, 1), part(12, 'The end of the story', 3, 3)]),
        dict(PANELS, name='Read the overview', file='summarizeflow.webp', focus=(76, 40), time=16,
             alt='On the left, SummarizeFlow reads the files of a project and describes one after the other. On the right, it shows an overview of the project.',
             text='While it reads, you see what each file does. At the end, it writes an overview: what the project is, how its parts work together, and which files to open first.',
             spots=[(2.6, 15.6, 45.7, 22.6, 'Progress', 'Files that others depend on come first. The large model needed 2 minutes and 17 seconds for all 31.'),
                    (2.6, 23.9, 45.7, 52.6, 'Each file in a few sentences', 'What it does, what is in it, and what it relies on.'),
                    (54.3, 30.6, 97.5, 73.6, 'How it fits together', 'Which part does what, with the names of the files.'),
                    (54.3, 74.8, 97.5, 85.8, 'Where to start', 'The two or three files to read first, and why.'),
                    (93, 5.3, 'Save', 'Puts the overview and all descriptions into one file, as Markdown or JSON.')]),
        dict(name='Ask a question', show='pick', ask='Choose a question', time=20,
             text='Ask in your own words. The model picks the files it needs from a list, reads them, and names them below its answer.',
             items=[answer('Which file do I have to change to support links between Ruby files?', 'Answered in 16 seconds', 'change'),
                    answer('Is my ChatGPT password ever seen by the app?', 'Answered in 14 seconds', 'password'),
                    answer('What happens to files like .env?', 'Answered in 18 seconds', 'secrets'),
                    answer('Why does it read some files before others?', 'Answered in 14 seconds', 'order')]),
        dict(name='Choose a model', show='pick', ask='Choose a model', time=18,
             text='Take a model on your own computer, your ChatGPT plan, or Claude. This question has a catch: the app can’t link Ruby files. The small model makes something up. The large one notices.',
             items=[dict(name='A small one', about='gemma3:4b, 3.3 GB', screen=dict(PANEL, file='summarizeflow-small.webp', alt='The small model explains in detail how the app links Ruby files, although it can’t.',
                         spots=[(5.2, 31.4, 94.6, 85.4, 'Made up', 'It sounds right, but the app can’t do any of this. There isn’t even a function called dependencies_of.')])),
                    dict(name='A large one', about='muse-glimmer-1.5:30b, 19 GB', screen=dict(PANEL, file='summarizeflow-large.webp', alt='The large model answers that the app doesn’t know Ruby, and says where support for it would belong.',
                         spots=[(5.2, 38.2, 93.8, 46, 'Right', 'Ruby isn’t among the languages the app can link. The rest of the answer says what would have to change.'), SOURCES])),
                    dict(name='ChatGPT or Claude', about='With your own account', screen=dict(PANEL, file='summarizeflow-models.webp', alt='The page for choosing a model, with the choices On this computer, ChatGPT, and Claude.',
                         spots=[(6.2, 10.8, 93.8, 27.3, 'On this computer', 'Nothing is sent anywhere. Ollama also offers cloud models, and the list says which ones those are.'),
                                (6.2, 28.5, 93.8, 44.6, 'ChatGPT', 'You sign in with your browser, and your files are sent to OpenAI.'),
                                (6.2, 45.8, 93.8, 70.4, 'Claude', 'Your files are sent to Anthropic, which bills you for what you use.')]))]),
    ]),
    sections=[
        dict(kind='code', heading='Start it', text='It runs on Windows, macOS, and Linux. You need <a href="https://ollama.com/download" target="_blank" rel="noopener noreferrer">Ollama</a>, <a href="https://nodejs.org" target="_blank" rel="noopener noreferrer">Node.js</a> 20.19 or later, and <a href="https://rustup.rs" target="_blank" rel="noopener noreferrer">Rust</a> 1.94.1 or later. There is no ready-made download yet, so you build the app once.', code='ollama pull gemma3:4b\ngit clone https://github.com/GhoshSrinjoy/SummarizeFlow.git\ncd SummarizeFlow\nnpm install\nnpm run package', after='The installer is then in <code>src-tauri/target/release/bundle</code>. It isn’t signed, so Windows and macOS ask whether you trust it. On a Mac or on Linux, get <a href="https://tauri.app/start/prerequisites/" target="_blank" rel="noopener noreferrer">what Tauri needs</a> first.'),
        dict(kind='steps', heading='How to understand a codebase you’ve never seen', items=[
            ('Drop the folder', 'The number of files and links shows how big the project is and how closely its parts are connected.'),
            ('Read the overview', 'It explains the project in under 220 words and names two or three files to open first.'),
            ('Ask what happens', 'Questions about behavior work best, such as “What happens if the server is down?” It helps to name a file or a feature.'),
            ('Open the files it names', 'Each answer lists its files. Check them when a detail matters, above all with a small model.'),
        ]),
        dict(kind='table', heading='How well do local models explain code?', text='I had two models read the app’s own code and asked both the same 18 questions. I had written down the right answers beforehand. The small one is quick, but it sometimes makes things up. The large one needs a graphics card with 24 GB.', columns=['On an RTX 3090', 'gemma3:4b', 'muse-glimmer-1.5:30b'], rows=[
            ['Right answers', '8 of 18, and 4 partly right', '18 of 18'],
            ['Reads 31 files in', '33 seconds', '2 minutes and 17 seconds'],
            ['Answers in', '6 seconds on average', '16 seconds on average'],
            ['Download', '3.3 GB', '19 GB'],
            ['Graphics memory in use', 'About 4.6 GB', 'About 19 GB'],
        ]),
        dict(kind='table', heading='Where do your files go?', text='You choose the model, and with it who gets to see your code. Files that look like they hold passwords or keys, such as <code>.env</code>, are never sent to any of them.', columns=['Model', 'What you need', 'Who sees your files'], rows=[
            ['On this computer', 'Ollama or LM Studio, and a model', 'Nobody. Only Ollama’s cloud models are an exception, and they are labeled'],
            ['ChatGPT', 'Your ChatGPT account. You sign in with your browser', 'OpenAI'],
            ['Claude', 'An API key, or a sign-in with Anthropic’s ant tool', 'Anthropic'],
        ]),
        dict(kind='questions', heading='Questions about understanding code with AI', items=[
            ('Can a local AI read a whole codebase?', 'Not at once, but file by file. SummarizeFlow has every file summarized, keeps the summaries, and uses them to find the few files that matter for a question. Only those are shown to the model in full or in long excerpts.'),
            ('How does it fit into my graphics memory?', 'With Ollama, the app looks at how much is free and lets the model read as much at once as fits, between 8,192 and 32,768 tokens. The parts of a long file are cut to match.'),
            ('Which programming languages does it know?', 'It reads any text file. It follows the links between files and shortens long functions in Python, JavaScript, TypeScript, Rust, Go, Java, Kotlin, Scala, C, and C++.'),
            ('Can it summarize a book or a long text file?', 'Yes, if it is a text file of up to 2 MB. The large model read <em>The Time Machine</em> in 13 parts in less than three minutes. Then it answered both of my questions about the story correctly. For PDFs, there is <a href="../pdf-chat/">PDF Chat</a>.'),
            ('Does it read everything again next time?', 'No. The summaries stay on your computer, and only files that have changed are read again. If you stop it in the middle of a long file, it continues there.'),
            ('Is it free?', 'Yes. The code is on GitHub under the MIT license, and local models cost nothing to use.'),
        ]),
    ])
