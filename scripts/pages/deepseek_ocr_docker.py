from charts import bars
from walk import excerpt

REPO = 'https://github.com/GhoshSrinjoy/DeepseekOCR'
OFFICIAL = 'https://github.com/deepseek-ai/DeepSeek-OCR'
PAPER = 'https://arxiv.org/abs/2510.18234'

# Vision tokens for one picture, from the paper (section 3.2.2). Gundam: 256 for the whole page and 100 for each of 2 to 9 pieces.
TOKENS = [('Tiny', '512 × 512', 64), ('Small', '640 × 640', 100), ('Base', '1024 × 1024', 256), ('Large', '1280 × 1280', 400), ('Gundam, 2 pieces', '', 456), ('Gundam, 9 pieces', '', 1156)]

ASK = r'''$ docker compose up -d
$ docker cp page.jpg deepseek-ocr-server:/tmp/page.jpg
$ curl -X POST http://localhost:5000/ocr \
    -H "Content-Type: application/json" \
    -d '{"image_path": "/tmp/page.jpg"}'
'''.strip()

PAGE = dict(
    title='DeepSeek OCR Docker: Run DeepSeek-OCR on Windows or Linux',
    heading='DeepSeek OCR <em>Docker.</em>', published='2026-12-24', updated='2026-12-24',
    intro='DeepSeek-OCR reads the picture of a page and returns its text, with tables and formulas as Markdown. The official instructions use packages for Linux. This project puts them into a Docker container, so the model also runs on Windows, and you talk to it through a small web API.',
    description='Run DeepSeek-OCR on Windows or Linux with Docker and an NVIDIA card. Send a picture of a page to a small web API and get the text back as Markdown.',
    links=[('View on GitHub', REPO)],
    preview='The path of a picture through the container: web API, model on the graphics card, and text.',
    walk=dict(steps=[
        dict(name='What runs where', show='flow', time=14,
             text='Everything the model needs is in the container. Only the model’s files stay outside, because they are large and don’t change.',
             nodes=[dict(id='page', at=(1, 1), icon='image', name='Your picture', about='PNG or JPG', text='A scan, a photo, or a page saved as a picture.'),
                    dict(id='api', at=(2, 2), icon='globe', name='Web API', about='port 5000', text='Takes the picture and returns the text. Any programming language can talk to it.'),
                    dict(id='folder', at=(3, 1), icon='folder', name='Model folder', about='6.7 GB', text='Lies on your own disk. The model is downloaded once and is still there if you build the container again.'),
                    dict(id='model', at=(3, 2), icon='chip', name='DeepSeek-OCR', about='on the graphics card', text='A model with 3 billion parameters. It stays loaded, so only the first start takes long.'),
                    dict(id='text', at=(1, 3), icon='document', name='Text', about='as Markdown', text='Tables stay tables, and formulas stay formulas.')],
             links=[('page', 'api'), ('api', 'model'), ('folder', 'model'), ('api', 'text')]),
        dict(name='The versions have to fit', show='window', code=True, title='Dockerfile, lines 50 to 63', body=excerpt('deepseek-ocr/Dockerfile.txt', 50, 63), time=12, marks=['torch==2.6.0', 'cu118', 'flash-attn==2.7.3'],
             text='The model was released for certain versions of PyTorch, CUDA, and flash-attn, which speeds it up. The Dockerfile installs exactly those of the official repository, so you don’t have to look for a combination that works.'),
        dict(name='Send it a page', show='window', title='Terminal', body=ASK, time=12, pace=300, marks=['docker compose up -d', 'docker cp page.jpg', '"image_path"'], note='The answer has two fields: text, and time_taken in seconds.',
             text='Start the container, copy a picture into it, and ask for its text.'),
        dict(name='What the server does', show='window', code=True, title='ocr_backend.py, lines 136 to 156', body=excerpt('deepseek-ocr/ocr_backend.py.txt', 136, 156), time=13, marks=['"<image>\\nFree OCR."', 'model.infer(', 'crop_mode=CROP_MODE'],
             text='It passes the picture to the model with the short request “Free OCR.” The model writes the result into a file, and the server sends you its content.'),
        dict(name='Choose how closely it looks', show='chart', title='Tokens for one page', time=13,
             html=bars([(name, about, n, f'{n:,}') for name, about, n in TOKENS], 1156, strong=('Gundam, 2 pieces', 'Gundam, 9 pieces')),
             note=f'Numbers from the <a href="{PAPER}" target="_blank" rel="noopener noreferrer">paper on DeepSeek-OCR</a>.',
             text='The model turns a picture into tokens. More tokens mean more detail but also more work. Gundam is the default: it looks at the whole page and at pieces of it in higher resolution, so small print stays readable.'),
    ]),
    sections=[
        dict(kind='code', heading='Set it up', text='You need an NVIDIA card and <a href="https://www.docker.com/products/docker-desktop/" target="_blank" rel="noopener noreferrer">Docker Desktop</a>, or on Linux Docker with the NVIDIA Container Toolkit. Before the last line, open <code>docker-compose.yml</code> and choose your own folder in the line marked CUSTOMIZE THIS.', code='git clone https://github.com/GhoshSrinjoy/DeepseekOCR.git\ncd DeepseekOCR\ncp .env.example .env\ndocker compose up -d\ndocker compose logs -f', after='The first start builds the image and downloads the model. The last line shows how far it is.'),
        dict(kind='table', heading='The five settings', text='They are in the file <code>.env</code>. After a change, restart the container with <code>docker restart deepseek-ocr-server</code>.', columns=['Setting', 'BASE_SIZE', 'IMAGE_SIZE', 'CROP_MODE'], rows=[
            ['Tiny', '512', '512', 'false'],
            ['Small', '640', '640', 'false'],
            ['Base', '1024', '1024', 'false'],
            ['Large', '1280', '1280', 'false'],
            ['Gundam, the default', '1024', '640', 'true'],
        ]),
        dict(kind='questions', heading='Questions about DeepSeek-OCR', items=[
            ('Does DeepSeek-OCR run on Windows?', f'Yes, in a container. The <a href="{OFFICIAL}" target="_blank" rel="noopener noreferrer">official instructions</a> use packages for Linux, and Docker Desktop provides that Linux on Windows.'),
            ('Which graphics card do I need?', 'One from NVIDIA. The model alone takes 6.7 GB of its memory, and reading a page needs some more. The project was used with an RTX 3090, which has 24 GB.'),
            ('How long does a page take?', 'On an RTX 3090, 1 to 5 seconds for a simple page and 10 to 30 seconds for a complex one.'),
            ('Can it read PDF files?', 'Not directly. Save the pages as PNG or JPG files first and send them one after the other.'),
            ('Do my documents leave my computer?', 'No. The model runs in the container on your computer. The internet is only needed to build the image and to download the model.'),
        ]),
    ])
