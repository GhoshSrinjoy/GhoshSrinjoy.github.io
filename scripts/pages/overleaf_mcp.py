from walk import recorded

SHOT = dict(show='picture', width=1680, height=925)
# What an assistant reads about a tool: "## name" and then its description.
TOOLS = dict(part.split('\n', 1) for part in recorded('overleaf-mcp/tools.txt').strip()[3:].split('\n## '))


def tool(name, about, *marks):
    return dict(name=name, about=about, screen=dict(show='window', title=name, body=TOOLS[name], marks=marks, pace=140))


PAGE = dict(
    title='Overleaf MCP: Connect AI Assistants to Overleaf',
    heading='Overleaf <em>MCP.</em>', published='2026-12-23', updated='2026-12-24',
    intro='Overleaf MCP connects AI assistants to your Overleaf projects. They can search, read, edit, and compile your LaTeX live, from VS Code or any app that speaks the Model Context Protocol. It is free and open source, and it works on every Overleaf plan, including the free one.',
    description='Let Claude, Codex, Copilot, and other AI assistants search, edit, and compile your Overleaf projects. Free and open source, and it works on every Overleaf plan.',
    links=[('Get the latest release', 'https://github.com/GhoshSrinjoy/Overleaf-mcp/releases/latest'), ('View on GitHub', 'https://github.com/GhoshSrinjoy/Overleaf-mcp')],
    preview='VS Code with a list of Overleaf projects, a LaTeX file, and its compiled PDF side by side.',
    walk=dict(steps=[
        dict(SHOT, name='Your paper in VS Code', file='overleaf-mcp.webp', focus=(0, 30), zoom=2.3, time=15,
             alt='VS Code with a panel of Overleaf projects on the left, a LaTeX file open in the middle, and its compiled PDF on the right.',
             text='The extension opens your Overleaf projects like local files. You type, save, and see the PDF beside your text.',
             spots=[(16.5, 19, 'Your projects', 'Everything you can open on Overleaf, shared projects included.'),
                    (37.5, 56.4, 'The text', 'Saving sends your change to Overleaf. What co-authors type shows up here.'),
                    (64, 10.5, 'Recompile', 'Overleaf compiles the project, so you don’t need LaTeX on your computer.'),
                    (79.5, 42, 'The PDF', 'A double-click leads back to the place in the text.')]),
        dict(name='How it reaches Overleaf', show='flow', time=15,
             text='A small program on your computer keeps the connection to Overleaf. You in VS Code and your AI assistant both work through it, on the same project.',
             nodes=[dict(id='assistant', at=(1, 1), icon='message', name='AI assistant', about='over MCP', text='Claude Code, Codex, GitHub Copilot, Gemini CLI, Cursor, and others.'),
                    dict(id='code', at=(1, 2), icon='code', name='VS Code', about='with the extension', text='For your own work on the text.'),
                    dict(id='server', at=(2, 1), icon='gear', name='Overleaf MCP', about='on your computer', text='Offers 21 tools, for example to read, search, edit, and compile.'),
                    dict(id='session', at=(2, 2), icon='lock', name='Your sign-in', about='on your computer', text='You log in on the normal Overleaf page. Signing out ends it.'),
                    dict(id='overleaf', at=(3, 1), icon='document', name='Overleaf', about='your real project', text='Not a copy that you’d have to keep up to date.'),
                    dict(id='authors', at=(3, 2), icon='user', name='Co-authors', about='in their browser', text='They see every change right away and can keep on typing.')],
             links=[('assistant', 'server'), ('code', 'server'), ('session', 'server'), ('server', 'overleaf'), ('overleaf', 'authors')]),
        dict(name='What the assistant reads', show='pick', ask='Choose a tool', time=18,
             text='An assistant gets a short description of each tool and decides on its own which one fits your request.',
             items=[tool('edit_file', 'Change the text', 'live', 'merged, not overwritten', 'tracked changes'),
                    tool('compile', 'Find the errors', 'warnings with file:line'),
                    tool('read_file', 'Read along', 'always the latest content'),
                    tool('grep', 'Search all projects', 'one or many', 'file:line'),
                    tool('history', 'Who changed what', 'versions, authors,')]),
        dict(SHOT, name='An error leads to its line', file='overleaf-mcp-errors.webp', focus=(40, 60), zoom=2.3, time=14,
             alt='VS Code with a compile error. The line with the wrong command is underlined in red, and the error is listed below it.',
             text='LaTeX errors are often hard to find. Here, a click on the error opens the line that caused it. An assistant gets the same information and can suggest the correction.',
             spots=[(47, 75.7, 'The list', 'VS Code shows LaTeX errors like any other problem.'),
                    (38.4, 55.6, 'The line', 'Someone typed \\reff instead of \\ref.'),
                    (77, 11.6, 'Beside the PDF', 'The same error, with a link to its line.')]),
        dict(SHOT, name='From the PDF to the text', file='overleaf-mcp-synctex.webp', focus=(60, 45), zoom=2.3, time=12,
             alt='A paragraph is highlighted in the PDF on the right, and the same paragraph in the LaTeX file on the left.',
             text='You found a typo in the PDF? Double-click it, and the editor jumps to the place in the LaTeX file.',
             spots=[(81.5, 34, 'In the PDF', 'Double-click any sentence.'), (44, 47.6, 'In the text', 'Its LaTeX is selected, ready to change.')]),
        dict(show='picture', name='Connect your assistants', file='overleaf-mcp-connect.webp', width=1680, height=960, focus=(50, 0), zoom=2, time=12,
             alt='A menu in VS Code with a list of AI assistants to connect, among them Claude Code, Codex, GitHub Copilot, and Gemini.',
             text='One menu finds the assistants on your computer and connects them. You don’t have to edit any settings yourself.',
             spots=[(35.3, 6.7, 'All at once', 'Or choose a single one from the list.'), (51.5, 31.6, 'Any other app', 'Copy the settings for every app that speaks MCP.')]),
    ]),
    sections=[
        dict(kind='cards', heading='What it does', items=[
            ('Live editing', 'Files open straight from Overleaf. Saving pushes your change, and edits from co-authors or an assistant show up as they happen.'),
            ('The PDF beside the source', 'Compile on Overleaf and read the result in a VS Code tab. Errors link to their line, and a double-click in the PDF opens the source behind it.'),
            ('Edits you can review', 'In suggest mode, an assistant’s edits arrive as tracked changes for you to accept or reject.'),
            ('Search made for papers', 'Find exact text across projects, rank passages by topic, or walk an outline that follows every included file.'),
            ('Local folder sync', 'Mirror a project in a folder so git and local LaTeX builds work on real files. Edits on both sides are merged.'),
            ('No paid plan needed', 'You sign in on the normal Overleaf page. There is no Git integration to buy and no token to create for each project.'),
        ]),
        dict(kind='table', heading='How it compares with Overleaf’s own MCP server', text='Overleaf has a server of its own, and it is the simpler choice if you have a paid plan and only work on projects you own. This is how the two differ, according to <a href="https://docs.overleaf.com/integrations-and-add-ons/overleaf-mcp" target="_blank" rel="noopener noreferrer">Overleaf’s documentation</a> on December 24, 2026.', columns=['', 'This project', 'Overleaf’s server'], rows=[
            ['Overleaf plan', 'Any plan, including free', 'Individual premium plans: Student, Standard, and Pro'],
            ['Works with', 'Claude, Codex, GitHub Copilot, Gemini CLI, Cursor, Windsurf, and other apps that speak MCP', 'Claude, ChatGPT, Codex, and Antigravity. Other apps are turned away'],
            ['Projects', 'Every project you can open, shared ones too', 'Projects you own, up to 10 in a list'],
            ['Search', 'Exact text and ranked passages across all projects', 'No search tool'],
            ['Edits to review', 'Suggest mode records them as tracked changes', 'Tracked changes while you are in Reviewing mode'],
            ['History', 'Who changed what, and the difference between two versions', 'No history tool'],
            ['Images', 'Can be read, uploaded, and downloaded', 'Can’t be fetched'],
            ['Set-up', 'A VS Code extension, or one file on your computer', 'A web address, nothing to install'],
            ['Made by', 'An independent open-source project', 'Overleaf'],
        ]),
        dict(kind='steps', heading='Set it up in VS Code', items=[
            ('Install', 'Download overleaf-mcp.vsix from the latest release. In VS Code, open the Extensions view, then the … menu, and choose Install from VSIX.'),
            ('Sign in', 'Click the Overleaf icon in the activity bar and choose Sign in. Log in on the Overleaf page that opens, and your projects appear in the panel.'),
            ('Connect an assistant', 'Open the panel menu and choose Connect an AI Client. It can set up Claude Code, Codex, GitHub Copilot, Gemini CLI, Cursor, Windsurf, and Claude Desktop, one at a time or all at once.'),
        ]),
        dict(kind='code', heading='Or run it without VS Code', text='The server is also a single file that needs only Node.js 20 or newer. Download overleaf-mcp.js from the latest release, then add it to your assistant. For Claude Code on macOS or Linux:', code='claude mcp add --scope user overleaf -- node ~/.overleaf-mcp/server/overleaf-mcp.js', after='The README has the same line for Windows and for the other assistants, plus Docker and self-hosted Overleaf servers.'),
        dict(kind='table', heading='What an assistant can do', text='The server offers 21 tools. These are the ones you’ll notice most.', columns=['Tool', 'What it does'], rows=[
            ['list_projects', 'Lists all your projects with their owner, access, and last update'],
            ['read_file', 'Reads a file as it is right now, including what a co-author is typing'],
            ['grep, search', 'Finds exact text or ranked passages across one, several, or all projects'],
            ['get_outline, get_section', 'Shows the chapter structure and pulls out one section by its title'],
            ['edit_file', 'Makes exact edits live, or as tracked changes in suggest mode'],
            ['compile', 'Compiles on Overleaf and reports errors by file and line'],
            ['history, history_diff', 'Shows who changed what, and the difference between two versions'],
        ]),
        dict(kind='text', heading='What is an MCP server?', paragraphs=[
            'MCP stands for <a href="https://modelcontextprotocol.io/" target="_blank" rel="noopener noreferrer">Model Context Protocol</a>, an open standard that connects AI assistants to other programs. An MCP server is a small program that offers tools, such as “read this file” or “compile this project”. The assistant decides when to use one and gets the result back.',
            'The tools here act on your Overleaf projects. So you can ask an assistant to fix a compile error, find every place where a term is used, or suggest a shorter abstract, and it works in the real project. Nobody has to copy LaTeX into a chat and back.',
        ]),
        dict(kind='text', heading='Good to know', paragraphs=[
            'The server uses your own Overleaf session, stored on your computer. Signing out ends it.',
            'Overleaf MCP is an independent open-source project under the MIT license. It isn’t made by Overleaf.',
        ]),
    ])
