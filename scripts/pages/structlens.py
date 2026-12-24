REPO = 'https://github.com/GhoshSrinjoy/Json-Visualizer'
RAN = 'Real output of StructLens 2.1.0 for a test file from its repository.'


def types(name, language, first, last):
    return dict(name=name, screen=dict(show='window', code=True, title=f'users.json as {name}', file=f'structlens/types-{language}.txt', lines=(first, last), note=RAN))


PAGE = dict(
    title='StructLens: JSON Visualizer and Code Flow Charts for VS Code',
    heading='<em>StructLens.</em>', published='2026-12-24', updated='2026-12-24',
    intro='StructLens is a VS Code extension that shows how things are built: data files as graphs and tables, functions as flow charts, and whole repositories as maps. The same views exist in the terminal and for AI agents.',
    description='A VS Code extension that draws JSON, YAML, CSV, and Excel files as graphs, functions as flow charts, and repositories as maps. Free and open source.',
    links=[('View on GitHub', REPO)],
    preview='StructLens shows a JSON file as a graph: cards for objects and lists, with labeled lines between them.',
    walk=dict(steps=[
        dict(name='Open a data file', show='picture', file='structlens-graph.webp', width=1600, height=900, focus=(0, 35), zoom=2.6, time=12,
             alt='A JSON file as a graph. Cards for the theme, the owner, a session, and three users hang on the main card, and a panel on the right explains the selected value.',
             text='JSON, YAML, XML, TOML, CSV, and Excel files open as a graph, a tree, a table, a schema, or plain text. Press <code>Ctrl+Alt+V</code> in any of them.',
             spots=[(22.6, 31, 'A card for each object', 'With its values inside. A dot at the edge opens what lies below.'),
                    (24, 59.8, 'Named lines', 'Every line carries the key it leads to.'),
                    (38.8, 14.2, 'Colors', 'Color values get a small sample. Links to images show the image when you point at them.'),
                    (86, 30.2, 'Inspector', 'Explains the selected value. Here it is a sign-in token, decoded, with the date it expired.'),
                    (72.4, 2.6, 'Search', 'Finds keys and values. Start with $ to use JSONPath, a query language for JSON.')]),
        dict(name='Find what is wrong', show='picture', file='structlens-validate.webp', width=1600, height=900, focus=(75, 60), zoom=2.6, time=10,
             alt='The same graph with four schema errors. Wrong values are red, their cards have a red outline, and a list on the right names each error.',
             text='If the file names a JSON Schema, a description of what it should look like, StructLens checks it on opening and marks every error where it is.',
             spots=[(15, 6.4, 'Error count', 'Four things don’t match the schema.'),
                    (43.6, 19.4, 'The value', 'This color is written as rgb(), but the schema wants six digits after a #.'),
                    (87.4, 58.6, 'The list', 'Every error with its place in the file and what was expected.')]),
        dict(name='See what changed', show='picture', file='structlens-compare.webp', width=1600, height=760, focus=(0, 40), zoom=2.8, time=10,
             alt='Two versions of a JSON file compared: a changed version number, a changed color, one entry added, one removed, and one moved.',
             text='Compare two files by their content instead of line by line. The order of keys and the formatting don’t count.',
             spots=[(23.4, 9.2, 'Summary', 'Two entries added, one removed, three changed, and one moved.'),
                    (23.8, 17.3, 'Even the type', 'The version was text and is now a number.'),
                    (14.8, 41.3, 'Moved, not changed', 'List entries are matched by their id, so a new order isn’t reported as new content.')]),
        dict(name='Turn it into types', show='pick', ask='Choose a language', time=12,
             text='StructLens reads all 60 users in the file and writes the matching types: which fields can be empty, and which values occur.',
             items=[types('TypeScript', 'typescript', 25, 39), types('Python', 'python', 22, 37), types('Go', 'go', 27, 41), types('Rust', 'rust', 30, 46)]),
        dict(name='Follow a function', show='picture', file='structlens-flow.webp', width=1376, height=826, focus=(75, 25), zoom=2.6, time=12,
             alt='Source code on the left and its flow chart on the right, with diamonds for decisions, a loop, and a path for errors.',
             text='Put the cursor into a function and press <code>Ctrl+Alt+F</code>. This works for 11 languages, among them Python, TypeScript, Java, and C++.',
             spots=[(16, 19.7, 'Your cursor', 'The matching box lights up. Click a box to get to its line.'),
                    (85.6, 22.2, 'Decisions', 'Each if becomes a diamond with a yes and a no.'),
                    (94.4, 35.2, 'Loops', 'A dashed line leads back to the start of the loop.'),
                    (89.6, 65.4, 'Errors', 'What happens if something fails has a path of its own.'),
                    (74.4, 5.7, 'Complexity', 'The number of independent paths through the function. A high one is harder to test.')]),
        dict(name='Map a repository', show='pick', ask='Choose a map', time=10,
             text='Two of the views for a whole project, here StructLens’s own code.',
             items=[dict(name='Size of each file', about='Treemap', screen=dict(show='picture', file='structlens-treemap.webp', width=994, height=790, zoom=1.7, alt='A treemap: every file is a rectangle, sized by its number of lines and colored by language.', note='The larger the rectangle, the more lines. The color shows the language.')),
                    dict(name='Who needs whom', about='Dependencies', screen=dict(show='picture', file='structlens-deps.webp', width=1074, height=740, zoom=2, focus=(0, 75), alt='Folders as boxes with lines for their imports. Four boxes are connected in a red circle.', note='Red lines are folders that need each other in a circle. Such code is hard to take apart.'))]),
        dict(name='Ask from the terminal', show='window', title='Terminal', file='structlens/terminal.txt', pace=170, time=11, note='Real output of StructLens 2.1.0 in its own repository.', marks=['7 matches', 'import cycles (1):'],
             text='Everything also works without the window. AI agents such as Claude Code, Codex, and Copilot use the same 18 tools, and none of them can change a file.'),
    ]),
    sections=[
        dict(kind='table', heading='What it can open', columns=['You have', 'You get'], rows=[
            ['JSON, YAML, XML, HTML, TOML, CSV, Excel, INI, or .env', 'Graph, tree, table, schema, types, and comparison'],
            ['A function in TypeScript, JavaScript, Python, Java, C#, Go, Rust, C, C++, Ruby, or PHP', 'Flow chart, the path of each value, and who calls whom'],
            ['Code in about 24 other languages, such as Kotlin or Swift', 'An outline of classes and functions'],
            ['A folder or a repository', 'File tree, treemap, dependencies, and statistics'],
        ]),
        dict(kind='code', heading='Install it', text='You build the extension once from the code on GitHub. That needs Node.js, Git, and VS Code 1.101 or newer.', code='git clone https://github.com/GhoshSrinjoy/Json-Visualizer.git\ncd Json-Visualizer\nnpm ci\nnpm run package\ncode --install-extension structlens-2.1.0.vsix', after='To connect an AI agent, run “StructLens: Connect AI Agents (MCP)…” from the Command Palette and pick yours.'),
        dict(kind='questions', heading='Questions about StructLens', items=[
            ('How do I visualize a JSON file in VS Code?', 'Open the file and press <code>Ctrl+Alt+V</code>, or <code>Cmd+Alt+V</code> on a Mac. The graph appears beside the text, and a click on a card shows its lines.'),
            ('Can it open very large files?', 'Its JSON parser reads about 300 MB a second, so a file of 100 MB takes about a third of a second. Choose Open With and then StructLens Visualizer, which skips the text editor.'),
            ('Can I edit the file in the graph?', 'Yes, for JSON and YAML. Only the part you change is written, so comments and formatting stay, and Undo works as usual.'),
            ('Are my files uploaded?', 'No. The work happens on your computer. StructLens only goes online to load a schema that your file links to, or an image when you point at its link.'),
            ('Which AI agents can use it?', 'GitHub Copilot, Claude Code, Codex, Cursor, Gemini CLI, Windsurf, Claude Desktop, and every other program that supports MCP. They only reach the folders you have opened.'),
            ('Is it free?', 'Yes. The code is on GitHub under the MIT license.'),
        ]),
    ])
