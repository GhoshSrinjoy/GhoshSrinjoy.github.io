REPO = 'https://github.com/GhoshSrinjoy/ChatRoom'
MADE_UP = 'An example conversation from the project’s documentation.'
YOU = dict(icon='document', name='You')


def way(name, about, nodes, links, note, used=None):
    return dict(name=name, about=about, screen=dict(show='flow', nodes=nodes, links=links, note=note, used=used))


PAGE = dict(
    title='Chatroom: Use Claude Code, Codex, and Copilot Together',
    heading='<em>Chatroom.</em>', published='2026-12-24', updated='2026-12-24',
    intro='Chatroom is a VS Code extension that puts Claude Code, Codex, GitHub Copilot, and Gemini into one conversation with you. They read each other’s messages, share the work, and check each other’s results.',
    description='A VS Code extension that puts Claude Code, Codex, GitHub Copilot, and Gemini into one chat. They share the work, check each other, and ask before they act.',
    links=[('Download the extension', REPO + '/releases/latest'), ('View on GitHub', REPO)],
    preview='Chatroom in VS Code: one agent leads and has written a plan in which three others work side by side.',
    walk=dict(steps=[
        dict(name='Ask the room', show='picture', file='chatroom-plan.webp', width=1800, height=1080, focus=(0, 50), zoom=2.5, note=MADE_UP, time=12,
             alt='A chat with four agents. After a request to review some code, the lead has written a plan: three steps side by side and a fourth that builds on them.',
             text='You write one message. The lead, here Claude, makes a plan and gives each agent a part of the work.',
             spots=[(49.5, 13.8, 'The agents', 'One button for each. The star marks the lead.'),
                    (76, 30.3, 'Your message', 'Every agent in the room gets to see it.'),
                    (24, 54.2, 'Side by side', 'Three agents start at the same time, each with its own question.'),
                    (86.4, 57.7, 'Progress', 'One is done, two are still working.'),
                    (17.4, 78, 'The next stage', 'Starts when the first one is finished, and gets its results.')]),
        dict(name='Choose how they work together', show='pick', ask='Choose a way', time=15,
             text='Working under a lead is only one way. You can switch at any time.',
             items=[
                 way('Team', 'The lead shares out the work', [
                     dict(YOU, id='you', at=(1, 2), text='You write one message.'),
                     dict(id='lead', at=(2, 2), icon='network', name='Lead', text='Answers simple questions alone. For larger ones, it makes a plan.'),
                     dict(id='a', at=(3, 1), icon='terminal', name='Codex', text='Works on its step and sees only the results it needs.'),
                     dict(id='b', at=(3, 2), icon='terminal', name='Copilot', text='Works at the same time as the others.'),
                     dict(id='c', at=(3, 3), icon='terminal', name='Gemini', text='Works at the same time as the others.'),
                     dict(id='answer', at=(2, 3), icon='check', name='Answer', text='The lead puts the results together.')],
                     [('you', 'lead'), ('lead', 'a'), ('lead', 'b'), ('lead', 'c'), ('lead', 'answer')], 'The default. Independent steps run side by side.'),
                 way('Your own team', 'Stages in a fixed order', [
                     dict(YOU, id='you', at=(1, 1), text='You write one message.'),
                     dict(id='lead', at=(2, 1), icon='network', name='Claude', about='leads', text='Sets up the work for the stages after it.'),
                     dict(id='draft', at=(3, 1), icon='code', name='Codex', about='drafts', text='Writes the code.'),
                     dict(id='check', at=(3, 2), icon='search', name='Claude, Gemini', about='review', text='Two agents can share a stage and answer together.'),
                     dict(id='answer', at=(2, 2), icon='check', name='Answer', about='by the lead', text='The lead can write the final answer.')],
                     [('you', 'lead'), ('lead', 'draft'), ('draft', 'check'), ('check', 'answer')], 'This is the template “Lead, draft, review”. You choose the stages and who works in them.'),
                 way('Relay', 'One after the other', [
                     dict(YOU, id='you', at=(1, 1), text='You write one message.'),
                     dict(id='a', at=(2, 1), icon='terminal', name='Codex', text='Answers first.'),
                     dict(id='b', at=(3, 1), icon='terminal', name='Claude', text='Reads the first answer and adds to it.'),
                     dict(id='c', at=(3, 2), icon='terminal', name='Copilot', text='Reads both answers.')],
                     [('you', 'a'), ('a', 'b'), ('b', 'c')], 'Each agent builds on the answers before it.'),
                 way('Parallel', 'All at once', [
                     dict(YOU, id='you', at=(1, 2), text='You write one message.'),
                     dict(id='a', at=(3, 1), icon='terminal', name='Codex', text='Doesn’t see the other answers of this round.'),
                     dict(id='b', at=(3, 2), icon='terminal', name='Claude', text='Doesn’t see the other answers of this round.'),
                     dict(id='c', at=(3, 3), icon='terminal', name='Copilot', text='Doesn’t see the other answers of this round.')],
                     [('you', 'a'), ('you', 'b'), ('you', 'c')], 'Good for independent opinions. In the next round, everyone sees every answer.'),
                 way('Just one', '@Claude and your message', [
                     dict(YOU, id='you', at=(1, 2), text='Start the message with @ and a name.'),
                     dict(id='a', at=(3, 1), icon='terminal', name='Codex', text='Stays quiet.'),
                     dict(id='b', at=(3, 2), icon='terminal', name='Claude', text='Only this agent answers. The others read along later.'),
                     dict(id='c', at=(3, 3), icon='terminal', name='Copilot', text='Stays quiet.')],
                     [('you', 'b')], 'Agents can hand over in the same way, by starting a line with @ and a name.', used=['you', 'b']),
             ]),
        dict(name='Allow or deny', show='picture', file='chatroom-approvals.webp', width=840, height=890, focus=(0, 40), zoom=1.15, note=MADE_UP, time=11,
             alt='Two cards ask for permission: one agent wants to run the tests, another wants to change a file and shows the exact lines.',
             text='An agent that wants to run a command or change a file asks you first. If nobody answers within five minutes, the request is denied.',
             spots=[(60.4, 31.4, 'The exact command', 'You see what will run before it runs.'),
                    (64.5, 44, 'Your answer', 'Allow it once, for the whole session, or not at all.'),
                    (88, 71, 'The exact change', 'Red lines go, green lines come.'),
                    (81.6, 44, 'Time left', 'After that, the answer is no.')]),
        dict(name='Check the changes', show='picture', file='chatroom-changes.webp', width=840, height=1050, focus=(0, 75), zoom=1.15, note=MADE_UP, time=11,
             alt='After two agents have worked, a card lists four changed files and offers buttons to review, apply, keep, or discard the changes.',
             text='If you like, each agent works in its own copy of the project. Then they can’t overwrite each other, and nothing reaches your folder until you say so.',
             spots=[(57.6, 65, 'All changes together', 'Chatroom combines the copies of all agents.'),
                    (15.3, 85.2, 'Look first', 'Shows every changed line.'),
                    (40.4, 85.2, 'Take them over', 'Writes the changes into your files, but doesn’t commit them.'),
                    (69.7, 85.2, 'Decide later', 'Keeps the result as a branch in Git.')]),
        dict(name='Get one answer', show='picture', file='chatroom-answer.webp', width=1800, height=1414, focus=(0, 85), zoom=2.4, note=MADE_UP, time=10,
             alt='The answers of four agents, and below them the final answer of the lead with three fixes in order of priority.',
             text='At the end, the lead checks what the others found and writes one answer that says who contributed what.',
             spots=[(53.6, 10.5, 'The task', 'What the lead asked this agent to do.'),
                    (78, 70.3, 'The check', 'The lead compared the findings with the code before using them.'),
                    (25.2, 82.1, 'The answer', 'Three fixes, the most important first.')]),
    ]),
    sections=[
        dict(kind='table', heading='What each agent may do', text='You set this for every agent on its own. The agents’ programs enforce it, not just the prompt.', columns=['Level', 'What happens'], rows=[
            ['Plan', 'The agent reads and suggests. It can’t change anything'],
            ['Ask, the default', 'Changes and commands need your OK'],
            ['Auto-edit', 'The agent may change files in your project. Other commands still ask, or run without access to the network'],
            ['Full access', 'Nothing asks. You have to allow this level in the settings first'],
        ]),
        dict(kind='steps', heading='Set it up', items=[
            ('Install the extension', f'Download the .vsix file from the <a href="{REPO}/releases/latest" target="_blank" rel="noopener noreferrer">latest release</a>. In VS Code 1.106 or newer, run “Extensions: Install from VSIX…” and choose it.'),
            ('Have at least one agent', 'Chatroom finds Claude Code, Codex, the Copilot CLI, and the Gemini CLI if they are installed and signed in. Local models work through Ollama.'),
            ('Open the room', 'Open a folder that you trust and run “Chatroom: Open Room”.'),
        ]),
        dict(kind='questions', heading='Questions about using agents together', items=[
            ('Can Claude Code and Codex work together?', 'Yes. In Chatroom, both are in the same conversation. One can write the code while the other reviews it, and each reads what the other said.'),
            ('Do I need API keys?', 'No. Chatroom starts the programs you are already signed in to, with your own plans. It has no field for keys, no server, and no tracking.'),
            ('Does it use more of my quota?', 'Yes, because every agent that answers uses its own plan. Each turn only sends an agent what is new to it, and the usage panel shows the tokens of each one.'),
            ('What if one agent has reached its limit?', 'Chatroom says so and goes on with the others. In a team, another agent takes over the step.'),
            ('Can agents run code safely?', 'There is an optional sandbox. It runs a command in a Docker container that is thrown away afterwards, on a copy of your folder and without network, and asks you before every run.'),
            ('Which documents can they read?', 'PDF and Word files, text, and pictures. Scanned pages are read by a local model in Ollama, and all agents can search in them.'),
            ('Does Gemini work with every account?', 'No. Since June 2026, Google only accepts the Gemini CLI with a paid API key or a Gemini Code Assist license.'),
        ]),
    ])
