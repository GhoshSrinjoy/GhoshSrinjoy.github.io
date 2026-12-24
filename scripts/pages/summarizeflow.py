from walk import excerpt

REPO = 'https://github.com/GhoshSrinjoy/SummarizeFlow'
XIR = 'https://github.com/Xilinx/Vitis-AI/tree/master/src/vai_runtime/xir'


def summary(name, about, file, note=None):
    return dict(name=name, about=about, screen=dict(show='window', title=f'The summary of {name}', file=f'summarizeflow/{file}.txt', note=note))


PAGE = dict(
    title='SummarizeFlow: Summarize Text Files and Code With Ollama',
    heading='<em>SummarizeFlow.</em>', published='2026-12-24', updated='2026-12-24',
    intro='SummarizeFlow goes through a folder and has every file in it summarized by a model on your own computer. The result is a single file with the same folders as the original. It’s a quick way to get an overview of a project you don’t know yet.',
    description='Summarizes every file in a folder with Llama 3.1 in Ollama and saves the result as one JSON file. Your files stay on your computer. Free and open source.',
    links=[('View on GitHub', REPO)],
    preview='The path of a folder through SummarizeFlow: each file is read, summarized by a model, and saved.',
    walk=dict(steps=[
        dict(name='Choose a folder', show='picture', file='summarizeflow.webp', width=1200, height=405, focus=(0, 50), zoom=2.2, wide=True, time=9, note='The real window before a run.',
             alt='A dark window with the name SummarizeFlow, a field for the path of a folder, and a button to start.',
             text='The app opens in your browser but runs on your computer. Type in the path of a folder and press the button.',
             spots=[(40, 56.5, 'Your folder', 'All folders inside it are included.'),
                    (22, 77.5, 'Start', 'Afterward, each summary appears here as soon as it’s ready.')]),
        dict(name='Every file goes to the model', show='flow', time=13,
             text='First, the app reads all the files. Then the model gets them one after the other. No file leaves your computer.',
             nodes=[dict(id='folder', at=(1, 1), icon='folder', name='Your folder', text='Text, code, settings: every file is read as text.'),
                    dict(id='app', at=(2, 1), icon='document', name='One file', about='at a time', text='The app asks for a summary of this file alone.'),
                    dict(id='model', at=(3, 1), icon='chip', name='Llama 3.1', about='in Ollama', text='Runs on your computer and writes the summary.'),
                    dict(id='page', at=(3, 2), icon='clock', name='Progress', about='in the browser', text='Shows the summary, the time so far, and how many files are left.'),
                    dict(id='json', at=(2, 2), icon='layers', name='output.json', about='at the end', text='All summaries in one file, sorted into the same folders.')],
             links=[('folder', 'app'), ('app', 'model'), ('model', 'page'), ('page', 'json')]),
        dict(name='The request is one sentence', show='window', code=True, title='agents/summarizer.py, lines 8 to 16', body=excerpt('summarizeflow/summarizer.py.txt', 8, 16), time=10, marks=['llama3.1', 'temperature=0', 'Summarize the following content:'],
             text='The model gets this sentence and the content of the file, nothing else. With a temperature of 0, it always chooses the most likely word.'),
        dict(name='Read the summaries', show='pick', ask='Choose a file', time=18,
             text=f'These are real results for <a href="{XIR}" target="_blank" rel="noopener noreferrer">XIR</a>, a part of AMD’s Vitis AI with 118 files. The last one shows a limit.',
             items=[summary('README.md', 'The introduction', 'readme'),
                    summary('cmake.sh', 'A script', 'cmake', 'It found all the options of the script.'),
                    summary('cmd_svg.cpp', 'A small program', 'cmd_svg'),
                    summary('.gitignore', 'A list of patterns', 'gitignore'),
                    summary('demo.png', 'A picture', 'demo_png', 'The app reads pictures as text, too. The model notices that something is off.')]),
        dict(name='Use the result', show='window', code=True, title='output.json, 6 of 118 files', file='summarizeflow/output.json.txt', time=12, marks=['"test"', '"tools"'], note='The summaries are cut here. The file has them in full.',
             text='The summaries end up in one JSON file. A folder in it contains the summaries of its files, so you can look up any part or pass it on to another program.'),
    ]),
    sections=[
        dict(kind='code', heading='Start it', text='You need Python and <a href="https://ollama.com/download" target="_blank" rel="noopener noreferrer">Ollama</a>.', code='git clone https://github.com/GhoshSrinjoy/SummarizeFlow.git\ncd SummarizeFlow\nollama pull llama3.1\npip install streamlit networkx "langchain<0.4" "langchain-community<0.4"\nstreamlit run main.py', after='The numbers matter: with the current versions of LangChain, the app doesn’t start.'),
        dict(kind='questions', heading='Questions about summarizing files', items=[
            ('Can I summarize a whole codebase on my own computer?', 'Yes, file by file. That works with a small model, because it only has to read one file at a time. The summaries don’t say how the files depend on each other.'),
            ('Which folders should I choose?', 'One that contains mostly text and code. The app doesn’t leave anything out, so avoid folders with pictures, downloaded packages, or the hidden folder <code>.git</code>.'),
            ('How long does it take?', 'That depends on your computer and on the number of files, because they are processed one after the other. The window shows the time so far.'),
            ('Can I use another model?', 'Yes. Load it with <code>ollama pull</code> and change the name in line 9 of <code>agents/summarizer.py</code>.'),
            ('Is it free?', 'Yes. The code is on GitHub under the MIT license.'),
        ]),
    ])
