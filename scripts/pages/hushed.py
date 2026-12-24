from walk import excerpt

REPO = 'https://github.com/GhoshSrinjoy/Hushed'
CODE = 'hushed/pipeline.py.txt'
RAN = 'Real output of an example from the repository. hushed 0.3.0, Python 3.13.'


def found(name, about, first, last, marks, note):
    return dict(name=name, about=about, screen=dict(show='window', code=True, title=f'pipeline.py, lines {first} to {last}', body=excerpt(CODE, first, last), marks=marks, note=note))


PAGE = dict(
    title='hushed: Find the Exceptions Your Python Script Swallows',
    heading='<em>hushed.</em>', published='2026-12-24', updated='2026-12-24',
    intro='hushed runs a Python script and lists every error that the script caught and kept quiet about: where it was raised, where it was caught, and what the except block did with it. The script itself doesn’t change.',
    description='Find silent failures in Python. hushed runs your script unchanged and lists every swallowed exception: where it was raised and which except block hid it.',
    links=[('View on GitHub', REPO), ('How it works in detail', REPO + '/blob/main/docs/how-it-works.md')],
    preview='The report of hushed: a script finished normally, but three errors were swallowed. Each is listed with the lines where it was raised and caught.',
    walk=dict(steps=[
        dict(name='A script that looks fine', show='window', title='Terminal', file='hushed/plain.txt', pace=420, time=7, note=RAN,
             text='A small data job. It prints a warning, says “done”, and exits with 0, the code for success. Nothing suggests that three things went wrong.'),
        dict(name='What the code hides', show='window', code=True, title='examples/pipeline.py, lines 15 to 35', body=excerpt(CODE, 15, 35), pace=60, time=10, marks=['except Exception:', 'except Exception as e:', 'return {"currency": "USD"}', 'return None', 'return 0.0'],
             text='<code>except Exception</code> catches whatever happens. One block replaces a missing file with defaults, one drops rows that can’t be read, and one prints a message without saying which row it means.'),
        dict(name='Run it with hushed', show='window', title='Terminal', file='hushed/run.txt', lines=(1, 17), pace=170, time=12, note=RAN, marks=['3 errors were swallowed', 'FileNotFoundError', 'JSONDecodeError', 'ValueError'],
             text='The script runs as before, and its output is the same. Then the report follows: three errors were swallowed, each with the lines where it was raised and caught.'),
        dict(name='Follow each error', show='pick', ask='Choose an error', time=12,
             text='Every entry leads to two lines of code: the one that failed, and the one that kept it quiet.',
             items=[found('FileNotFoundError', 'settings.json is missing', 15, 20, ['with open(path) as f:', 'except Exception:'], 'Raised in line 17, caught in line 19. The job went on with default settings, and nobody was told.'),
                    found('JSONDecodeError', 'A row can’t be read', 23, 27, ['return json.loads(row)', 'except Exception:'], 'Raised in line 25, caught in line 26. The row vanished: the job counted 3 records instead of 4.'),
                    found('ValueError', 'The price is “N/A”', 30, 35, ['return float(record["price"])', 'except Exception as e:'], 'Raised in line 32, caught in line 33. The price became 0, so the total is wrong.')]),
        dict(name='Stop a build', show='window', title='Terminal', file='hushed/ci.txt', pace=500, time=7, note='Exit code 3 means: the script finished, but errors were swallowed.', marks=['--fail-on-swallowed'],
             text='With <code>--fail-on-swallowed</code>, the exit code is no longer 0. An automatic build then fails instead of passing quietly.'),
        dict(name='How it listens', show='flow', time=10,
             text='Python 3.12 and newer can report what a program is doing. hushed listens there. It doesn’t rewrite your files and doesn’t need decorators.',
             nodes=[dict(id='script', at=(1, 1), icon='document', name='Your script', about='unchanged', text='It runs just as with python script.py.'),
                    dict(id='python', at=(2, 1), icon='code', name='Python', about='sys.monitoring', text='Reports when a function starts and ends, and when an exception is raised, caught, or passed on.'),
                    dict(id='engine', at=(3, 1), icon='terminal', name='hushed', about='written in Rust', text='Notes every exception that was caught and never raised again. This adds about 0.1 microseconds to each function call.'),
                    dict(id='rules', at=(2, 2), icon='search', name='The except block', about='read from your code', text='Decides whether an error was hidden or expected. A block for a specific type, such as KeyError, counts as expected.'),
                    dict(id='report', at=(3, 2), icon='chart', name='Report', about='text or JSON', text='Swallowed errors, time per function, and the functions that never ran.')],
             links=[('script', 'python'), ('python', 'engine'), ('rules', 'engine'), ('engine', 'report')]),
    ]),
    sections=[
        dict(kind='table', heading='What counts as swallowed?', text=f'An error counts as swallowed if a broad except block caught it and the program went on without it. These are the main cases, and the <a href="{REPO}/blob/main/docs/report.md#when-an-error-counts-as-swallowed" target="_blank" rel="noopener noreferrer">documentation has all rules</a>.', columns=['What the code does', 'hushed says'], rows=[
            ['except Exception: pass', 'Swallowed'],
            ['Prints or logs only the message', 'Swallowed, because the traceback is lost'],
            ['Quietly returns a default value', 'Swallowed'],
            ['A thread dies while the program goes on', 'Swallowed'],
            ['except KeyError, or another specific type', 'Caught on purpose'],
            ['Logs the error with its traceback, or raises it again', 'Caught on purpose'],
        ]),
        dict(kind='code', heading='Install it', text='hushed isn’t on PyPI yet, so pip builds it from the code on GitHub. That needs Python 3.12 or newer and <a href="https://rustup.rs" target="_blank" rel="noopener noreferrer">Rust</a>.', code='pip install git+https://github.com/GhoshSrinjoy/Hushed\nhushed run your_script.py', after='You can also write import hushed in the first line of a program. The report then appears whenever the program ends.'),
        dict(kind='questions', heading='Questions about swallowed exceptions', items=[
            ('What is a swallowed exception?', 'An error that some code caught without dealing with it. The typical case is try with except Exception: pass. The program goes on as if nothing had happened, and later a result is missing or wrong.'),
            ('Is try, except, pass always bad?', 'No. If you name the error you expect, such as FileNotFoundError, you have made a decision. The risk is in catching everything, because then a typo or a broken file disappears in the same way.'),
            ('Can’t a linter find this?', 'A linter finds the pattern in your code, but not which of these blocks really hid something in this run. hushed can do both: <code>hushed analyze src/</code> lists risky blocks without running anything.'),
            ('Does it slow the script down?', 'In the worst case, a function that did nothing but call itself 242,785 times took 0.033 seconds instead of 0.006. For a script that reads files or waits for a network, you won’t notice it.'),
            ('What does it miss?', 'Errors in other processes that your script starts, and errors that are caught inside C code, such as in hasattr().'),
            ('Does it work with older Python versions?', 'No. It relies on sys.monitoring, which came with Python 3.12.'),
        ]),
    ])
