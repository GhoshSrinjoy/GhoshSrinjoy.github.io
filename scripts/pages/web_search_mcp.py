from walk import excerpt

REPO = 'https://github.com/GhoshSrinjoy/Web_search_mcp'
CODE = 'web-search-mcp/research_server.py.txt'

PARTS = [
    dict(id='you', at=(1, 1), icon='message', name='You', text='You ask in the terminal, or in another program that supports MCP.'),
    dict(id='model', at=(1, 2), icon='chip', name='Model', about='in Ollama', text='Decides which tool it needs, and writes the answer from what comes back.'),
    dict(id='tools', at=(2, 2), icon='gear', name='Tools', about='over MCP', text='MCP is a common standard that lets a model use tools.'),
    dict(id='search', at=(3, 1), icon='search', name='SearXNG', about='search', text='Asks several search engines at once, among them Google, DuckDuckGo, Brave, and Startpage, and combines their results.'),
    dict(id='read', at=(3, 2), icon='document', name='Reader', about='Trafilatura', text='Opens a page and keeps only its main text.'),
    dict(id='memory', at=(3, 3), icon='database', name='Memory', about='ChromaDB', text='A database that finds texts by their meaning.'),
]


def tool(name, about, parts, note):
    return dict(name=name, about=about, screen=dict(show='flow', nodes=PARTS, links=[('you', 'model'), ('model', 'tools')] + [('tools', p) for p in parts], used=['you', 'model', 'tools', *parts], note=note))


PAGE = dict(
    title='Web Search MCP: Web Search for Ollama With SearXNG',
    heading='Web Search <em>MCP.</em>', published='2026-12-24', updated='2026-12-24',
    intro='Web Search MCP gives a language model on your own computer a web search and a memory. It searches through your own copy of SearXNG, reads the pages it finds, and saves them in a local database for later questions. You need no account and no API key.',
    description='Gives a model in Ollama web search through your own SearXNG. It reads the pages and remembers them in a local database. Open source, no API key needed.',
    links=[('View on GitHub', REPO)],
    preview='How the memory works: a web page is cut into pieces and stored as numbers, and a question finds the best matches.',
    walk=dict(steps=[
        dict(name='The model picks a tool', show='pick', ask='Choose a tool', time=18,
             text='A model knows nothing about today and can’t open a web page. Here it gets seven tools and decides itself which one fits your question. These are the main ones.',
             items=[tool('web_search', 'Search', ['search'], 'The model gets titles, addresses, and short descriptions.'),
                    tool('extract_content', 'Read one page', ['read'], 'The model gets the text of the page without its menus.'),
                    tool('research_query', 'Search, read, and save', ['search', 'read', 'memory'], 'Reads up to three pages at the same time. This is the tool for larger questions.'),
                    tool('rag_search', 'Look in the memory', ['memory'], 'Searches only what was saved earlier.'),
                    tool('smart_answer', 'Memory first, then the web', ['memory', 'search', 'read'], 'Goes to the web only if the memory isn’t enough.')]),
        dict(name='It looks in the memory first', show='window', code=True, title='research_server.py, shortened', body=excerpt(CODE, 97, 101) + '\n  ⋮\n' + excerpt(CODE, 112, 122), time=15, marks=['rag_search', 'similarity_scores[0] > 0.75', 'web_search'],
             text='This is the rule in <code>smart_answer</code>. If a saved text fits the question well enough, with a score above 0.75, it answers with that text. Otherwise it goes on to the web.'),
        dict(name='How it remembers', show='flow', time=15,
             text='A page is cut into pieces, and a small model turns each piece into a list of numbers that stands for its meaning. Texts with a similar meaning get similar numbers.',
             nodes=[dict(id='page', at=(1, 1), icon='globe', name='Web page', text='Its main text, without menus.'),
                    dict(id='pieces', at=(2, 1), icon='layers', name='Pieces', about='up to 512 characters', text='Cut at the end of a sentence where possible.'),
                    dict(id='numbers', at=(3, 1), icon='chip', name='Numbers', about='nomic-embed-text', text='A small model in Ollama does this, also on your computer.'),
                    dict(id='store', at=(3, 2), icon='database', name='Memory', text='Saves each piece with its numbers, its title, and its address.'),
                    dict(id='question', at=(1, 2), icon='message', name='Your question', text='Is turned into numbers in the same way.'),
                    dict(id='match', at=(2, 2), icon='search', name='Best matches', text='The pieces whose numbers are most similar. The words don’t have to be the same.')],
             links=[('page', 'pieces'), ('pieces', 'numbers'), ('numbers', 'store'), ('question', 'match'), ('store', 'match')]),
        dict(name='Use it in other programs', show='window', code=True, title='claude_desktop_config.json', file='web-search-mcp/claude_desktop_config.json.txt', lines=(1, 16), time=12, marks=['"websearch"', '"extractor"'], note='The first two of five entries.',
             text='Every program that supports MCP can use the same tools. The file for Claude Desktop comes with the project. For this, all containers have to run, which <code>docker compose up -d</code> takes care of.'),
    ]),
    sections=[
        dict(kind='code', heading='Set it up', text='You need Docker Desktop and <a href="https://ollama.com/download" target="_blank" rel="noopener noreferrer">Ollama</a>. Before the first start, open <code>docker-compose.yml</code> and replace the value of <code>SEARXNG_SECRET</code> with a random text.', code='git clone https://github.com/GhoshSrinjoy/Web_search_mcp.git websearch_mcp\ncd websearch_mcp\nollama pull qwen3:8b\nollama pull nomic-embed-text\ndocker compose build\ndocker compose up -d redis searxng extractor vectorstore\ndocker compose run --rm mcp-client', after='The last line opens the chat in your terminal.'),
        dict(kind='table', heading='All seven tools', columns=['Tool', 'What it does'], rows=[
            ['web_search', 'Searches the web and returns a list of results'],
            ['extract_content', 'Reads the main text of one page'],
            ['research_query', 'Searches, reads up to three pages, saves them, and returns excerpts with their sources'],
            ['smart_answer', 'Looks in the memory, and then on the web if needed'],
            ['rag_search', 'Searches the memory by meaning'],
            ['store_content', 'Saves a text in the memory'],
            ['knowledge_stats', 'Says how much is in the memory'],
        ]),
        dict(kind='questions', heading='Questions about web search for local models', items=[
            ('Can Ollama search the web?', 'A model in Ollama can’t do it alone. It needs a tool that searches and hands over the results. Ollama offers <a href="https://docs.ollama.com/capabilities/web-search" target="_blank" rel="noopener noreferrer">its own web search</a>, which needs an account and an API key. This project runs the search on your computer instead.'),
            ('What is SearXNG?', 'An open-source search engine that you can run yourself. It has no index of its own. It passes your search on to other search engines and combines what they return.'),
            ('Is it private?', 'Your conversations and the saved pages stay on your computer. The search engines still receive the search terms and see your IP address, but there is no account that connects them.'),
            ('Can I use another model?', 'Yes, if it can use tools. Add its name to <code>availableModels</code> in <code>mcp_servers_config.json</code>. In the chat, <code>/model</code> and the name switches to it.'),
            ('Where is the memory, and how do I clear it?', 'It is in the folder <code>data/chroma_db</code>. Stop the containers and delete the folder to start again with an empty memory.'),
            ('Is it free?', 'Yes. The code is on GitHub under the Apache 2.0 license.'),
        ]),
    ])
