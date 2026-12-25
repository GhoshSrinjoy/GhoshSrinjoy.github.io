REPO = 'https://github.com/GhoshSrinjoy/Dev-on-Demand'
RAN = 'If flash-attn can’t be installed, the image is finished without it.'


def profile(name, about, file, note):
    return dict(name=name, about=about, screen=dict(show='window', code=True, title='The lines that differ', file=f'dev-on-demand/{file}.txt', note=note))


def written(name, about, lines, note, marks=()):
    return dict(name=name, about=about, screen=dict(show='window', code=True, title=name, file=f'dev-on-demand/{name}.txt', lines=lines, note=note, marks=marks))


PAGE = dict(
    title='Dev on Demand: VS Code Dev Containers With GPU and PyTorch',
    heading='Dev on <em>Demand.</em>', published='2026-12-24', updated='2026-12-24',
    intro='Dev on Demand, or dod, sets up a computer for deep learning with one command. It writes the files for a container in which CUDA, PyTorch, and Python fit together, starts it with your graphics card, and opens a shell or VS Code inside.',
    description='One command writes a dev container with matching CUDA, PyTorch, and Python versions, starts it with your GPU, and opens a shell or VS Code. Open source.',
    links=[('View on GitHub', REPO)],
    preview='The path from a project folder to a container with a graphics card, and from there to a shell or VS Code.',
    walk=dict(steps=[
        dict(name='Create a project', show='window', title='Terminal', file='dev-on-demand/new.txt', time=10, pace=170, note='Real output. The folder’s name was shortened.', marks=['dod new my-ml-project -t train', 'cuda124-torch25'],
             text='The template <code>train</code> brings a small training script and its settings. In a project that already exists, you skip this step.'),
        dict(name='Choose versions that fit', show='pick', top=True, ask='Choose a profile', time=15,
             text='CUDA, PyTorch, and packages such as flash-attn only work in certain combinations. Each profile is one that fits, with every version fixed.',
             items=[profile('CUDA 12.4', 'PyTorch 2.5, the default', 'cuda124-torch25', RAN),
                    profile('With Mamba', 'CUDA 12.4, PyTorch 2.5', 'cuda124-torch25-mamba', 'Adds two packages for Mamba models.'),
                    profile('CUDA 12.1', 'PyTorch 2.4', 'cuda121-torch24', 'With flash-attn 2.6 and triton 3.0.'),
                    profile('CUDA 11.8', 'PyTorch 2.4', 'cuda118-torch24', 'For older graphics cards. It uses Python 3.10.'),
                    profile('Only PyTorch', 'CUDA 12.4, no extras', 'cuda124-minimal', 'Also available for CUDA 11.8.')]),
        dict(name='Read what it wrote', show='pick', top=True, ask='Choose a file', time=14,
             text='These are ordinary files in your project, and they also work without dod. <code>dod init</code> writes them again, so your own changes would be lost then.',
             items=[written('compose.yml', 'Starts the container', (10, 25), 'Your project, saved downloads, and the graphics card.', ['..:/workspace:cached', 'driver: nvidia', 'capabilities: [gpu]']),
                    written('devcontainer.json', 'For VS Code', (1, 22), 'VS Code opens the project inside the container and brings its extensions.', ['compose.yml']),
                    written('train.py', 'The script of the template', (1, 17), 'A first check of the graphics card. Your training code goes below it.', ['torch.cuda.is_available()'])]),
        dict(name='Start it', show='flow', time=14,
             text='<code>dod up</code> does the rest. The first start builds the image, which takes a while. After that, the container is there within moments.',
             nodes=[dict(id='project', at=(1, 1), icon='folder', name='Your project', text='Stays on your computer. Inside the container it is the folder /workspace.'),
                    dict(id='up', at=(1, 2), icon='terminal', name='dod up', text='Writes the files if they are missing, and calls Docker Compose.'),
                    dict(id='image', at=(1, 3), icon='layers', name='Image', about='built once', text='Ubuntu with CUDA, Python, PyTorch, and the packages of the profile.'),
                    dict(id='gpu', at=(2, 1), icon='chip', name='Graphics card', about='NVIDIA', text='The container gets access to all NVIDIA cards.'),
                    dict(id='box', at=(2, 2), icon='box', name='Container', text='Runs until you stop it. Your own system stays as it was.'),
                    dict(id='cache', at=(2, 3), icon='database', name='Downloads', about='are kept', text='Models from Hugging Face and packages stay on your computer, so a new container doesn’t load them again.'),
                    dict(id='shell', at=(3, 1), icon='terminal', name='Shell', about='dod shell', text='You work as if you were on a Linux computer.'),
                    dict(id='code', at=(3, 3), icon='code', name='VS Code', about='dod open', text='The editor runs on your system, and the code runs in the container.')],
             links=[('project', 'up'), ('up', 'image'), ('image', 'box'), ('gpu', 'box'), ('cache', 'box'), ('box', 'shell'), ('box', 'code')]),
        dict(name='Work in it', show='table', time=10, columns=['Command', 'What it does'], text='Five commands are enough for every day. Your files stay in your project folder, also after the container is gone.', rows=[
            ['dod shell', 'Opens another shell in the container'],
            ['dod run python train.py', 'Runs one command in it'],
            ['dod open', 'Opens VS Code, connected to the container'],
            ['dod down', 'Stops the container and removes it'],
            ['dod doctor', 'Checks Docker, the graphics card, and WSL2'],
        ]),
    ]),
    sections=[
        dict(kind='code', heading='Install it', text='You need Docker Desktop, an NVIDIA card with a current driver, and Python 3.10 or newer. On Windows, Docker has to use WSL2. For <code>dod open</code>, VS Code needs the Dev Containers extension.', code='git clone https://github.com/GhoshSrinjoy/Dev-on-Demand.git\ncd Dev-on-Demand\npip install .\ndod doctor', after='<code>build.bat</code> turns it into a single file for Windows that runs without Python.'),
        dict(kind='table', heading='Which versions fit together', text='dod knows these limits and tells you if a combination doesn’t work.', columns=['Package', 'Version', 'Works with'], rows=[
            ['PyTorch', '2.5 and 2.4', 'CUDA 12.4, 12.1, and 11.8'],
            ['PyTorch', '2.3, 2.2, and 2.1', 'CUDA 12.1 and 11.8'],
            ['flash-attn', '2.7', 'CUDA 12.0 or newer'],
            ['flash-attn', '2.6 and 2.5', 'CUDA 11.8 or newer'],
            ['triton', '3.1 and 3.0', 'CUDA 12.4 and 12.1'],
            ['triton', '2.3', 'CUDA 12.4, 12.1, and 11.8'],
        ]),
        dict(kind='questions', heading='Questions about GPU dev containers', items=[
            ('What is a dev container?', 'A container that holds everything a project needs to run: the system, the packages, and the tools. Your editor connects to it. The project then works the same on every computer, and nothing gets installed on your own system.'),
            ('Do I have to install CUDA?', 'No, only the driver of your graphics card. The CUDA toolkit is inside the container.'),
            ('Does it work without an NVIDIA card?', 'No. The container asks for one and doesn’t start without it.'),
            ('Can I use it with a project I already have?', 'Yes. Run <code>dod up</code> in its folder. If there is already a <code>.devcontainer</code> folder, dod uses it instead of writing a new one.'),
            ('Can I download a finished image?', 'Not yet. The option <code>--pull</code> exists, but no images have been published so far. The first start builds the image on your computer.'),
            ('How do I add packages?', 'Inside the container, run <code>uv pip install --system</code> and the name of the package.'),
            ('Is it free?', 'Yes. The code is on GitHub under the MIT license.'),
        ]),
    ])
