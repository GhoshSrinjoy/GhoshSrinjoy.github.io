from charts import bars
from walk import ROOT
import json

REPO = 'https://github.com/GhoshSrinjoy/Sat-Seg'
SAM3 = 'https://huggingface.co/facebook/sam3'
PHOTO = 'Photo: Geoportal Berlin, spring 2025.'
OSM = '<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">© OpenStreetMap contributors</a>'
FOUND = json.loads((ROOT / 'research/projects/sat-seg/result.json').read_text(encoding='utf-8'))
WALK = dict(show='picture', file='sat-seg-walk.webp', width=1600, height=930, zoom=2.6)

# The parts of the app, as a grid of three columns and two rows. Every kind of question takes its own way through them.
PARTS = [
    dict(id='ask', at=(1, 1), icon='message', name='Question', text='Common questions work as they are. For freer ones, the app can use a language model in Ollama.'),
    dict(id='records', at=(2, 1), icon='database', name='Map data', about='OpenStreetMap', text='Knows names, addresses, and what a building is used for.'),
    dict(id='map', at=(3, 1), icon='location', name='Your map', text='You check every result here before you export it.'),
    dict(id='route', at=(1, 2), icon='expand', name='Route', about='OSRM', text='Finds the way on foot, by bike, or by car.'),
    dict(id='photo', at=(2, 2), icon='camera', name='Aerial photo', about='from above', text='Shows what is really there, but without any names.'),
    dict(id='sam', at=(3, 2), icon='chip', name='SAM 3', about='on your computer', text='Outlines everything in the photo that fits a word such as “building”.'),
]


def share(name):
    """How much of the 30 meters around the walk a class covers."""
    return f'{100 * FOUND["summary"]["surroundings"][name]:.0f}%'


def question(name, about, links, note):
    return dict(name=name, about=about, screen=dict(show='flow', nodes=PARTS, links=links, used={p for link in links for p in link}, note=note))


PAGE = dict(
    title='Sat-Seg: Satellite Image Segmentation With SAM 3 and Maps',
    heading='<em>Sat-Seg.</em>', published='2026-12-24', updated='2026-12-24',
    intro='Sat-Seg finds buildings, trees, roads, and water in pictures taken from above. Choose a place on a map or describe a walk. The model SAM 3 draws the outlines on your own computer, map data adds names and addresses, and you check everything before you export it.',
    description='Finds buildings, trees, roads, and water in aerial and satellite images with SAM 3 on your computer, and adds names and addresses from OpenStreetMap.',
    links=[('View on GitHub', REPO)],
    preview='Central Berlin from above, with colored outlines around buildings, lawns, roads, and the river.',
    walk=dict(steps=[
        dict(WALK, name='Describe a walk', focus=(100, 25), time=13, note=f'Planned with the project’s code. {PHOTO} Route: {OSM}.',
             alt='Central Berlin from above. A white line leads from Alexanderplatz at the right to the Brandenburg Gate at the left.',
             text='Type in “I am walking from Alexanderplatz to Brandenburg Gate”. The app finds both places and the way between them, and gets the photos for it.',
             spots=[(95.6, 28.2, 'Start', 'Alexanderplatz. Write “here” to start in the middle of the map.'),
                    (74.1, 43.3, 'The way', '2.8 kilometers on foot, from the data of OpenStreetMap.'),
                    (6.6, 68.2, 'Destination', 'The Brandenburg Gate. If a name exists more than once, you can choose.')]),
        dict(WALK, name='The way becomes squares', focus=(100, 25), time=15, note=f'The real squares for this walk. {PHOTO} Route: {OSM}.',
             alt='The same picture. Five squares cover the way from the start to the destination.',
             text='SAM 3 works with square pictures of 1,008 pixels. For this walk, five of them are enough. They overlap, so that nothing gets lost at an edge.',
             spots=[(75.8, 13.7, 96.7, 49.8, 'First square', 'The first 690 meters, past the TV tower.'),
                    (57, 31.1, 78, 67.3, 'Second square', 'Up to meter 1,315, past the cathedral and across the river. The next step shows it up close.'),
                    (38.3, 43.6, 59.3, 79.7, 'Third square', 'Up to meter 1,840.'),
                    (19.7, 47.4, 40.7, 83.5, 'Fourth square', 'Up to meter 2,355.'),
                    (3.3, 50.2, 24.2, 86.3, 'Fifth square', 'The last 416 meters.')]),
        dict(name='SAM 3 draws the outlines', show='compare', before='sat-seg-window.webp', after='sat-seg-found.webp', width=956, height=959, names=('Photo', 'Found'), time=14, note=f'The real result for the second square. {PHOTO}',
             alt=('Berlin Cathedral, the Humboldt Forum, a park, and two arms of the river Spree from above.', 'The same photo with colored outlines around buildings, lawns, water, and roads. Only a few trees are outlined.'),
             text='The model gets one word at a time: road, building, tree, water, and grass. Move the line to see what it found. Most trees are missing, because they have no leaves yet in this photo.'),
        dict(name='What lies around you', show='picture', file='sat-seg-around.webp', width=1600, height=930, focus=(60, 57), zoom=2.6, time=16,
             note=f'The real result for this walk: {FOUND["outlines_on_the_walk"]} outlines in {FOUND["seconds_for_the_walk"]:.0f} seconds on an RTX 3090. {PHOTO} Route: {OSM}.',
             alt='Central Berlin from above, darkened except for a strip along the walk. In the strip, roads, buildings, lawns, trees, and water are colored.',
             text=f'For a walk, the app keeps what lies within 30 meters of the way. Here, {share("road")} is road, {share("building")} buildings, {share("grass")} grass, and {share("tree")} each trees and water. The other {share("unclassified")} have no label, mostly sidewalks and squares.',
             spots=[(68.1, 52.2, 'Water', 'The river Spree, in blue.'),
                    (55, 59.7, 'Road', 'Unter den Linden, in yellow.'),
                    (46.6, 63.4, 'No label', 'Bebelplatz. A square is none of the five things.'),
                    (31.5, 66.8, 'Buildings', 'The houses along the street, in pink.'),
                    (9.6, 69.9, 'Grass', 'A lawn on Pariser Platz, in light green.')]),
        dict(name='Ask in another way', show='pick', ask='Choose a question', time=16,
             text='Not every question needs the model. The app decides which parts it uses.',
             items=[question('Find hospitals in this area', 'Only the map knows', [('ask', 'records'), ('records', 'map')], 'A roof doesn’t show that a building is a hospital, so the app looks in the map data.'),
                    question('Detect buildings and trees here', 'Only the photo knows', [('ask', 'photo'), ('photo', 'sam'), ('sam', 'map')], 'SAM 3 outlines what is visible, also if no map has it.'),
                    question('Label these buildings with names and addresses', 'Both together', [('ask', 'records'), ('records', 'map'), ('sam', 'map')], 'Outlines and map data at the same place are matched.'),
                    question('cycle from Potsdamer Platz to Tempelhofer Feld', 'A way by bike', [('ask', 'route'), ('route', 'photo'), ('photo', 'sam'), ('sam', 'map')], 'Works on foot, by bike, and by car, up to 15 kilometers.')]),
        dict(name='An outline is not a name', show='chart', title='One photo of Berkeley, California', time=11,
             html=bars([('Outlines found by SAM 3', '', 15, '15'), ('With a match on the map', '', 15, '15'), ('With a name on the map', '', 7, '7')], 15),
             note='From the project’s own test report. The names weren’t checked independently.',
             text='The app keeps apart what the model sees and what the map says. If the map has no name for a building, the name stays empty instead of being guessed.'),
    ]),
    sections=[
        dict(kind='code', heading='Set it up', text=f'You need Windows, an NVIDIA card, Conda, and access to the <a href="{SAM3}" target="_blank" rel="noopener noreferrer">model SAM 3</a>, which you request on its page. Set the folder for the model as <code>cache_dir</code> in <code>configs/default.yaml</code>.', code='git clone https://github.com/GhoshSrinjoy/Sat-Seg.git\ncd Sat-Seg\nconda env create --file environment.yml\nconda activate sat_clas\npython -m pip install --no-deps -e .\nhf auth login\npython -m src.models.sam3_loader --download-missing\nsat-clas serve', after='Then open <code>http://127.0.0.1:8765</code> in your browser. The project was tested with an RTX 3090.'),
        dict(kind='table', heading='What else it can do', columns=['Task', 'How it works'], rows=[
            ['Compare two dates', 'Load a picture from before and one from after. The app aligns them and marks what is new and what is gone.'],
            ['Use your own pictures', 'PNG, JPEG, or GeoTIFF. With a GeoTIFF, the results also get their place on the map.'],
            ['Export', 'GeoJSON, CSV, and a picture with the outlines and labels.'],
            ['Train a classifier', 'From your own labeled tiles, you can train a small model that sorts pictures into classes.'],
        ]),
        dict(kind='questions', heading='Questions about satellite image segmentation', items=[
            ('What is SAM 3?', 'A model by Meta that takes a picture and a short text such as “tree” and outlines everything that fits. It runs on your own graphics card.'),
            ('Are these satellite pictures?', 'The built-in ones are taken from planes, which shows more detail: Berlin in spring 2025, and the United States without Alaska and Hawaii. You can load your own satellite pictures.'),
            ('How much graphics memory does SAM 3 need?', f'In this project, {FOUND["most_graphics_memory_gb"]} GB with one square at a time and the full 32-bit numbers. Windows and other programs need some of the card as well.'),
            ('How long does it take?', f'The walk above took {FOUND["seconds_for_the_walk"]:.0f} seconds on an RTX 3090, plus about half a minute to load the model.'),
            ('For which places does it work?', 'Places and addresses can be found worldwide, as far as OpenStreetMap has them. Photos are built in for Berlin and the contiguous United States. For other regions, load a picture or add a WMS service in the settings.'),
            ('How large can an area be?', 'Up to 25 square kilometers, 4 million pixels, or 25 squares, whichever comes first. A route can have 15 kilometers.'),
            ('How accurate is it?', 'That hasn’t been measured yet. Trees without leaves are often missed, and sidewalks and squares usually stay unlabeled. Check the outlines before you rely on them.'),
            ('Does anything leave my computer?', 'Search words, the chosen area, and the ends of a route go to public map services. Your own pictures and the model stay on your computer.'),
            ('Is it free?', 'The code is, under the MIT license. SAM 3, the photos, and the map data have their own terms.'),
        ]),
    ])
