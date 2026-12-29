REPO = 'https://github.com/GhoshSrinjoy/SENSATION-Voice-assistant'
APP = f'{REPO}/releases/latest/download/SENSATION.apk'
MODELS = 'https://huggingface.co/Srinjoy99/sensation-'
VIDEO = 'https://commons.wikimedia.org/wiki/File:Walking_in_Bramwell,_West_Virginia-CGdK9mVUfQw.webm'
PHOTO = 'https://commons.wikimedia.org/wiki/File:Empty_apartment_in_Berlin_with_fitted_kitchen,_chair_and_plant.jpg'


def link(label, url):
    return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{label}</a>'


def moment(name, about, file, alt):
    return dict(name=name, about=about, screen=dict(show='picture', file=f'sensation-{file}.webp', width=1600, height=839, wide=True, zoom=1.4, alt=alt))


PAGE = dict(
    title='SENSATION: Walking Guide App for Blind People',
    heading='<em>SENSATION.</em>', published='2026-12-24', updated='2026-12-29',
    intro='SENSATION helps blind people find their way on foot. A phone hangs around the neck, its camera looks ahead, and a voice says what is in the way, where you are, and where to turn. The app is free, and its camera and map work without the internet.',
    description='A free Android app that tells blind people what is in the way, where they are, and where to turn. Its camera and map work offline, on models trained for it.',
    links=[('Download for Android', APP), ('Get the models', f'{MODELS}distance'), ('View on GitHub', REPO)],
    picture='sensation-warning.webp',
    preview='A walk past two benches as SENSATION sees it: each has its distance, and the app says “Careful, bench slightly right!”',
    walk=dict(steps=[
        dict(name='It warns you', show='pick', top=True, ask='Walk closer', time=20,
             text='The camera looks ahead. SENSATION recognizes things, measures how far away they are, and speaks up only when something matters. This is a recorded walk toward two benches.',
             note=f'Video: {link("Walking in Bramwell", VIDEO)} by James East, CC BY 3.0. The boxes and texts are drawn on it.',
             items=[moment('Far away', 'It stays quiet', 'quiet', 'Two benches in front of a house, 6 and 8 meters away. The app is quiet.'),
                    moment('5 meters away', 'It mentions the bench', 'hint', 'The benches are 5 and 6 meters away. The app says: Bench slightly right, about 5 meters.'),
                    moment('In the way', 'It warns at 3.6 meters', 'warning', 'A bench is in the way, 3.6 meters ahead. The app says: Careful, bench slightly right!'),
                    moment('Straight ahead', 'It warns again at 2.9 meters', 'ahead', 'The bench is straight ahead, 2.9 meters away. The app says: Careful, bench ahead!')]),
        dict(name='From a picture to meters', show='compare', before='sensation-photo.webp', after='sensation-distances.webp', width=1280, height=960, names=('Photo', 'Distances'), time=14,
             alt=('A photo of an empty flat with a plant 1.5 meters away, a chair 3.6 meters away, and a kitchen 8.3 meters away.', 'The same picture colored by distance. The plant is orange because it is near, and the kitchen is dark blue because it is far away.'),
             text='A normal camera can’t measure. So a small neural network learned to say how far away everything in a picture is. Red is near, blue is far. It needs no laser and no second camera.',
             note=f'Photo: {link("SmashingIt99", PHOTO)}, CC0. The model never saw it in training.'),
        dict(name='It decides what to say', show='flow', time=20,
             text='The camera, the map, and your questions all want to be heard. You get one sentence at a time, and the most urgent one comes first.',
             nodes=[dict(id='camera', at=(1, 1), icon='camera', name='Camera', text='It hangs in front of your chest and looks ahead.'),
                    dict(id='models', at=(2, 1), icon='chip', name='Two small models', text='One says what things are, the other how far away they are.'),
                    dict(id='way', at=(3, 1), icon='scan', name='In the way?', text='Distances decide. So a wall or a post counts even if no model knows its name.'),
                    dict(id='position', at=(1, 2), icon='location', name='Position', text='From satellites, or indoors from Wi-Fi and mobile networks.'),
                    dict(id='map', at=(2, 2), icon='globe', name='Offline map', text='Streets, crossings, steps, and stops, and the way to a place.'),
                    dict(id='say', at=(3, 2), icon='message', name='One sentence at a time', text='A warning interrupts everything else. After that, an answer goes on where it was.'),
                    dict(id='question', at=(1, 3), icon='mic', name='Your question', text='Spoken, or chosen with a volume button.'),
                    dict(id='commands', at=(2, 3), icon='search', name='What do you want?', text='A tiny model understands the question in about 10 microseconds.'),
                    dict(id='voice', at=(3, 3), icon='speaker', name='Voice', text='The voice of your phone says it. With an urgent warning, the phone also vibrates.')],
             links=[('camera', 'models'), ('models', 'way'), ('way', 'say'), ('position', 'map'), ('map', 'say'), ('question', 'commands'), ('commands', 'say'), ('say', 'voice')]),
        dict(name='You don’t need the screen', show='picture', file='sensation-app.webp', width=1849, height=1226, bare=True, zoom=2.7, focus=(15, 40), time=22,
             alt='Three pages of the app. The first one says what the app can and can’t do, the second one offers to load the map of Berlin, and on the third one, the app says during a walk: Careful, person ahead!',
             text='The app speaks every page. You answer with the volume buttons, with your voice, or with a big button at the bottom. TalkBack, the screen reader of Android, works as well.',
             note='Pictures of the app on a virtual phone.',
             spots=[(30.8, 29.3, 'The volume buttons', 'A short press goes to the next choice. Holding one for a second takes it.'),
                    (1.6, 35.4, 28.8, 46, 'The limits come first', 'Before anything else, the app says what it can’t do.'),
                    (2.1, 81.8, 28.5, 94.3, 'One big button', 'What the app recommends is always at the bottom, as wide as the screen.'),
                    (36, 12.2, 63, 29, 'The map', 'It loads the area around you once. From then on, it finds places and routes without a network.'),
                    (70.4, 12.2, 97.6, 26, 'On the way', 'Start, lock the screen, and go. The app keeps watching and talking.'),
                    (71, 81.8, 97.4, 94.3, 'Questions', 'Ask at any time, with this button, a volume button, or the one on your headphones.')]),
        dict(name='Ask it something', show='window', title='A walk through Bremen', file='sensation/session.txt', lines=(4, 12), pace=260, time=18,
             marks=['> Wo bin ich?', '> Where is the nearest bus stop?', '> Take me there'],
             text='Where am I? Where is the nearest bus stop? Take me there. You can ask in English or German, and warnings still come first. This is the same engine on a computer, where you can also type.',
             note='Real output. The video was recorded in Eskişehir and the track in Bremen, and both were played back.'),
        dict(name='It guides you there', show='picture', file='sensation-way.webp', width=2000, height=1250, zoom=2.2, focus=(50, 50), time=26,
             alt='A dark map of Bremen. A blue line leads from the market square to the main station, with eight points along it.',
             text='“Take me to Hauptbahnhof.” The app plans the route itself and tells you about every turn, crossing, stop, and step before you get there. Choose a point to read what it says there.',
             note=f'Map data © {link("OpenStreetMap", "https://www.openstreetmap.org/copyright")} contributors. The sentences come from a simulated walk.',
             spots=[(34.9, 85.6, 'After 80 meters', '“Now turn right into Sögestraße.”'),
                    (43, 64.9, 'After 327 meters', '“In 20 meters: crossing with traffic light, with sound signal, tactile paving.”'),
                    (46, 59.3, 'After 405 meters', '“Now turn left into Herdentor.”'),
                    (49.7, 51.5, 'After 513 meters', '“In 15 meters: tram stop Herdentor on the left.”'),
                    (53.5, 44.4, 'After 612 meters', '“Now turn right into Herdentorsteinweg.”'),
                    (60.3, 33.1, 'After 775 meters', '“In 15 meters: bollard.”'),
                    (62.7, 13.3, 'After 1,014 meters', '“In 20 meters: 35 steps, with handrail. Lift.”'),
                    (65.1, 8.6, 'You are there', '“You are near station Bremen Hauptbahnhof. It should be about 5 meters to your right.”')]),
        dict(name='How it learned to measure', show='flow', time=18,
             text='Large models measure distances well, but they are too slow for a phone. So a large one measured 204,286 photos, and a small one learned to give the same answers.',
             nodes=[dict(id='photos', at=(1, 1), icon='image', name='Photos', about='204,286 pictures', text='Rooms, streets, and everyday things. Blind people took 23,816 of them.'),
                    dict(id='large', at=(2, 1), icon='layers', name='Large model', about='Depth Anything 3', text='It says how far away everything in every photo is.'),
                    dict(id='small', at=(3, 1), icon='chip', name='Small model', about='8.6 million parameters', text='It learns to give the same answers. That took three and a half hours on one graphics card.'),
                    dict(id='test', at=(3, 2), icon='check', name='Test', about='107 flats, measured by a laser', text='For the nearest thing in the way, it is usually 14 centimeters off. The model used before was off by 153.'),
                    dict(id='app', at=(2, 2), icon='camera', name='In the app', about='17 MB', text='It measures what the camera sees, right on the phone.'),
                    dict(id='public', at=(1, 2), icon='download', name='For everyone', about='Apache 2.0', text='The model, its data sheet, and the training program are public.')],
             links=[('photos', 'large'), ('large', 'small'), ('small', 'test'), ('test', 'app'), ('app', 'public')]),
    ]),
    sections=[
        dict(kind='table', heading='What it can’t do', text='SENSATION is an addition to a cane or a guide dog and never replaces them. Speech recognition and the models can be wrong.', columns=['Limit', 'What that means'], rows=[
            ['It doesn’t know whether the way is clear', 'It can miss something or warn too late. Silence doesn’t mean that nothing is there.'],
            ['It can’t help you cross a street', 'It names crossings and traffic lights, but it never says that you can walk. A fast car is announced less than a second before it reaches you.'],
            ['It doesn’t warn about low things', 'Curbs, holes, and anything lower than about 25 centimeters are still a job for the cane.'],
            ['It hasn’t been tested on the street', 'The warnings were checked with recorded walks and measured pictures, and this version of the app only on virtual phones. No blind person has tried it yet.'],
        ]),
        dict(kind='steps', heading='Get the app', text='You need a phone with Android 8 or newer and about 250 MB of free space. There is no version for the iPhone yet.', items=[
            ('Download it', f'Open {link("this file", APP)} on your phone. It is 60 MB. If the browser asks whether you want to keep it, say yes.'),
            ('Allow it once', 'Android asks whether your browser may install apps, because SENSATION isn’t in a store yet. Choose Settings and allow it.'),
            ('Open it and listen', 'From here on, the app speaks. It leads you through the microphone, the camera, the position, and the map.'),
            ('Wear the phone and go', 'Upright, around your neck or in a chest pocket, with the camera on its back looking ahead. Choose Start and lock the screen.'),
        ]),
        dict(kind='table', heading='Four models, trained for it', text='They are free under the Apache 2.0 license. Each name leads to its data sheet on Hugging Face, with the training, the data, the tests, and the limits. The app uses the first two. The detectors are new and only run on computers so far.', columns=['Model', 'What it does', 'Size', 'In the test'], rows=[
            [('SENSATION Distance', f'{MODELS}distance'), 'Says how far away everything in a picture is', '8.6 million parameters, 17 MB', '84% of the points in rooms and 74% on walks are at most 25% off'],
            [('SENSATION Commands', f'{MODELS}commands'), 'Understands 55 commands in English and German', '1.6 MB, or 0.46 MB for phones', '83% of 1,622 new sentences right, 79% with the small file'],
            [('SENSATION Detector Small', f'{MODELS}detector-small'), 'Finds 376 kinds of things, among them doors, stairs, and crosswalks', '10.7 million parameters', 'Average precision 85.0 for people, vehicles, and traffic signs. It misses many stairs and all elevators'],
            [('SENSATION Detector Nano', f'{MODELS}detector-nano'), 'The same with a quarter of the work, for slower devices', '4 million parameters', 'Average precision 80.3 in the same test'],
        ]),
        dict(kind='table', heading='Where the distances are right, and where they aren’t', text='The same model, tested with pictures from five kinds of places that it had never seen. Flats, rooms, and streets work best. In halls, things seem nearer than they are, and between buildings often farther away.', columns=['Pictures of', 'Points that are at most 25% off', 'Usually wrong by'], rows=[
            ['Rooms', '84%', '9%'],
            ['Walks along streets', '74%', '11%'],
            ['Flats', '65%', '14%'],
            ['Halls and offices', '34%', '29%'],
            ['Buildings and parks', '18%', '39%'],
        ]),
        dict(kind='code', heading='Run it on a computer', text='The same guide runs on Windows, macOS, and Linux, with a webcam and a GPS receiver. You need Python 3.10 or newer and <a href="https://rustup.rs" target="_blank" rel="noopener noreferrer">Rust</a> 1.94 or newer.', code='pip install "git+https://github.com/GhoshSrinjoy/SENSATION-Voice-assistant"\nsensation check\nsensation', after='<code>sensation check</code> only looks at the computer and says what fits. <code>sensation</code> downloads what is missing and starts. To try it with a photo, use <code>sensation look photo.jpg</code>.'),
        dict(kind='table', heading='It recommends what fits your computer', text='The check looks at the processor, the memory, and the graphics card, and recommends one of these options. The first start then measures how fast each model really runs. A method that is fast but gives wrong answers isn’t used.', columns=['Option', 'What it can do', 'Download'], rows=[
            ['Core', 'Offline maps, directions, and questions in English and German, without a camera', 'None'],
            ['Edge', 'For small computers that you carry. The camera warns, and it names people, vehicles, and common obstacles', '190 MB'],
            ['Standard', 'A better model that knows 365 kinds of things', '420 MB'],
            ['Full', 'The best model. It also reads text and answers questions about a picture', '1.1 GB'],
            ['Desktop', 'An extra for any of them: a voice assistant that controls the computer', '810 MB'],
        ]),
        dict(kind='questions', heading='Questions about SENSATION', items=[
            ('Is there an app that warns blind people about obstacles?', 'SENSATION does that with the camera of an Android phone. It warns about people, benches, cars, and anything else that it measures in the way, even if it has no name for it. It is new, so keep using your cane or your guide dog.'),
            ('Does it work without the internet?', 'Yes, after the first start. The camera, the map, and the directions need no connection. Only the speech recognition of some phones does, and the app tells you before you allow the microphone.'),
            ('What leaves the phone?', 'The app itself sends nothing: not what the camera sees, and not where you are. It only downloads its models and the map of your area. On some phones, what you say goes to the maker of the speech recognition.'),
            ('How can one camera measure distances?', 'From the size of things, the ground, and the way everything gets smaller the farther away it is. The model learned this from 204,286 photos. It also has to know how wide the lens sees, and the app asks the phone for that.'),
            ('Does it warn in time?', 'In recorded walks from eight towns, it announced 44 of 47 things in time that came closer than 2.5 meters. Speaking at random moments would have reached 30, because it talks a lot in busy streets.'),
            ('Which languages does it speak?', 'It understands English and German, and it answers in English.'),
        ]),
    ])
