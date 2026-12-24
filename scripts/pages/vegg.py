from charts import bars

REPO = 'https://github.com/GhoshSrinjoy/vegg'


def trap(name, about, cells, note):
    return dict(name=name, about=about, screen=dict(show='window', code=True, title='export.csv, the first lines', file='vegg/export.csv.txt', cells=cells, note=note))


# "What is the best compression for my data?" in the README: one export of 135.5 MB, saved in eight ways.
SIZES = [
    ('DCZ, smallest', 'byte for byte', 21.1),
    ('DCZ, default', 'byte for byte', 21.9),
    ('Parquet, smallest', 'for analysis', 26.3),
    ('CSV with xz', '', 35.6),
    ('Parquet, default', 'for analysis', 37.6),
    ('CSV with zstd', '', 44.0),
    ('CSV with gzip', '', 49.6),
    ('Parquet with Snappy', 'for older programs', 56.5),
]

PAGE = dict(
    title='vegg: Convert CSV to Parquet Without Losing Leading Zeros',
    heading='<em>vegg.</em>', published='2026-12-24', updated='2026-12-24',
    intro='vegg converts and compresses CSV, JSON, Parquet, and Arrow files without changing a value. Zip codes keep their zeros, long numbers keep every digit, and broken rows are set aside instead of stopping the job.',
    description='A command-line tool that converts CSV to Parquet without changing values: zip codes keep their leading zeros, and long numbers keep every digit.',
    links=[('View on GitHub', REPO)],
    preview='The first lines of a CSV file, with the zip codes highlighted.',
    walk=dict(steps=[
        dict(name='A file with traps', show='pick', top=True, ask='Choose a trap', time=16,
             text='This export has two million rows. Every column looks harmless, but five things in it often go wrong.',
             items=[trap('Zip codes', '07919', (4,), 'As a number, 07919 becomes 7919.'),
                    trap('Phone numbers', '+4915101234567', (6,), 'As a number, it loses the plus sign.'),
                    trap('Long numbers', '20 digits', (7,), 'Too long for the usual integers. Some programs round the number.'),
                    trap('The letters NA', 'Missing, or Namibia?', (3, 5), 'In the price column, a value is missing. In the country column, it is a country.'),
                    trap('Time zones', '+05:30', (1,), 'Some programs keep the moment but forget the time zone.')]),
        dict(name='What happens in pandas', show='window', title='Terminal', file='vegg/pandas.txt', time=12, pace=150, marks=['7919', '4915101234567', 'NaN'], note='Real output of pandas 3.1.2 without any options.',
             text='pandas takes everything that looks like a number for a number. The zeros and the plus signs are gone, and Namibia is a missing value.'),
        dict(name='Convert it with vegg', show='window', title='Terminal', file='vegg/convert.txt', time=12, pace=420, marks=['vegg convert export.csv export.parquet', 'in 0.09 s', 'kept as text', 'stored exactly'], note='Real output on a desktop processor with 24 threads (i7-13700K).',
             text='vegg only uses a number if it can restore exactly the same characters. Otherwise the column stays text, and vegg says why.'),
        dict(name='Compare five tools', show='table', time=14, columns=['Changed values', 'vegg', 'Polars', 'DuckDB', 'pyarrow', 'pandas'], marks=['200,000', '2,000,000', '285,714', 'lost'],
             note='Default settings, two million rows. Polars 2.2, DuckDB 2.0, pyarrow 27, pandas 3.1.',
             text='The same file, converted with each tool’s default settings. The other tools can do it right, too, if you name the type of each column yourself.',
             rows=[['Zip codes', '0', '200,000', '0', '200,000', '200,000'],
                   ['Phone numbers', '0', '0', '0', '2,000,000', '2,000,000'],
                   ['Numbers with 20 digits', '0', '0', '2,000,000', '2,000,000', '0'],
                   ['NA for Namibia', '0', '0', '0', '0', '285,714'],
                   ['Time zone', 'kept', 'kept', 'lost', 'lost', 'kept']]),
        dict(name='Set broken rows aside', show='window', title='Terminal', file='vegg/messy.txt', time=13, pace=330, marks=['2 malformed rows moved', 'EXTRA', '"user600000'], note='Real output for a test file with a million rows.',
             text='One row has a field too many, and in another a quote never closes. vegg converts the rest and saves these two in a file of their own. The other four tools stopped with an error.'),
        dict(name='Make it smaller', show='chart', title='One file of 135.5 MB, saved in eight ways', time=12,
             html=bars([(name, about, size, f'{size} MB') for name, about, size in SIZES], 60, strong=('DCZ, smallest', 'DCZ, default')),
             note='Measured for the project’s README with an export of two million orders.',
             text='DCZ is vegg’s own format. It gives you back the original CSV file, byte for byte. Parquet is the better choice if you want to analyze the data.'),
        dict(name='How DCZ does it', show='flow', time=14,
             text='An ordinary compression program sees a CSV file as one long text. DCZ takes it apart into columns, because the values in a column resemble each other.',
             nodes=[dict(id='csv', at=(1, 1), icon='document', name='CSV file', text='vegg also notes how each row was written, with its quotes and line ends.'),
                    dict(id='columns', at=(2, 1), icon='layers', name='Columns', text='Each column gets the method that suits it.'),
                    dict(id='numbers', at=(1, 2), icon='chart', name='Numbers', about='only the steps', text='For 1001, 1002, 1003, it’s enough to save the first number and the steps between them.'),
                    dict(id='words', at=(2, 2), icon='swap', name='Repeated words', about='a short list', text='Each word is saved once. The rows only say which word of the list they mean.'),
                    dict(id='rest', at=(3, 2), icon='code', name='The rest', about='as it is', text='Kept character by character.'),
                    dict(id='pack', at=(2, 3), icon='box', name='Compression', about='zstd', text='A general method makes the result smaller once more.'),
                    dict(id='dcz', at=(3, 3), icon='check', name='DCZ file', about='checked', text='vegg reads every part back before it counts as saved, and adds a checksum.')],
             links=[('csv', 'columns'), ('columns', 'numbers'), ('columns', 'words'), ('columns', 'rest'), ('numbers', 'pack'), ('words', 'pack'), ('rest', 'pack'), ('pack', 'dcz')]),
    ]),
    sections=[
        dict(kind='code', heading='Install it', text='vegg isn’t in the package registries yet, so get the code first. The fast version needs <a href="https://rustup.rs/" target="_blank" rel="noopener noreferrer">Rust</a> 1.88 or newer.', code='git clone https://github.com/GhoshSrinjoy/vegg.git\ncd vegg\ncargo install --path native/cli --locked\nvegg convert data.csv data.parquet', after='To use it in Python, run <code>pip install ".[arrow]"</code> in the same folder. That works without Rust and follows the same rules, but it needed 8.5 seconds for the file above instead of 0.09.'),
        dict(kind='table', heading='What happens to your values', text='The type is chosen for a whole column, and only if every value fits.', columns=['In the file', 'Saved as', 'Why'], rows=[
            ['007 or 02134', 'Text', 'Zeros at the start have a meaning'],
            ['+4915112345678', 'Text', 'A plus sign usually means a phone number'],
            ['18446744073709551615', 'Decimal number with 20 digits', 'Too long for an integer with 64 bits'],
            ['19.99', 'Decimal number', 'Can be restored exactly'],
            ['2024-01-02T03:04:05+05:30', 'Time with its time zone', 'Both parts matter'],
            ['NA among numbers', 'Missing value', 'A common sign for a gap'],
            ['NA among words', 'The text NA', 'It could be Namibia'],
        ]),
        dict(kind='questions', heading='Questions about CSV and Parquet', items=[
            ('Why do zip codes lose their leading zeros?', 'A CSV file doesn’t say which type a column has, so every program has to guess. A column with nothing but digits looks like numbers, and the number 02134 is written as 2134.'),
            ('How do I keep leading zeros in pandas?', 'Say that the column is text: <code>pd.read_csv("data.csv", dtype={"zip": str})</code>. If a column of words contains the letters NA, also add <code>keep_default_na=False, na_values={"price": ["NA"]}</code>, with the columns in which NA does mean a gap. You have to know all of this beforehand. vegg finds it out itself.'),
            ('What is Parquet?', 'A file format for tables that saves them column by column. The files are much smaller than CSV, and programs such as pandas, Polars, DuckDB, and Spark can read single columns without loading the rest.'),
            ('When should I use DCZ instead of Parquet?', 'When you want to keep or send a CSV file and need the exact original back. Only vegg can open DCZ files, so use Parquet for data that other programs should read.'),
            ('Which files can it read?', 'CSV, TSV, JSON Lines, Parquet, Arrow, and DCZ. The Python version with pyarrow can also handle ORC, Excel, and JSON lists.'),
            ('Does it work with files larger than my memory?', 'Yes. vegg reads a file piece by piece and adjusts the pieces to the free memory.'),
            ('Is it free?', 'For private projects, research, teaching, and other noncommercial purposes, yes. The license is PolyForm Noncommercial. For commercial use, you need permission.'),
        ]),
    ])
