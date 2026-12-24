REPO = 'https://github.com/GhoshSrinjoy/Image-Editing'
APP = 'https://ghoshsrinjoy.github.io/Image-Editing/'


def result(name, file, command, alt, about='', width=1000, height=667, clear=False, note=''):
    return dict(name=name, about=about, screen=dict(show='picture', file=f'imgedit-{file}.webp', width=width, height=height, zoom=1, clear=clear, alt=alt, note=note or f'<code>imgedit photo.jpg {command}</code>'))


PAGE = dict(
    title='imgedit: Offline Background Remover, Free and Open Source',
    heading='<em>imgedit.</em>', published='2026-12-24', updated='2026-12-24',
    intro='imgedit removes the background from photos and keeps fine hair. It also crops, resizes, recolors, and converts them. It runs in your browser or in the terminal, always on your own device, so your pictures are never uploaded.',
    description='Remove the background from photos on your own device, without uploading them. Keeps fine hair, handles whole folders, no account or watermark. Open source.',
    links=[('Open the editor', APP), ('View on GitHub', REPO)],
    preview='A cat in front of a yellow background. The original photo showed it on grass.',
    walk=dict(steps=[
        dict(name='Open a photo', show='picture', file='imgedit-app.webp', width=1440, height=860, focus=(0, 40), zoom=2.4, time=11,
             alt='The editor in the browser: a cat on grass, and on the right a panel with tools for the background, colors, filters, and export.',
             text='The editor is a web page, but the work happens on your device. Drop a photo onto it, or paste one.',
             spots=[(10.7, 6.7, 'Open', 'Any picture your browser can show, and also PSD files.'),
                    (91.4, 21.3, 'Model', 'Decides what belongs to the subject. The page picks the best one that your device can run.'),
                    (97.3, 35.4, 'One click', 'Removes the background.'),
                    (84.6, 58.6, 'More tools', 'Colors, filters, cropping, resizing, and a batch mode for many files.'),
                    (63.3, 96.4, 'Nothing is uploaded', 'The page only loads its own program and the model.')]),
        dict(name='Remove the background', show='compare', before='imgedit-photo.webp', after='imgedit-cutout.webp', width=1400, height=934, time=10,
             alt=('A gray cat lying on grass.', 'The same cat without the grass. Its whiskers are still there.'), names=('Photo', 'Result'),
             note='Made with the model Best. Photo: CC0, from Wikimedia Commons.',
             text='Drag the line, or move the mouse over the picture. Look at the whiskers and the fur on the ears.'),
        dict(name='How the edge gets sharp', show='flow', time=13,
             text='A model alone only delivers a rough outline. The two steps after it decide how good the edge looks.',
             nodes=[dict(id='photo', at=(1, 1), icon='image', name='Your photo', text='In full size. The one with the cat has 1600 × 1067 pixels.'),
                    dict(id='small', at=(2, 1), icon='expand', name='Small copy', about='up to 1024 × 1024', text='The model would be too slow for the full size.'),
                    dict(id='model', at=(3, 1), icon='chip', name='Model', about='finds the subject', text='Says for each point how much it belongs to the subject. The result is still blurry.'),
                    dict(id='edge', at=(3, 2), icon='scan', name='Edge filter', about='in full size', text='Compares the rough outline with the photo and moves it to the real edge, down to single hairs.'),
                    dict(id='color', at=(2, 2), icon='layers', name='Clean colors', about='no halo', text='Between hairs, the old background shines through. Its color is taken out, so no green rim stays.'),
                    dict(id='file', at=(1, 2), icon='check', name='Your file', about='transparent, or a new background', text='As PNG or WebP with transparency, or as JPEG.')],
             links=[('photo', 'small'), ('small', 'model'), ('model', 'edge'), ('edge', 'color'), ('color', 'file')]),
        dict(name='Choose a model', show='pick', ask='Choose a model', time=11,
             text='A larger model takes longer to load but understands the picture better. Both results come from the same photo.',
             items=[result('Best', 'cutout', '-r -m best', 'The whole cat, cut out cleanly.', '115 MB in the browser', 1400, 934, True, 'Keeps the whole cat.'),
                    result('Fast', 'fast', '-r -m fast', 'Only the head is left. The body is almost gone.', '5 MB', 1400, 934, True, 'Loses most of the body, but is loaded in a moment.')]),
        dict(name='Put something behind it', show='pick', ask='New background', time=11,
             text='Leave it transparent, or choose a color, a blurred copy of the photo, or another picture. The model doesn’t have to run again for that.',
             items=[result('Blurred', 'blur', '-r --bg blur', 'The cat is sharp, and the grass behind it is blurred.', 'Like a portrait photo'),
                    result('A color', 'color', '-r --bg #f3b63f', 'The cat in front of plain yellow.', 'Any color'),
                    result('White', 'white', '-r --bg white', 'The cat in front of white.', 'For shops and documents')]),
        dict(name='Change the rest', show='pick', ask='Choose a tool', time=14,
             text='These need no model and take a few hundredths of a second. In the browser, you can take back any single step, even an earlier one.',
             items=[result('Swap light and dark', 'invert', '--invert lightness', 'Dark parts are light and light parts are dark, but the colors stay.', 'Colors stay'),
                    result('Stronger colors', 'vivid', '--saturation 0.5 --contrast 0.2 --sharpen', 'The photo with stronger colors and more contrast.', 'Three changes at once'),
                    result('Grayscale', 'gray', '--grayscale', 'The photo without colors.'),
                    result('Sepia', 'sepia', '--sepia', 'The photo in brown tones.', 'Like an old photo'),
                    result('Black and white', 'threshold', '--threshold 128', 'Only black and white areas, without gray.', 'For scans and stencils')]),
        dict(name='Or use the terminal', show='window', title='Terminal', file='imgedit/terminal.txt', time=11, pace=200, note='Real output on an Intel i7-13700K, without a graphics card.', marks=['188 ms', '0.01 s', '0.03 s'],
             text='The same program also works without a window. It takes single files or whole folders and does the steps in the order you write them.'),
    ]),
    sections=[
        dict(kind='table', heading='Which model to choose', text='The browser loads a model once and keeps it.', columns=['In the editor', 'Good for', 'Download'], rows=[
            ['Best', 'Hair, fur, and fine detail. Needs WebGPU, which lets a page use your graphics card', '115 MB'],
            ['Balanced', 'Whole subjects, in any browser', '99 or 192 MB'],
            ['Portrait', 'People', '7 to 26 MB'],
            ['Fast', 'A quick try with a simple photo', '5 MB'],
            ['Remove plain background', 'Scans, logos, and studio photos', 'Nothing'],
        ]),
        dict(kind='table', heading='How fast it is', text='The first version of this project was a window around the Python package rembg. Both were measured on the same computer (Intel i7-13700K) with the model U²-Net.', columns=['Remove the background', 'First version', 'imgedit'], rows=[
            ['Photo with 24 million pixels', '9.2 s', '0.81 s'],
            ['Photo with 600 × 399 pixels', '0.60 s', '0.61 s, including starting the program'],
        ]),
        dict(kind='code', heading='Get it for the terminal', text='You build it from the code. On Windows, use <code>./build.ps1</code> in PowerShell instead of <code>make</code>. Everything that needs a model uses ONNX Runtime. Windows 11 already has it. On Linux and macOS, <code>make runtime</code> gets it.', code='git clone https://github.com/GhoshSrinjoy/Image-Editing.git\ncd Image-Editing\nmake\n\nimgedit photo.jpg -r -o cutout.png\nimgedit shots/ -r --trim -o cutouts/\nimgedit scan.png --key -o scan-cut.png', after='The last three lines cut out one photo, cut out a whole folder and trim the borders, and remove a plain background without a model.'),
        dict(kind='questions', heading='Questions about removing backgrounds', items=[
            ('How can I remove a background without uploading the photo?', f'Open <a href="{APP}" target="_blank" rel="noopener noreferrer">the editor</a>, drop the photo onto it, and press Remove background. The model comes to your browser instead of your photo going to a server.'),
            ('Does it work offline?', 'The version for the terminal does, once its model is there. The web page needs the internet to load its program.'),
            ('Is it really free?', 'Yes. There is no account, no watermark, and no limit, and the result has the full size of your photo. The code is under the MIT license.'),
            ('Can it do many photos at once?', 'Yes. In the editor, open Batch and choose the files. You get them back as one ZIP file. In the terminal, give it a folder.'),
            ('What if it removes the wrong part?', 'Try another model first, because each one sees a photo differently. “Keep background, remove subject” turns the result around. There is no brush for painting the outline by hand.'),
            ('Do I need a graphics card?', 'No, but the best model needs one in the browser. Without it, the page uses the next smaller one.'),
            ('Which files does it save?', 'PNG, JPEG, BMP, and a few more, and in the browser also WebP. Choose PNG or WebP to keep the background transparent.'),
        ]),
    ])
