from walk import excerpt

REPO = 'https://github.com/GhoshSrinjoy/SENSATION-Voice-assistant'
CODE = 'sensation/Sensation1.py.txt'


def command(name, about, first, last, note, marks=()):
    return dict(name=name, about=about, screen=dict(show='window', code=True, title=f'Sensation1.py, lines {first} to {last}', body=excerpt(CODE, first, last), note=note, marks=marks))


PAGE = dict(
    title='SENSATION: Offline Voice Assistant in Python With Vosk',
    heading='<em>SENSATION.</em>', published='2026-12-24', updated='2026-12-24',
    intro='SENSATION is a voice assistant in about 200 lines of Python. Say “Sensation” and a command, and it answers out loud. It understands speech on your own computer, so no recording is sent anywhere. Only the question about your location needs the internet.',
    description='A voice assistant in about 200 lines of Python. It understands speech offline with Vosk, answers out loud, and is easy to extend with your own commands.',
    links=[('View on GitHub', REPO)],
    preview='The path of a spoken command: microphone, speech recognition, command, and spoken answer.',
    walk=dict(steps=[
        dict(name='From your voice to an answer', show='flow', time=13,
             text='The assistant does the same thing over and over: listen, understand, act, answer.',
             nodes=[dict(id='mic', at=(1, 1), icon='mic', name='Microphone', text='Listens all the time. The sound stays on your computer.'),
                    dict(id='vosk', at=(2, 1), icon='wave', name='Vosk', about='speech to text', text='Works offline with a model of only 36 MB.'),
                    dict(id='check', at=(3, 1), icon='search', name='Meant for me?', about='name and command', text='Without the word “Sensation”, nothing happens.'),
                    dict(id='act', at=(3, 2), icon='code', name='Function', about='one for each command', text='Finds out the time, takes a photo, or asks before it shuts the computer down.'),
                    dict(id='say', at=(2, 2), icon='message', name='pyttsx3', about='text to speech', text='Uses the voices that your system already has.'),
                    dict(id='speaker', at=(1, 2), icon='speaker', name='Loudspeaker', text='You hear the answer, and the assistant listens again.')],
             links=[('mic', 'vosk'), ('vosk', 'check'), ('check', 'act'), ('act', 'say'), ('say', 'speaker'), ('speaker', 'mic')]),
        dict(name='What the model hears', show='table', time=15, columns=['Spoken', 'Heard', 'Command found'], marks=['day'],
             note='A test of the speech model alone, with sound files. The assistant itself wasn’t running. The last column follows from the code.',
             text='The voices of Windows read these sentences into sound files, and the project’s model wrote down what it heard. Small mistakes don’t matter, because only the name and one command word count. In the fourth line, the command word itself was wrong.',
             rows=[['Sensation, what’s the time?', 'sensation was the time', 'time'],
                   ['Sensation, take a picture.', 'the sensation take a picture', 'picture'],
                   ['Sensation, shut down the system.', 'the sensation shut down a system', 'shut'],
                   ['Sensation, what’s the date?', 'sensation was for day', 'day'],
                   ['Stop sensation', 'stop sensation', 'ends the program']]),
        dict(name='Try the commands', show='pick', ask='Choose a command', time=16,
             text='Each command is a function of a few lines. What it returns is spoken out loud.',
             items=[command('Time', 'time', 72, 75, 'Say “Sensation” and “time”.', ['The current time is {current_time}']),
                    command('Date', 'date, day', 78, 87, '“day” only tells you the day of the week.', ['Today\'s date is {current_date}', 'Today is {current_day}']),
                    command('Photo', 'picture, photo, selfie', 94, 112, 'Line 100 holds the folder for the photos.', ['cv2.VideoCapture(0)', 'cv2.imwrite(file_path, image)']),
                    command('Shut down', 'shut, down, turn, off', 115, 122, 'It asks first and waits for a “yes”.', ['Do you want to shut down the system?', '"yes"'])]),
        dict(name='Add your own command', show='window', code=True, title='Sensation1.py, lines 143 to 162', body=excerpt(CODE, 143, 162), time=13, marks=['"time": get_time', '"photo": take_picture'],
             text='This list connects a word with a function. For a new command, write a function, add a line here, and add the word to the pattern in line 168.'),
    ]),
    sections=[
        dict(kind='code', heading='Set it up', text='Get the <a href="https://alphacephei.com/vosk/models" target="_blank" rel="noopener noreferrer">speech model</a> <code>vosk-model-small-en-in-0.4</code> and unpack it in the project’s folder. For photos, change the folder in line 100 of <code>Sensation1.py</code>.', code='git clone https://github.com/GhoshSrinjoy/SENSATION-Voice-assistant.git\ncd SENSATION-Voice-assistant\npip install opencv-python requests psutil nltk sounddevice pyttsx3 geocoder vosk\npython -m nltk.downloader punkt_tab\npython Sensation1.py', after='The project was written for Python 3.5 to 3.9. To end the assistant, say “Stop sensation”.'),
        dict(kind='table', heading='All commands', text='Say “Sensation” first, and then a sentence with one of these words.', columns=['Word', 'What happens'], rows=[
            ['time', 'Tells you the time'],
            ['date', 'Tells you the date'],
            ['day', 'Tells you the day of the week'],
            ['location, position, or address', 'Looks up your city on the internet'],
            ['picture, photo, selfie, or shot', 'Takes a photo with the camera'],
            ['shut, down, turn, or off', 'Asks, and then shuts the computer down'],
        ]),
        dict(kind='questions', heading='Questions about offline voice assistants', items=[
            ('Does it work without the internet?', 'Yes, except for your location. For that, it asks the service ipapi.co, which derives a city from your IP address.'),
            ('What is Vosk?', 'An open-source library for speech recognition that runs on your own computer, even on small ones such as a Raspberry Pi.'),
            ('Can it understand other languages?', 'Vosk has models for more than 20 languages. Put another model in the folder and change its name in line 22. The name and the command words in the code have to be changed, too.'),
            ('Why does it react to the wrong word?', 'The small model makes mistakes, especially with short words. A larger model from the same page is more accurate but needs more memory.'),
            ('Is there an assistant window?', 'No. It runs in a terminal, where you can also read what it heard and what it answered.'),
        ]),
    ])
