from charts import bars

REPO = 'https://github.com/GhoshSrinjoy/Diagram-OCR'
MODEL = 'https://huggingface.co/Srinjoy99/tadpole-0.8b-GGUF'
CAS2UML = 'https://huggingface.co/datasets/Seym0n/cas2uml_hand-drawn_to_plantuml_dataset'
TEST = 'A test picture made by the project’s own generator, so the right answer is known.'


def output(name, about, kind, lines):
    return dict(name=name, about=about, screen=dict(show='window', code=True, title=f'process.{name.lower()}', file=f'tadpole/synth_bpmn.{kind}.txt', lines=lines, note='The first lines of the real file.'))


# Edge F1 per source, from the README. Eight of its twelve sources, from the easiest to the hardest.
SCORES = [
    ('Flowcharts made on a computer', 'FlowVQA', .988),
    ('UML drawn by hand', 'CAS2UML', .958),
    ('Flowcharts drawn on a tablet', 'DiDi', .917),
    ('Flowcharts, some of them scanned', 'FlowGen', .899),
    ('UML from projects on GitHub', 'The Stack v2', .790),
    ('Handwriting of a new kind', 'Handwritten FC/FA', .730),
    ('Photos of BPMN drawn by hand', 'hdBPMN', .694),
    ('Logic circuits drawn by hand', 'LogicBench', .525),
]

PAGE = dict(
    title='Tadpole: Convert Flowchart Images to Editable JSON',
    heading='<em>Tadpole.</em>', published='2026-12-24', updated='2026-12-24',
    intro='Tadpole is a small AI model that turns a picture of a diagram into data. Show it a flowchart, a UML or BPMN diagram, or a logic circuit, drawn by hand or on a computer. It writes down every shape, label, and arrow as JSON, YAML, or XML.',
    description='A small, free AI model that turns a photo or scan of a flowchart, UML, or BPMN diagram into JSON, YAML, or XML. It runs on your computer, even without a GPU.',
    links=[('Get the model', MODEL), ('View on GitHub', REPO)],
    preview='A sketch of a process. Colored boxes mark each shape that Tadpole found.',
    walk=dict(steps=[
        dict(name='Take a picture', show='picture', file='tadpole-process.webp', width=900, height=455, focus=(0, 50), zoom=2.3, note=TEST, time=11,
             alt='A sketch of a process on paper: a request comes in, the path splits in two, and both branches meet again before the end.',
             text='A photo of a whiteboard, a scan, or a file from another program. This is a process with two branches and a few side notes.',
             spots=[(35.4, 47, 'Arrows', 'What leads where. This is the hardest part for the model.'),
                    (41.2, 41, 'Shapes', 'A box is a task. The diamonds split the path and join it again.'),
                    (56.9, 16.2, 'Side notes', 'They belong to a task but aren’t part of the path.'),
                    (9.8, 78, 'Lane', 'The frame says who does the work: the travel office.')]),
        dict(name='The model reads it', show='window', code=True, title='process.dgm', file='tadpole/synth_bpmn-plain.dgm.txt', pace=130, time=12,
             marks=['node n3 action "Cancel booking"', 'node n6 action "Check\\navailability"', 'edge n3 n6'],
             note='Real output for this picture. All of it is right.',
             text='Tadpole writes one line per shape and one per arrow. The marked lines say: an arrow leads from “Cancel booking” (n3) to “Check availability” (n6).'),
        dict(name='Find it in the picture', show='picture', file='tadpole-process.webp', width=900, height=455, focus=(0, 50), zoom=2.3, note='The boxes are drawn from the numbers in the model’s answer.', time=17,
             alt='The same sketch. A colored box surrounds each shape that the model found.',
             text='If you ask for it, every shape also comes with its position. Choose a box to see what the model read there.',
             spots=[(25, 57.2, 30.2, 67.8, 'Start', '“Travel request received”'),
                    (33.3, 56.5, 38.3, 67.6, 'Split', 'From here on, two things happen at the same time.'),
                    (41.3, 31.5, 56.2, 41, 'Task', '“Cancel booking”'),
                    (56.7, 16.4, 63.8, 26, 'Note', '“Only if amount > 500 EUR”'),
                    (58.9, 29.1, 69.8, 42.3, 'Task', '“Check availability”'),
                    (57.2, 45.9, 63.8, 52.6, 'Note', '“SLA: 4 hours”'),
                    (43.6, 51.3, 53.3, 72.1, 'Task', '“Receive travel request”'),
                    (73.6, 55.7, 79.6, 66.8, 'Join', 'Waits for both branches.'),
                    (82.3, 55.2, 87.9, 67.8, 'End', 'The model knows the thick circle.')]),
        dict(name='Choose a format', show='pick', ask='Choose a format', time=12,
             text='A small program turns the answer into JSON, YAML, or XML. Nothing gets lost, and it also works in the other direction.',
             items=[output('JSON', 'For your own programs', 'json', (1, 17)), output('YAML', 'Easier to read', 'yaml', (1, 18)), output('XML', 'For older tools', 'xml', (1, 16))]),
        dict(name='Real handwriting', show='picture', file='tadpole-drawing.webp', width=900, height=315, focus=(0, 50), zoom=2.6, time=13,
             note=f'Picture: <a href="{CAS2UML}" target="_blank" rel="noopener noreferrer">CAS2UML</a>, CC BY 4.0, saved in another format.',
             alt='A diagram drawn by hand on squared paper: after signing a contract, three tasks run side by side, and then comes the first day.',
             text='A person drew this one, and the model had never seen it in training. It read all nine shapes and all ten arrows correctly.',
             spots=[(4.5, 57.6, 'Start', 'Read as: n1 initial'),
                    (18, 48.5, 'Task', 'Read as: n2 action "Sign Contract"'),
                    (32, 36.5, 'Split', 'Read as: n3 fork'),
                    (43, 46.5, 'Task', 'Read as: n5 action "HR: Setup Benefits"'),
                    (72.2, 36.5, 'Join', 'Read as: n7 join'),
                    (96, 36, 'End', 'Read as: n9 final')]),
        dict(name='See a mistake', show='picture', file='tadpole-circuit.webp', width=620, height=865, focus=(50, 40), zoom=1.5, note=TEST, time=13,
             alt='A logic circuit with seven gates. Two of them are marked, and a long wire at the right leads from the bottom to the gate at the top.',
             text='Here it finds all seven gates and every connection between them. But it also adds one that doesn’t exist.',
             spots=[(21.8, 45.5, 31.5, 56, 'From this gate', 'The model says that a wire leads from here to the gate at the top right.'),
                    (71.3, 20.3, 80.9, 29.4, 'To this gate', 'That would be its right input.'),
                    (76, 60.7, 'The real wire', 'It comes from an input at the bottom, not from a gate.')]),
        dict(name='How often it is right', show='chart', title='Score for the arrows (1 is perfect)', time=12,
             html=bars([(name, about, score, f'{score:.2f}') for name, about, score in SCORES], 1),
             note='Eight of the twelve sources in the test. All 580 pictures together: 0.85.',
             text='The score counts both missing and invented arrows. Diagrams from a computer are nearly perfect. Circuits drawn by hand are often wrong.'),
    ]),
    sections=[
        dict(kind='table', heading='What it can read', columns=['Diagram', 'What it recognizes'], rows=[
            ['Flowchart', 'Steps, decisions, start and end, documents, and sub-processes'],
            ['Activity diagram and BPMN', 'Tasks, events, splits and joins, lanes and pools'],
            ['Sequence diagram', 'Participants, messages, and blocks such as loops'],
            ['Class diagram', 'Classes with their attributes and methods, and how they are related'],
            ['State diagram and ER model', 'States and transitions, entities and relationships'],
            ['Logic circuit', 'Eight kinds of gates, and the wires in signal direction'],
        ]),
        dict(kind='code', heading='Run it yourself', text='You need <a href="https://github.com/ggml-org/llama.cpp/releases" target="_blank" rel="noopener noreferrer">llama.cpp</a>, version b11577 or newer, and Python for the last step. The first line downloads the model, 0.73 GB, when you run it for the first time.', code='llama-mtmd-cli -hf Srinjoy99/tadpole-0.8b-GGUF:Q4_K_M --jinja --image diagram.png -p "Convert this diagram to DGM." --temp 0 -n 1536 --image-min-tokens 64 --image-max-tokens 1225 > diagram.dgm\ngit clone https://github.com/GhoshSrinjoy/Diagram-OCR.git\ncd Diagram-OCR/src\npython -m diagram_ir convert ../../diagram.dgm --to json', after='With a graphics card, add <code>-ngl 99</code> to the first line. For the positions, ask for “DGM with boxes”. On Windows, use the Command Prompt or PowerShell 7, because older versions save the file in another encoding.'),
        dict(kind='table', heading='Two sizes', text='Both were tested with the same 580 pictures. Time per picture on a desktop processor without a graphics card (i7-13700K).', columns=['Model', 'Download', 'Score for shapes', 'Score for arrows', 'Time'], rows=[
            ['Tadpole', '734 MB', '0.93', '0.85', '7.2 s'],
            ['Tadpole Nano', '368 MB', '0.83', '0.44', '4.8 s'],
        ]),
        dict(kind='steps', heading='How the model learned this', text='It started as Qwen3.5-0.8B, a small open model that understands pictures and text. The training took about 24 hours on one graphics card, an RTX 3090.', items=[
            ('Pictures with known answers', '142,217 diagrams from 15 sources, each with its exact content. About 26,000 of them were generated for this project. Three sources were used only for testing.'),
            ('Three rounds of training', 'First flowcharts, BPMN, and circuits, then UML, then the generated pictures.'),
            ('Practice with a score', 'The model read diagrams on its own and got a higher score, the more shapes and arrows were right. This is called reinforcement learning.'),
            ('A blend of the best versions', 'Several versions were averaged, and separate pictures decided which blend to release.'),
        ]),
        dict(kind='questions', heading='Questions about reading diagrams', items=[
            ('How do I turn a picture of a flowchart into something I can edit?', 'Let Tadpole read it and save the result as JSON, YAML, or XML. The file lists every shape and every arrow, so your own program can change it. Tadpole doesn’t draw the diagram again.'),
            ('Does it need a graphics card?', 'No. On a desktop processor a picture takes about 7 seconds, on an RTX 3090 about 2. Both numbers include starting the program.'),
            ('Are my pictures uploaded?', 'No. The model runs on your computer. You only need the internet to download it.'),
            ('Can I trust the result?', 'Check it first. In the test, 36% of the answers were right down to the last character. Shapes and their text are usually right, arrows less often.'),
            ('Which diagrams are too hard?', 'Circuits with 11 or more gates are mostly wrong, and very large diagrams get cut off. Bar charts, tables, and electrical plans aren’t supported.'),
            ('Can it write Mermaid code?', 'No. It writes its own short format, JSON, YAML, and XML.'),
            ('May I use it at work?', 'Yes. The model and its code are under the Apache 2.0 license.'),
        ]),
    ])
