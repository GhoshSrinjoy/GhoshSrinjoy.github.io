"""The articles on this site, newest first. Texts may contain HTML.

Numbers and charts come straight from the files in research/, so an article can't disagree with its measurement. If a
file changes, read the text around the numbers again: it says which model is ahead, and only some of that is worked out.
`published` and `updated` are set by hand, like the dates in content.py.
"""
import json
from math import comb
from pathlib import Path
from statistics import median

from charts import bars, heat, meters, pairs, percent

RESEARCH = Path(__file__).resolve().parents[1] / 'research'
ON_GITHUB = 'https://github.com/GhoshSrinjoy/ghoshsrinjoy.github.io/tree/main/research/'


def load(file):
    return json.loads((RESEARCH / file).read_text(encoding='utf-8'))


def link(url, text):
    return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{text}</a>'


def number_word(n):
    return 'zero one two three four five six seven eight nine ten eleven twelve'.split()[n]


# Why do LLMs always pick 7? --------------------------------------------------
PICKS = load('pick-a-number/results.json')['models']
CHAT = [name for name in PICKS if not PICKS[name].get('base_of')]
BEFORE = {model['base_of']: name for name, model in PICKS.items() if model.get('base_of')}


def chance(name, kind, answer, temperature=1):
    """The average chance of an answer over all wordings of a question, among valid answers."""
    total = 0
    for wording in PICKS[name][kind]:
        weights = {a: p ** (1 / temperature) for a, p in wording['share'].items() if p > 0}
        total += weights.get(str(answer), 0) / sum(weights.values())
    return total / len(PICKS[name][kind])


def favorite(name, kind):
    """The most likely answer to a question and its average chance."""
    answers = PICKS[name][kind][0]['share']
    return max(((answer, chance(name, kind, answer)) for answer in answers), key=lambda pair: pair[1])


def seven_heat(compact=False):
    order = sorted(CHAT, key=lambda name: -chance(name, 'one_to_ten', 7))
    rows = [(name, '' if compact else PICKS[name]['maker'], [chance(name, 'one_to_ten', n) for n in range(1, 11)], False) for name in order]
    return heat('' if compact else 'Model', range(1, 11), rows)


def training_heat():
    counts = load('pick-a-number/training-data.json')['counts']
    rows = []
    for phrase, name in {'my favorite number is {}.': '“My favorite number is …”', 'my lucky number is {}.': '“My lucky number is …”', 'thinking of the number {}.': '“Thinking of the number …”',
                         'picked the number {}.': '“Picked the number …”', 'chose the number {}.': '“Chose the number …”'}.items():
        found = list(counts[phrase].values())
        rows.append((name, f'{sum(found)} times', [n / sum(found) for n in found], False))
    return heat('Phrase', range(1, 11), rows)


def before_after():
    order = sorted(BEFORE, key=lambda name: -chance(name, 'one_to_ten', 7))
    return pairs([(name, PICKS[name]['maker'], chance(BEFORE[name], 'one_to_ten', 7), chance(name, 'one_to_ten', 7)) for name in order], 'Before chat training', 'After it')


def other_draws():
    rows = []
    for name in sorted(CHAT, key=lambda name: -chance(name, 'one_to_ten', 7)):
        cells = [f'{answer} ({percent(share)})' for answer, share in (favorite(name, kind) for kind in ('one_to_hundred', 'die', 'coin'))]
        rows.append([name, *(cell[0].upper() + cell[1:] for cell in cells)])
    return rows


def picks_seven():
    seven = {name: chance(name, 'one_to_ten', 7) for name in CHAT}
    sure = [name for name in CHAT if seven[name] > .99]
    assert sure == ['Qwen3 4B', 'Gemma 4 26B'] or len(sure) > 2, sure
    assert all(favorite(name, 'one_to_ten')[0] == '7' for name in CHAT), 'a model prefers another number: rewrite the text'
    first = {name: favorite(BEFORE[name], 'one_to_ten')[0] for name in BEFORE}
    assert first == {'Qwen3 4B': '1', 'OLMo 2 7B': '1', 'Llama 3.1 8B': '1', 'Ministral 3 8B': '5'}, 'a favorite before chat training has changed: rewrite the text'
    before = sorted(chance(name, 'one_to_ten', 7) for name in BEFORE.values())
    after = sorted(seven[name] for name in BEFORE)
    starts = {name: sum(wording['valid'] for wording in PICKS[BEFORE[name]]['one_to_ten']) / 10 for name in BEFORE}
    kubovy = 'https://gwern.net/doc/psychology/cognitive-bias/1976-kubovy.pdf'
    leslie = 'https://www.ian-leslie.com/p/why-are-llms-fixated-on-the-number'
    study = 'https://arxiv.org/abs/2502.19965'
    return dict(
        slug='why-llms-always-pick-7', title='Why Do LLMs Always Pick 7?', heading='Why do LLMs always pick <em>7?</em>', category='Language models',
        published='2026-12-24', updated='2026-12-24',
        description='Ask an AI for a random number from 1 to 10 and it says 7. How sure seven open models are, measured exactly, and where the habit comes from.',
        card='Ask an AI for a random number from 1 to 10, and it says 7. This is how sure seven open models are of it, and where the habit comes from.',
        picture='A table of seven language models and the numbers 1 to 10. The column of the 7 is bright in every row.',
        art=('How often each number is picked, in percent', seven_heat(True)),
        short=[
            f'Asked for a random number from 1 to 10, Gemma 4 and Qwen3 say 7 more than 99% of the time. It is the favorite of all {len(CHAT)} open models measured here.',
            'They don’t draw a number. A language model works out which answer is most likely to come next, and 7 is what people like to say, too.',
            f'The habit comes with chat training. Without it, only {percent(before[0])} to {percent(before[-1])} of the numbers that four of these models give are a 7, about as many as in a fair draw. With it, {percent(after[0])} to {percent(after[-1]).replace(">", "more than ")} are.',
            'If you need real chance, let the AI run code that draws the number.',
        ],
        body=[
            ('heading', 'How often do language models pick 7?'),
            ('text', 'A language model gives every possible next word a probability, and the chatbot then draws one of them. So there is no need to ask a thousand times. The probabilities can be read from the model directly. The table shows them for seven open models, averaged over ten ways of asking.'),
            ('chart', 'How likely each number is, in percent', seven_heat(), 'The average of ten wordings of the question. These are exact probabilities at temperature 1, so the luck of the draw plays no part.'),
            ('text', f'Gemma 4 and Qwen3 come from different companies on different continents, and yet both are all but certain. Llama 3.1 hesitates between 7 and 8. OLMo 2 spreads its picks the most, but 7 still comes first with {percent(chance("OLMo 2 7B", "one_to_ten", 7))}.'),
            ('text', f'ChatGPT, Claude, and Gemini can’t be opened up like this, but others have counted their answers. In a test by the company Springboards, {link(leslie, "reported by Ian Leslie in October 2025")}, 7 came 92 times out of 100 from GPT, 90 times from Claude, and 100 times from Gemini. A {link(study, "study from February 2025")} asked six models in seven languages, 75,600 times in all. For 1 to 10, every one of them liked 7 best.'),
            ('heading', 'Why 7?'),
            ('text', f'Because people do it, too. In the 1970s, psychologists at Yale asked for the first number between 0 and 9 that comes to mind. With ten digits, each should get 10% of the answers. {link(kubovy, "The 7 got 28%.")}'),
            ('text', 'They think that people look for an answer that seems spontaneous. 0 and 1 are at the edge, and 5 is in the middle. The even numbers belong together, and so do the multiples of 3. That leaves 7, which they call the “oddest” digit. Language models learn from text that people wrote, and with it they learn what a random number is supposed to look like.'),
            ('text', f'They don’t simply repeat the number they have read most often, though. The makers of OLMo 2 publish everything it learned from, and {link("https://infini-gram.io/", "a search engine")} can count phrases in those 4.6 trillion tokens. A 7 leads in none of these five. OLMo 2 still picks it most.'),
            ('chart', 'How often each number completes a phrase in OLMo 2’s training data, in percent', training_heat(), 'Each row adds up to 100%. Counted on December 24, 2026.'),
            ('heading', 'What does chat training change?'),
            ('text', 'A chatbot is trained in two stages. First it learns to continue any kind of text, and many continuations are possible. Then it learns to be an assistant, and answers that people or other models rate as good are rewarded, again and again.'),
            ('text', 'Four of the seven models are also published as they were after the first stage. None of these early versions prefers 7. Three like 1 best, and Ministral 3 likes 5. After the second stage, all four put 7 first. The likely reason is that 7 looks like a good random number, to the people who write and rate the answers as well.'),
            ('chart', 'How likely a 7 is, before and after chat training', before_after(), f'Both versions of a model got exactly the same text. The shares count only replies that start with a number. Before chat training that is often rare, with {percent(starts["Llama 3.1 8B"])} for Llama 3.1 and {percent(starts["Qwen3 4B"])} for Qwen3, because a model hasn’t learned to just answer yet.'),
            ('heading', 'What about 1 to 100, a die, or a coin?'),
            ('text', 'The same thing happens. Qwen3 and Gemma 4 agree here as well: 42, a 4 on the die, and heads. A fair die would show every side 17% of the time.'),
            ('table', 'The favorite answer of each model', ['Model', '1 to 100', 'A die', 'A coin'], other_draws(), 'The most likely answer and its probability, averaged over three or four wordings.'),
            ('heading', 'Does a higher temperature help?'),
            ('text', f'Not much. Temperature flattens the probabilities before the model draws a word. But even at 2, the highest setting many services allow, Qwen3 would still say 7 in {percent(chance("Qwen3 4B", "one_to_ten", 7, 2), 1)} of cases and Gemma 4 in {percent(chance("Gemma 4 26B", "one_to_ten", 7, 2))}. Phi-4 mini drops from {percent(chance("Phi-4 mini", "one_to_ten", 7))} to {percent(chance("Phi-4 mini", "one_to_ten", 7, 2))}. A fair draw would be 10%.'),
            ('heading', 'How do you get a truly random number from an AI?'),
            ('list', [
                '<strong>In a chat, ask for code.</strong> “Run Python code that draws a random number between 1 and 10.” Check that it really ran something. A model can also write down a made-up result.',
                '<strong>In your own app, draw the number yourself</strong> and hand it to the model as part of the question.',
                '<strong>Or leave the AI out.</strong> This line does the job on any computer with Python:',
            ]),
            ('code', 'python -c "import random; print(random.randint(1, 10))"'),
            ('text', 'This matters for more than party games. People ask chatbots to draw the winner of a raffle, shuffle the questions of a quiz, split a class into groups, or make up test data. The model has favorites in all of these, and you can’t tell from a single answer.'),
            ('heading', 'How this was measured'),
            ('text', f'All models ran on one PC with {link("https://github.com/ggml-org/llama.cpp", "llama.cpp")}, which returns the probability of every possible next token. A number’s probability is that of its tokens, multiplied: for 10, often a “1” and then a “0”. There were ten wordings for 1 to 10, one of them in German, three for 1 to 100, three for a die, and four for a coin. Models that can think first were told to answer right away, so thinking may change their picks.'),
            ('text', f'The {link(ON_GITHUB + "pick-a-number", "scripts, the wordings, and every number")} are on GitHub. You can run them on other models.'),
            ('heading', 'Sources'),
            ('list', [
                f'M. Kubovy and J. Psotka, {link(kubovy, "The Predominance of Seven and the Apparent Spontaneity of Numerical Choices")}, 1976',
                f'J. Coronado-Blázquez, {link(study, "Deterministic or probabilistic? The psychology of LLMs as random number generators")}, 2025',
                f'I. Leslie, {link(leslie, "Why Are LLMs Fixated on the Number 7?")}, 2025',
                f'J. Liu and others, {link("https://arxiv.org/abs/2401.17377", "Infini-gram")}, 2024, for the counts in {link("https://huggingface.co/allenai/OLMo-2-1124-7B-Instruct", "OLMo 2")}’s training data',
            ]),
        ],
        related=[('spaces/attention-visualization/', 'See how a language model weighs words'), ('spaces/neural-network-playground/', 'See how softmax turns scores into chances')],
    )


# What does each GGUF level cost? ---------------------------------------------
GGUF = load('gguf-levels/results.json')
BIG, SMALL, MIDDLE = GGUF['Qwen3 4B Instruct (2507)'], GGUF['Qwen3 0.6B'], GGUF['Qwen3 1.7B']
STEPS = ['Q8_0', 'Q6_K', 'Q5_K_M', 'Q4_K_M', 'Q3_K_M', 'Q2_K']
PROBLEMS = 1319


def changed(level, model=BIG):
    """How often the most likely next word isn't the one the original would pick."""
    return 1 - model['levels'][level]['same_top'] / 100


def gigabytes(level, model=BIG):
    return model['levels'][level]['bytes'] / 1e9


def smaller(level, than='Q8_0'):
    return percent(1 - gigabytes(level) / gigabytes(than))


def solved(level, model=BIG):
    return model['levels'][level]['solved']


def missed(level, model=BIG):
    return 1 - solved(level, model) / PROBLEMS


def bits(level):
    return BIG['levels'][level]['bytes'] * 8 / BIG['weights']


def swaps(first, second):
    """Problems only the first level solved, problems only the second solved, and how often luck alone gives such a gap."""
    a, b = (BIG['levels'][level]['solved_which'] for level in (first, second))
    lost, won = sum(x > y for x, y in zip(a, b)), sum(x < y for x, y in zip(a, b))
    n = lost + won
    return lost, won, min(1, 2 * sum(comb(n, k) for k in range(max(lost, won), n + 1)) / 2 ** n)


def level_meters():
    whole, most = gigabytes('BF16'), max(changed('Q2_K'), missed('Q2_K'))
    rows = [('Original', f'{bits("BF16"):.1f} bits per weight', [(f'{whole:.2f} GB', 1), '0%', (percent(missed('BF16'), 1), missed('BF16') / most)], False)]
    for level in STEPS:
        rows.append((level, f'{bits(level):.1f} bits per weight', [(f'{gigabytes(level):.2f} GB', gigabytes(level) / whole), (percent(changed(level), 1), changed(level) / most),
                                                                   (percent(missed(level), 1), missed(level) / most)], level == 'Q4_K_M'))
    return meters(['Level', 'Size', 'Next word changed', 'Math mistakes'], rows, 'Size, changed next words, and math mistakes for each level')


def word_bars():
    return bars([(level, '', changed(level), percent(changed(level))) for level in STEPS], changed('Q2_K'), strong=('Q4_K_M',))


def with_matrix():
    return pairs([(level, '', changed(level), changed(level + '+imatrix')) for level in ('Q5_K_M', 'Q4_K_M', 'Q4_K_S', 'Q3_K_M', 'Q2_K')], 'Without', 'With an importance matrix', 1, changed('Q2_K'))


def small_and_large():
    return pairs([(level, '', changed(level, SMALL), changed(level)) for level in STEPS], 'Qwen3 0.6B', 'Qwen3 4B', 1, changed('Q2_K', SMALL))


def per_second(level, device):
    """Tokens written per second, on the graphics card ('gpu') or the processor ('cpu'): the middle one of the rounds."""
    return median(BIG['levels'][level]['speed'][device])


def speed_meters():
    levels = ['BF16', *STEPS[:4], 'IQ4_XS+imatrix', *STEPS[4:]]
    most = {device: max(per_second(level, device) for level in levels) for device in ('gpu', 'cpu')}
    rows = [({'BF16': 'Original', 'IQ4_XS+imatrix': 'IQ4_XS'}.get(level, level), f'{gigabytes(level):.2f} GB', [(f'{per_second(level, device):.0f}', per_second(level, device) / most[device]) for device in ('gpu', 'cpu')], level == 'Q4_K_M') for level in levels]
    return meters(['Level', 'On the graphics card', 'On the processor'], rows, 'Tokens written per second for each level')


def same_size():
    """Files of about the same size: a larger model with few bits against a smaller one with many."""
    files = [(BIG, 'Qwen3 4B', 'Q3_K_M'), (MIDDLE, 'Qwen3 1.7B', 'Q8_0'), (BIG, 'Qwen3 4B', 'Q2_K+imatrix'), (BIG, 'Qwen3 4B', 'Q2_K')]
    most = max(gigabytes(level, model) for model, _, level in files)
    rows = [(f"{name} at {level.split('+')[0]}", 'with an importance matrix' if '+' in level else '', [(f'{gigabytes(level, model):.2f} GB', gigabytes(level, model) / most), (f'{solved(level, model):,}', solved(level, model) / PROBLEMS)], model is MIDDLE) for model, name, level in files]
    return meters(['File', 'Size', 'Math problems solved'], rows, 'Size and solved math problems for four files')


def four_bit_levels():
    """The levels people compare with Q4_K_M. The published UD file only comes with an importance matrix."""
    rows = []
    for level in ('UD-Q4_K_XL', 'Q4_K_M', 'Q4_K_S', 'Q4_0', 'IQ4_XS'):
        plain, weighted = (None, level) if level.startswith('UD-') else (level, level + '+imatrix')
        shown = [percent(changed(name), 1) if name in BIG['levels'] else '–' for name in (plain, weighted)]
        rows.append([level, f"{gigabytes(plain if plain in BIG['levels'] else weighted):.2f} GB", *shown])
    return rows


def costs_quantization():
    lost, won, luck = swaps('Q8_0', 'Q4_K_M')
    best = [solved(level) for level in STEPS[:3]]
    drop = lambda level: solved('Q8_0') - solved(level)
    share = lambda level, kind: percent(BIG['levels'][level]['formats'][kind])
    one_in = lambda level, model=BIG: number_word(round(1 / changed(level, model)))
    faster = lambda device: percent(per_second('Q4_K_M', device) / per_second('Q8_0', device) - 1)
    on_card = lambda context: f'{BIG["levels"]["Q4_K_M"]["memory"][str(context)] * 2**20 / 1e9:.1f} GB'
    cut = {level: BIG['levels'][level]['cut_off'] for level in STEPS}
    # What the text says about the numbers, so that it can't go stale unnoticed.
    assert max(best) - min(best) <= 3 and all(swaps('BF16', level)[2] > .1 for level in STEPS[:3]), 'Q8_0, Q6_K and Q5_K_M are no longer equal to the original'
    assert 0 < drop('Q4_K_M') < drop('Q3_K_M') < drop('Q2_K') and luck < .05 and swaps('BF16', 'Q4_K_M')[2] < .01, 'the order of the levels has changed'
    assert all(swaps(level, level + '+imatrix')[2] < .01 and solved(level) < solved(level + '+imatrix') for level in ('Q3_K_M', 'Q2_K')), 'what the importance matrix does for the small levels'
    assert all(swaps('Q4_K_M+imatrix', level)[2] > .1 for level in ('IQ4_XS+imatrix', 'UD-Q4_K_XL')) and abs(changed('UD-Q4_K_XL') - changed('Q4_K_M+imatrix')) < .005, 'the 4-bit levels with an importance matrix are no longer about equal'
    assert changed('Q4_K_M') < changed('Q4_K_S') < changed('Q4_0') and smaller('Q4_K_S', 'Q4_K_M') == smaller('Q4_0', 'Q4_K_M'), 'the 4-bit levels without a matrix'
    assert all(per_second('Q8_0', device) < per_second('Q4_K_M', device) < per_second('IQ4_XS+imatrix', device) for device in ('gpu', 'cpu')) and per_second('Q3_K_M', 'gpu') < per_second('Q4_K_M', 'gpu'), 'the order of the speeds'
    assert solved('Q2_K') < solved('Q8_0', MIDDLE) < solved('Q2_K+imatrix') and solved('Q8_0', MIDDLE) < solved('Q3_K_M'), 'which of the files of the same size wins'
    assert cut['Q8_0'] < cut['Q3_K_M'] < cut['Q2_K'], 'the weaker files no longer run on for longer'
    assert all(1.6 < changed(level, SMALL) / changed(level) < 2.2 for level in STEPS), 'the small model no longer changes about twice as many words'
    llama = 'https://github.com/ggml-org/llama.cpp'
    k_levels, matrix = llama + '/pull/1684', llama + '/pull/4861'
    speeds = llama + '/blob/master/tools/quantize/README.md#quantization'
    study = 'https://arxiv.org/abs/2601.14277'
    unsloth = 'https://unsloth.ai/docs/basics/unsloth-dynamic-2.0-ggufs'
    tadpole = 'https://github.com/GhoshSrinjoy/Diagram-OCR'
    return dict(
        slug='gguf-quantization-levels', title='Q4_K_M vs. Q8_0: What GGUF Quantization Costs', heading='Q4_K_M vs. Q8_0: what GGUF quantization <em>costs</em>', category='Language models',
        published='2026-12-24', updated='2026-12-24',
        description=f'Q4_K_M makes an AI model’s file {smaller("Q4_K_M")} smaller than Q8_0. What each GGUF level costs in accuracy, what the names mean, and which file to download.',
        card='The same AI model comes as Q8_0, Q6_K, Q4_K_M, and more. This is what each step down costs, what the names mean, and which file to download.',
        picture=f'A bar chart of how often each quantization level changes the next word of a language model. The bars grow from {percent(changed("Q8_0"))} for Q8_0 to {percent(changed("Q2_K"))} for Q2_K.',
        art=('How often each level changes the next word', word_bars()),
        short=[
            f'Q4_K_M is a good default. Its file is {smaller("Q4_K_M")} smaller than Q8_0, and Qwen3 4B still solved {solved("Q4_K_M"):,} of {PROBLEMS:,} math problems with it. With Q8_0, it solved {solved("Q8_0"):,}.',
            f'Q5_K_M and Q6_K did as well as Q8_0 and are {smaller("Q5_K_M")} and {smaller("Q6_K")} smaller. If one of them fits into your memory, take it.',
            f'If Q4_K_M just doesn’t fit, look for IQ4_XS made with an importance matrix. It is {smaller("IQ4_XS+imatrix", "Q4_K_M")} smaller and did as well in the math test.',
            f'Below 4 bits, it goes downhill fast. Q3_K_M solved {drop("Q3_K_M")} problems fewer than Q8_0, and Q2_K {drop("Q2_K")} fewer.',
            f'Small models lose more. At 0.6 billion weights, Q4_K_M changes one next word in {one_in("Q4_K_M", SMALL)}, so take Q8_0 for models of that size.',
        ],
        body=[
            ('heading', 'How much worse is Q4_K_M than Q8_0?'),
            ('text', 'GGUF is the file format that llama.cpp, Ollama, and LM Studio use for language models. Such a model consists of billions of numbers, its weights, and quantization stores them with fewer bits. The file gets smaller, but every weight is a little off. To see what that costs, one model was converted to six levels here, and each was compared with the original in two ways:'),
            ('list', [
                f'<strong>Next word changed:</strong> at {BIG["positions"]:,} places in Wikipedia articles, how often does the model now prefer another next word than the original?',
                f'<strong>Math mistakes:</strong> how many of {PROBLEMS:,} grade-school word problems does it get wrong, with one try each?',
            ]),
            ('chart', 'What each level costs', level_meters(), 'Qwen3 4B Instruct, version 2507. These files were made without an importance matrix. More about that below.'),
            ('text', f'In the math test, Q8_0, Q6_K, and Q5_K_M solved {min(best):,} to {max(best):,} problems, and the original {solved("BF16"):,}. Differences that small can be luck. Q4_K_M is another matter: it lost {lost} problems that Q8_0 had solved and won {won} others. If both files were equally good, a gap like that would show up in only {percent(luck)} of tests. So the loss is probably real, but at {percent((lost - won) / PROBLEMS, 1).rstrip("%")} percentage points, it is small.'),
            ('text', f'Weak files don’t only make more mistakes. They also get stuck. At Q8_0, {cut["Q8_0"]} answers were still going when they reached the limit of 1,400 tokens, which are words or pieces of words. At Q3_K_M, it was {cut["Q3_K_M"]}, and at Q2_K, {cut["Q2_K"]}.'),
            ('text', f'{link(study, "A study from January 2026")} found the same pattern in another model, Llama 3.1 8B. It solved 77.5% of these problems as Q8_0, 77.4% as Q4_K_M, and 73.2% as Q3_K_M.'),
            ('heading', 'Which GGUF file should you download?'),
            ('list', [
                '<strong>Start with Q4_K_M,</strong> if possible one made with an importance matrix. Ollama downloads Q4_K_M for most models, too, unless you ask for another level.',
                '<strong>Take Q5_K_M or Q6_K if there is room.</strong> In the math test, they did as well as Q8_0.',
                '<strong>Take Q8_0 for small models</strong> with up to about a billion weights. They lose the most, and their files are small anyway. In Ollama, the level goes after the name: <code>ollama run qwen3:0.6b-q8_0</code>.',
                f'<strong>Take IQ4_XS if Q4_K_M just doesn’t fit.</strong> It is {smaller("IQ4_XS+imatrix", "Q4_K_M")} smaller and also faster. With an importance matrix, it solved {solved("IQ4_XS+imatrix"):,} problems here, and Q4_K_M {solved("Q4_K_M+imatrix"):,}.',
                f'<strong>Leave Q3 and Q2 for emergencies.</strong> Q3_K_M is {smaller("Q3_K_M", "Q4_K_M")} smaller than Q4_K_M but solved {solved("Q4_K_M") - solved("Q3_K_M")} fewer problems. If you need one, take a file with an importance matrix.',
            ]),
            ('text', f'The file isn’t all that has to fit into memory. The conversation needs room, too. At Q4_K_M, Qwen3 4B took up {on_card(4096)} of the graphics card with room for 4,096 tokens, almost 3,000 words. With room for 32,768 tokens, it was {on_card(32768)}.'),
            ('heading', 'What does Q4_K_M mean?'),
            ('list', [
                '<strong>Q4:</strong> most weights have 4 bits. In the original, they have 16.',
                '<strong>K:</strong> the method, from 2023. Every block of 32 weights gets a scale and an offset of its own, so that the 16 values that 4 bits allow cover just the range of that block.',
                f'<strong>M:</strong> medium. Part of the model keeps more bits: in this Q4_K_M file, {share("Q4_K_M", "Q6_K")} of the weights have 6. In Q4_K_S, S for small, it is {share("Q4_K_S", "Q6_K")}. L stands for large.',
                f'<strong>XL,</strong> as in UD-Q4_K_XL: a mix by the publisher {link(unsloth, "Unsloth")}, who picks the bits layer by layer. In this file, {share("UD-Q4_K_XL", "Q6_K")} of the weights have 6 and {share("UD-Q4_K_XL", "Q5_K")} have 5.',
                '<strong>_0,</strong> as in Q8_0 and Q4_0: the older, simpler method. Each block has a scale but no offset.',
                '<strong>IQ,</strong> as in IQ4_XS: a newer family for small files. Here the 16 values lie closer together near zero, where most weights are.',
            ]),
            ('text', f'The scales and offsets take some space. So the real number of bits per weight is higher than the name says: {bits("Q8_0"):.1f} for Q8_0 and {bits("Q4_K_M"):.1f} for Q4_K_M.'),
            ('heading', 'What does an importance matrix do?'),
            ('text', f'Some weights matter more than others. An importance matrix, or imatrix, records which ones: the original model reads sample texts, and {link(matrix, "the tool notes")} how strongly each part of the weights is used. When they are rounded, the busiest ones get priority. The file doesn’t grow.'),
            ('chart', 'How often the next word changes', with_matrix(), 'Qwen3 4B Instruct. Q8_0 isn’t shown because it ignores the matrix.'),
            ('text', f'The fewer bits there are, the more it helps. In the math test, Q3_K_M went from {solved("Q3_K_M"):,} solved problems to {solved("Q3_K_M+imatrix"):,}, and Q2_K from {solved("Q2_K"):,} to {solved("Q2_K+imatrix"):,}.'),
            ('text', f'So if two files have the same level, take the one with an importance matrix. Many publishers on Hugging Face use one and say so in the description. In the names of the files by mradermacher, {link("https://huggingface.co/mradermacher/model_requests", "“i1” stands for it")}. Some also list the matrix itself, for example as <code>imatrix_unsloth.gguf_file</code>. You only need that file to make new levels, not to run the model.'),
            ('heading', 'Q4_K_M, Q4_K_S, or Q4_K_XL?'),
            ('text', 'They all store most weights with 4 bits. What they do with the rest makes the difference:'),
            ('table', 'The 4-bit levels compared', ['Level', 'Size', 'Next word changed', 'With an importance matrix'], four_bit_levels(), 'Qwen3 4B Instruct. A dash means that this combination wasn’t measured.'),
            ('text', f'With an importance matrix, the choice between them hardly matters. UD-Q4_K_XL is {percent(gigabytes("UD-Q4_K_XL") / gigabytes("Q4_K_M") - 1)} larger than Q4_K_M and changes about as many words. In the math test, it solved {solved("UD-Q4_K_XL"):,} problems, IQ4_XS {solved("IQ4_XS+imatrix"):,}, and Q4_K_M {solved("Q4_K_M+imatrix"):,}. Differences that small can be luck.'),
            ('text', f'Without a matrix, Q4_K_M is the best of them. Q4_K_S and Q4_0 save only {smaller("Q4_K_S", "Q4_K_M")} of the space and change more words.'),
            ('heading', 'Do small models lose more?'),
            ('text', f'Yes. At every level, Qwen3 0.6B changes about twice as many next words as Qwen3 4B. At Q4_K_M, it is one in {one_in("Q4_K_M", SMALL)}, compared with one in {one_in("Q4_K_M")}.'),
            ('chart', 'How often the next word changes, by model size', small_and_large(), 'Without an importance matrix. The 4B model is a newer version, which may play a part.'),
            ('text', f'It also depends on the task. My own model {link(tadpole, "Tadpole")}, which reads diagrams and has 0.8 billion weights, scores the same at Q4_K_M as it does uncompressed. A smaller version with 258 million weights fell from 0.43 to 0.27, so {link(tadpole + "/blob/main/TRAINING.md", "I didn’t publish that file")}.'),
            ('text', f'Among larger models, the size hardly matters. When the K levels came out in 2023, {link(k_levels, "their developer tested models")} with 7 to 65 billion weights. In relation to the original, the largest lost about as much as the smallest.'),
            ('heading', 'Is a big model at Q2 better than a small one at Q8?'),
            ('text', 'It depends on how the file was made. These four are of about the same size:'),
            ('chart', 'Few bits or a small model', same_size(), f'Out of {PROBLEMS:,} problems. The 4B model is also the newer version, so not all of its lead comes from its size.'),
            ('text', f'Without an importance matrix, Q2_K ruined the big model so much that the small one won. With a matrix, the big one won, although its file is {percent(1 - gigabytes("Q2_K+imatrix") / gigabytes("Q8_0", MIDDLE))} smaller. At Q3_K_M, it won even without one.'),
            ('text', f'Q2 remains a gamble, though. Even with a matrix, {BIG["levels"]["Q2_K+imatrix"]["cut_off"]} answers of the big model were still going at the limit. With the small model, it was {MIDDLE["levels"]["Q8_0"]["cut_off"]}. So take the larger model if you can run it at Q3 or higher.'),
            ('heading', 'Does a smaller file run faster?'),
            ('text', 'Mostly. To write a word, the computer has to fetch every weight from memory, so a smaller file means less to fetch. But the weights also have to be unpacked, and that takes longer in some formats than in others.'),
            ('chart', 'Tokens written per second', speed_meters(), 'Qwen3 4B Instruct, one answer at a time, on an Nvidia RTX 3090 and an Intel Core i7-13700K. Each column has its own scale.'),
            ('text', f'Q4_K_M was {faster("gpu")} faster than Q8_0 on the graphics card and {faster("cpu")} faster on the processor. Q3_K_M shows the limits: on the graphics card, it was slower than Q4_K_M, although its file is smaller. {link(speeds, "The table in llama.cpp’s documentation")} shows no gain either. For Llama 3.1 8B, it lists 72 tokens per second for both.'),
            ('text', f'Where the model runs matters more than the level, though. With Q4_K_M, the graphics card wrote {per_second("Q4_K_M", "gpu") / per_second("Q4_K_M", "cpu"):.0f} times as many tokens per second as the processor. So a smaller file helps most when it lets the whole model fit onto the card.'),
            ('heading', 'How this was measured'),
            ('text', f'Everything ran on one PC with an Nvidia RTX 3090 and {link(llama, "llama.cpp")} from October 2026. All files were made from the same original with 16 bits per weight, except UD-Q4_K_XL, which was downloaded. The {BIG["positions"]:,} places come from the test part of WikiText-2, a collection of Wikipedia articles. “Word” is a simplification there: the model predicts tokens.'),
            ('text', f'The math problems are the test part of GSM8K. The model was told to think step by step, and it always wrote its most likely word instead of drawing one at random. The last number in each answer counts. Each speed is the middle value of three rounds. The importance matrix was made from {link("https://gist.github.com/bartowski1182/82ae9b520227f57d79ba04add13d0d0d", "a public collection of sample texts")}.'),
            ('text', f'The {link(ON_GITHUB + "gguf-levels", "script and every number")} are on GitHub. You can run it on other models.'),
            ('heading', 'Sources'),
            ('list', [
                f'llama.cpp, {link(k_levels, "k-quants")}, 2023, for the K levels',
                f'llama.cpp, {link(matrix, "Importance Matrix calculation")}, 2024',
                f'llama.cpp, {link(llama + "/pull/5747", "IQ4_XS: a 4.25 bpw quantization")}, 2024',
                f'U. Kurt, {link(study, "Which Quantization Should I Use? A Unified Evaluation of llama.cpp Quantization on Llama-3.1-8B-Instruct")}, 2026',
                f'K. Cobbe and others, {link("https://arxiv.org/abs/2110.14168", "Training Verifiers to Solve Math Word Problems")}, 2021, for the math problems',
                f'S. Merity and others, {link("https://arxiv.org/abs/1609.07843", "Pointer Sentinel Mixture Models")}, 2016, for the Wikipedia texts',
                f'{link("https://ollama.com/library/qwen3/tags", "Ollama’s model library")}, for the levels it downloads, checked on December 24, 2026',
            ]),
        ],
        related=[('https://ghoshsrinjoy.github.io/Quantization-with-Playgrounds/', 'Quantize a few numbers yourself')],
    )


# How to spot a ghost job before you apply ------------------------------------
VACANCIES = load('ghost-jobs/vacancy-times.json')


def vacancy_bars(names=None):
    rows = [(row['name'], '', row['days'], f"{row['days']} days") for row in VACANCIES['rows'] if not names or row['name'] in names]
    return bars(rows, max(row['days'] for row in VACANCIES['rows']))


def spots_ghost_jobs():
    days = {row['name']: row['days'] for row in VACANCIES['rows']}
    typical = round(VACANCIES['typical_days'] / 5) * 5
    assert days['Physiotherapists'] > 150 and days['Office staff'] < 60, 'the occupations moved: reread the text around the chart'
    congress = 'https://www.everycrsreport.com/reports/IF12977.html'
    greenhouse = 'https://www.greenhouse.com/uk/blog/greenhouse-2024-state-of-job-hunting-report'
    ontario = 'https://www.nortonrosefulbright.com/en/knowledge/publications/f3b6cad0/ontario-updates-rules-on-job-postings-and-more'
    new_york = 'https://natlawreview.com/article/new-york-employment-law-update-governor-signs-no-severance-ultimatums-act-and'
    google = 'https://developers.google.com/search/docs/appearance/structured-data/job-posting'
    agency = 'https://statistik.arbeitsagentur.de/DE/Navigation/Footer/Top-Produkte/Fachkraefteengpassanalyse-Nav.html'
    institute = 'https://doku.iab.de/arbeitsmarktdaten/IAB-Stellenerhebung_Indikatoren.xlsx'
    return dict(
        slug='how-to-spot-a-ghost-job', title='How to Spot a Ghost Job Before You Apply', heading='How to spot a <em>ghost job</em> before you apply', category='Job search',
        published='2026-12-24', updated='2026-12-24',
        description='A ghost job is an ad that nobody plans to fill soon. How many there are, how long real postings stay up in 15 occupations, and six checks before you apply.',
        card='Some job ads have no job behind them. This is what the numbers in the news really count, how long real postings stay up, and six checks before you apply.',
        picture='A bar chart of how many days positions stay open in Germany, from hairdressers with the longest time to office staff with the shortest.',
        art=('From the planned start until the ad comes down', vacancy_bars(['Hairdressers', 'Physiotherapists', 'Dentists', 'Truck drivers', 'Software developers', 'Marketing', 'Office staff'])),
        short=[
            'A ghost job is an ad for a position that doesn’t exist or that nobody plans to fill soon. A hiring platform and a study of interview reviews both put the share at about one in five.',
            f'An old ad is no proof. In a typical occupation in Germany, ads come down {typical} days after the planned start. For hairdressers, it takes {days["Hairdressers"]} days.',
            'These three checks help most: find the real posting date in the page’s source, look for the job on the employer’s own site, and ask when the search began.',
        ],
        body=[
            ('heading', 'What is a ghost job?'),
            ('text', f'The research service of the US Congress defines ghost jobs as {link(congress, "“online job postings for positions that do not exist, or that employers are not planning to fill immediately.”")}'),
            ('text', 'Some are deliberate. Employers collect résumés for later, want to look as if they were growing, or have already chosen someone from inside. Others are leftovers: the job is filled, but a copy of the ad lives on at another job board.'),
            ('heading', 'How many job postings are ghost jobs?'),
            ('text', 'Nobody knows for sure. There are no official statistics, and most of the well-known numbers come from companies that sell services around hiring. They also count very different things:'),
            ('table', 'What the well-known numbers count', ['Source', 'Result', 'What was counted'], [
                ['Greenhouse, 2024', '18 to 22% of jobs', 'Jobs on its hiring platform that it classifies as ghost jobs. It doesn’t say how'],
                ['H. Ng, 2024', 'Up to 21% of job ads', '269,347 reviews of job interviews on Glassdoor, sorted by a language model'],
                ['Revelio Labs, 2023', 'Fewer than 50 hires per 100 ads', 'Hires and ads in the US. Slow searches and duplicate ads lower the number, too'],
                ['ResumeBuilder, 2024', '40% of hiring managers', 'Those who said in an online survey that their company had posted a fake job: 649 of 1,641'],
                ['StandOut CV, 2025', '34% of job ads', 'Ads on Indeed in the UK that were more than 30 days old. Nothing else was checked'],
            ], 'All five are linked under Sources.'),
            ('text', 'So “40%” and “one in five” don’t contradict each other. The first counts companies with at least one fake ad. The second counts ads.'),
            ('heading', 'How long do job postings stay up?'),
            ('text', f'Often for months, and that is why age alone proves nothing. Germany’s employment agency {link(agency, "publishes a figure for every occupation")}: the days from the start date an employer wanted until the ad is withdrawn. In a typical occupation, that was {typical} days in 2025.'),
            ('chart', 'Days from the planned start until the ad was withdrawn', vacancy_bars(), f'Germany, 2025. Each bar is the median for the skill level with the most employees. Source: {link("https://statistik.arbeitsagentur.de", "Statistik der Bundesagentur für Arbeit")}, own selection and translation.'),
            ('text', 'A practice that has been looking for a physiotherapist for half a year is nothing unusual. An ad of that age for office work needs an explanation.'),
            ('text', f'Ads are up for even longer than the chart says, because employers start looking before the planned date. In 2025, new employees in Germany had their first day {link(institute, "86 days after the search began")}, on average.'),
            ('heading', 'How do you check a job on LinkedIn or elsewhere?'),
            ('steps', [
                ('Find the real posting date', f'Open the public page of the job on a computer. Press Ctrl+U, or Option+Command+U in Chrome on a Mac, to see its source. Then search it for <code>datePosted</code>. Google {link(google, "asks for the original date there")}. On December 24, 2026, this worked on LinkedIn, Workday, Lever, SmartRecruiters, and Ashby. Greenhouse calls it <code>published_at</code>.'),
                ('Look on the employer’s own site', 'If the job is missing there, the ad is probably a leftover copy.'),
                ('Search for a sentence from the ad', 'Put it in quotation marks. If the same text was online last spring, somebody keeps posting it.'),
                ('Compare its age with the occupation', 'What is normal for a dentist would be odd for an office. The chart above shows the usual times in Germany.'),
                ('Look for dates that have passed', 'A start date or a deadline in the past means that nobody looks after the ad.'),
                ('Ask one question', '“When did the search begin, and when should the new person start?” Whoever has a real opening can answer that.'),
            ]),
            ('heading', 'Is being ghosted the same thing?'),
            ('text', f'No. Being ghosted means that an employer stops answering, and that happens with real jobs, too. In {link(greenhouse, "a survey by Greenhouse")}, 61% of job seekers said that it had happened to them after an interview.'),
            ('heading', 'Are ghost jobs illegal?'),
            ('text', f'Mostly not. In the US, a deceptive ad can violate consumer protection law, but {link(congress, "it is hard to prove what an employer intended")}. Ontario in Canada went further: since January 1, 2026, employers with 25 or more people {link(ontario, "must say whether an ad is for an existing vacancy")}. New York’s legislature passed a similar bill, but {link(new_york, "the governor vetoed it on December 19, 2026")}.'),
            ('heading', 'Can software find ghost jobs?'),
            ('text', 'Partly. <a href="../../projects/ghost-job-radar/">Ghost Job Radar</a>, a free tool from this site, does the checks above for ads in Germany. It notices when the same text comes back or when a job has left the employer’s own site, compares the age with the occupation, and shows the facts behind each grade. It can’t see what an employer intends. So a high grade means “ask first”, not “fake”.'),
            ('heading', 'Sources'),
            ('list', [
                f'Congressional Research Service, {link(congress, "“Ghost” Job Postings")}, 2025',
                f'Greenhouse, {link(greenhouse, "2024 State of Job Hunting report")}',
                f'H. Ng, {link("https://arxiv.org/abs/2410.21771", "Why is it so hard to find a job now? Enter Ghost Jobs")}, 2024',
                f'Revelio Labs, {link("https://www.reveliolabs.com/news/macro/ghost-job-postings", "Ghost Jobs")}, 2023',
                f'ResumeBuilder, {link("https://www.resumebuilder.com/3-in-10-companies-currently-have-fake-job-posting-listed/", "3 in 10 Companies Currently Have Fake Job Postings Listed")}, 2024',
                f'StandOut CV, {link("https://standout-cv.com/stats/ghost-job-listings-statistics-uk", "Ghost job listings in the UK")}, updated in 2025',
                f'Statistik der Bundesagentur für Arbeit, {link(agency, "Fachkräfteengpassanalyse 2025")}. The {link(ON_GITHUB + "ghost-jobs", "script and the selected numbers")} are on GitHub',
                f'Institut für Arbeitsmarkt- und Berufsforschung, {link(institute, "IAB-Stellenerhebung")}, table 15, preliminary figure for 2025',
            ]),
        ],
        related=[('projects/ghost-job-radar/', 'Let Ghost Job Radar grade the ads')],
    )


WRITTEN = [costs_quantization(), picks_seven(), spots_ghost_jobs()]
