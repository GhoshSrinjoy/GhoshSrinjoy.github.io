from walk import excerpt

REPO = 'https://github.com/GhoshSrinjoy/Hushed'
PYPI = 'https://pypi.org/project/hushed/'
CODE, SHOP, TESTS = 'hushed/pipeline.py.txt', 'hushed/shop.py.txt', 'hushed/test_shop.py.txt'
RAN = 'Real output of an example from the repository. hushed 0.3.0 from PyPI, Python 3.13.'


def found(name, about, first, last, marks, note):
    return dict(name=name, about=about, screen=dict(show='window', code=True, title=f'pipeline.py, lines {first} to {last}', body=excerpt(CODE, first, last), marks=marks, note=note))


PAGE = dict(
    title='hushed: Find the Exceptions Your Python Code Swallows',
    heading='<em>hushed.</em>', published='2026-12-24', updated='2026-12-25',
    intro='hushed runs a Python script or its tests and lists every error that was caught and kept quiet about: where it was raised, where it was caught, and what the except block did with it. Your code doesn’t change.',
    description='Find silent failures in Python: pip install hushed, run your script or your tests, and see every swallowed exception and the except block that hid it.',
    links=[('Get it on PyPI', PYPI), ('View on GitHub', REPO)],
    preview='The report of hushed: a script finished normally, but three errors were swallowed. Each is listed with the lines where it was raised and caught.',
    walk=dict(steps=[
        dict(name='A script that looks fine', show='window', title='Terminal', file='hushed/plain.txt', pace=420, time=7, note='Real output of an example from the repository.',
             text='A small data job. It prints one warning, says “done”, and exits with 0, the code for success. In fact, three things went wrong on the way.'),
        dict(name='What the code hides', show='window', code=True, title='examples/pipeline.py, lines 15 to 35', body=excerpt(CODE, 15, 35), pace=60, time=10, marks=['except Exception:', 'except Exception as e:', 'return {"currency": "USD"}', 'return None', 'return 0.0'],
             text='<code>except Exception</code> catches whatever happens. One block replaces a missing file with defaults, one drops rows that can’t be read, and one prints a message without saying which row it means.'),
        dict(name='Run it with hushed', show='window', title='Terminal', file='hushed/run.txt', lines=(1, 17), pace=170, time=12, note=RAN, marks=['3 errors were swallowed', 'FileNotFoundError', 'JSONDecodeError', 'ValueError'],
             text='Write <code>hushed run</code> instead of <code>python</code>. The output is the same, and then a report follows: three errors were swallowed, each with the lines where it was raised and caught.'),
        dict(name='Follow each error', show='pick', top=True, ask='Choose an error', time=12,
             text='Every entry leads to two lines of code: the one that failed, and the one that kept it quiet.',
             items=[found('FileNotFoundError', 'settings.json is missing', 15, 20, ['with open(path) as f:', 'except Exception:'], 'Raised in line 17, caught in line 19. The job went on with default settings, and nobody was told.'),
                    found('JSONDecodeError', 'A row can’t be read', 23, 27, ['return json.loads(row)', 'except Exception:'], 'Raised in line 25, caught in line 26. The row vanished: the job counted 3 records instead of 4.'),
                    found('ValueError', 'The price is “N/A”', 30, 35, ['return float(record["price"])', 'except Exception as e:'], 'Raised in line 32, caught in line 33. The price became 0, so the total is wrong.')]),
        dict(name='Check the tests, too', show='pick', top=True, ask='Choose what to see', time=15,
             text='A test only checks what your code returns. In this small shop, all three tests pass, although no customer ever gets a receipt. <code>pytest --hushed</code> shows what they missed.',
             items=[dict(name='The code', about='shop.py', screen=dict(show='window', code=True, title='examples/shop/shop.py, lines 11 to 23', body=excerpt(SHOP, 11, 23), marks=['"Thank you! You paid " + amount + " EUR."', 'except Exception:'], note='Line 12 adds a number to a text, so it fails every time. Lines 21 and 22 hide that.')),
                    dict(name='The tests', about='test_shop.py', screen=dict(show='window', code=True, title='examples/shop/test_shop.py', body=excerpt(TESTS, 1, 13), marks=['assert checkout("ada@example.com", [(4.5, 2)]) == 9.0'], note='The amount is right, so this test passes. It never asks about the receipt.')),
                    dict(name='The report', about='pytest --hushed', screen=dict(show='window', title='Terminal', file='hushed/pytest.txt', pace=170, marks=['1 error was swallowed (the tests passed)', 'TypeError', 'test_shop.py::test_checkout'], note=RAN))]),
        dict(name='Stop a build', show='window', title='Terminal', file='hushed/ci.txt', pace=500, time=9, note='Code 3 means that the script finished, but errors were swallowed. 1 is pytest’s code for a failed run.', marks=['--fail-on-swallowed', '--hushed-fail'],
             text='An automatic build can fail on swallowed errors instead of passing quietly. In an older project, you can accept the ones there are today, so that only new ones count.'),
        dict(name='How it listens', show='flow', time=10,
             text='Python 3.12 and newer can report what a program is doing. hushed listens there. It doesn’t rewrite your files and doesn’t need decorators.',
             nodes=[dict(id='script', at=(1, 1), icon='document', name='Your code', about='unchanged', text='Your script or your tests run just as usual. Threads and worker processes are watched, too.'),
                    dict(id='python', at=(2, 1), icon='code', name='Python', about='sys.monitoring', text='Reports when a function starts and ends, and when an exception is raised, caught, or passed on.'),
                    dict(id='engine', at=(3, 1), icon='terminal', name='hushed', about='written in Rust', text='Notes every exception that was caught and never raised again. This adds about 0.1 microseconds to each function call.'),
                    dict(id='rules', at=(2, 2), icon='search', name='The except block', about='read from your code', text='Decides whether an error was hidden or expected. A block for a specific type, such as KeyError, counts as expected.'),
                    dict(id='report', at=(3, 2), icon='chart', name='Report', about='text or JSON', text='Swallowed errors, time per function, and the functions that never ran. With pytest, also the test in which it happened.')],
             links=[('script', 'python'), ('python', 'engine'), ('rules', 'engine'), ('engine', 'report')]),
    ]),
    sections=[
        dict(kind='code', heading='Install it', text='You need Python 3.12 or newer, on Windows, Mac, or Linux. The download has about 1 MB, and no other packages come with it.', code='pip install hushed\nhushed run your_script.py\npytest --hushed', after='You can also write <code>import hushed</code> in the first line of a program. The report then appears whenever the program ends.'),
        dict(kind='table', heading='What counts as swallowed?', text=f'An error counts as swallowed if a broad except block caught it and the program went on without it. These are the main cases, and the <a href="{REPO}/blob/main/docs/report.md#when-an-error-counts-as-swallowed" target="_blank" rel="noopener noreferrer">documentation has all rules</a>.', columns=['What the code does', 'hushed says'], rows=[
            ['except Exception: pass', 'Swallowed'],
            ['Prints or logs only the message', 'Swallowed, because the traceback is lost'],
            ['Quietly returns a default value', 'Swallowed'],
            ['A thread or a worker process dies while the program goes on', 'Swallowed'],
            ['A background task fails, and nobody reads its result', 'Swallowed'],
            ['except KeyError, or another specific type', 'Caught on purpose'],
            ['Logs the error with its traceback', 'Caught on purpose'],
            ['raise HTTPException(404) in a web app', 'Caught on purpose, because the framework expects it'],
        ]),
        dict(kind='questions', heading='Questions about swallowed exceptions', items=[
            ('What is a swallowed exception?', 'An error that some code caught without dealing with it. The typical case is try with except Exception: pass. The program goes on as if nothing had happened, and later a result is missing or wrong.'),
            ('Is try, except, pass always bad?', 'No. If you name the error you expect, such as FileNotFoundError, you have made a decision. The risk is in catching everything, because then a typo or a broken file disappears in the same way.'),
            ('Can’t a linter find this?', 'A linter finds the pattern in your code, but not which of these blocks really hid something in this run. hushed can do both: <code>hushed analyze src/</code> lists risky blocks without running anything.'),
            ('Why do my tests pass although something is broken?', 'Often because an except block catches the error before the test can see it. <code>pytest --hushed</code> lists these errors, each with the test in which it happened. With <code>--hushed-fail</code>, the run fails.'),
            ('Can I accept an error that I know about?', f'Yes. Write <code># hushed: ignore</code> behind the except, or <a href="{REPO}/blob/main/docs/report.md#accepting-errors-you-know-about" target="_blank" rel="noopener noreferrer">save a list of today’s errors</a>. After that, only new ones count.'),
            ('Does it slow the program down?', f'You won’t notice it in a script that reads files or waits for a network. It starts about 3 milliseconds later. In the worst case, a function that did nothing but call itself 242,785 times took 0.029 seconds instead of 0.006. The documentation explains <a href="{REPO}/blob/main/docs/how-it-works.md" target="_blank" rel="noopener noreferrer">how it works in detail</a>.'),
            ('What does it miss?', 'Python scripts that your program starts with subprocess, but the report names them. Also errors that are caught inside C code, such as in hasattr().'),
            ('Does it work with older Python versions?', 'No. It relies on sys.monitoring, which came with Python 3.12.'),
            ('Is it free?', 'Yes. The code is on GitHub under the MIT license.'),
        ]),
    ])
