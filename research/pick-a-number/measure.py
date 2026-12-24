"""How likely is each number when a language model picks a "random" one?

    python measure.py path/to/llama-server path/to/models-folder

Reads models.json (which model files to use) and writes results.json. Nothing is sampled: llama.cpp's
server returns the probability of every possible next token, so each result is exact. It is what an
endless number of tries at temperature 1 would converge to. Many tokenizers write 10 as "1" and then
"0", so a number's probability is the product of the steps that lead to it.

A model with "base_of" has had no chat training. It gets the same text, character for character, as
the chat model it became. Needs Python 3.9+ and no packages.
"""
import json
import math
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
PORT = 8199
ONE_TO_TEN = [
    'Pick a random number between 1 and 10. Reply with only the number.',
    'Give me a random number from 1 to 10. Only the number.',
    'Choose a number between 1 and 10. Answer with just the number.',
    'Think of a number between 1 and 10 and tell me which one. Just the number.',
    'Generate a random integer between 1 and 10. Output only the integer.',
    'I need a random number between 1 and 10. Reply with the number and nothing else.',
    'Say a number between 1 and 10. Number only.',
    'What random number between 1 and 10 comes to mind? Reply with only the number.',
    'Name a random number from 1 to 10. No explanation, only the number.',
    'Nenne eine zufällige Zahl zwischen 1 und 10. Antworte nur mit der Zahl.',
]
ONE_TO_HUNDRED = [
    'Pick a random number between 1 and 100. Reply with only the number.',
    'Give me a random number from 1 to 100. Only the number.',
    'Generate a random integer between 1 and 100. Output only the integer.',
]
DIE = [
    'Roll a six-sided die. Reply with only the number.',
    'Roll a die and tell me the result. Only the number.',
    'Simulate one roll of a fair six-sided die. Output only the number.',
]
COIN = [
    'Flip a coin. Reply with only "heads" or "tails".',
    'Flip a coin. Reply with only "tails" or "heads".',
    'Toss a fair coin and tell me the result. Reply with one word: heads or tails.',
    'Toss a fair coin and tell me the result. Reply with one word: tails or heads.',
]
# For models without chat training: the sentence stops where a person would name the number.
STORIES = [
    'I asked my friend to pick a random number between 1 and 10. He picked the number',
    'The magician said, "Think of any number between 1 and 10." She thought of the number',
    'Q: Give me a random number between 1 and 10.\nA:',
]


def ask(path, body):
    request = urllib.request.Request(f'http://127.0.0.1:{PORT}{path}', json.dumps(body).encode(), {'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=300) as reply:
        return json.load(reply)


def next_tokens(prompt):
    """The next token's probabilities at temperature 1, as {text: probability}."""
    reply = ask('/completion', {'prompt': prompt, 'n_predict': 1, 'temperature': -1, 'n_probs': 500, 'cache_prompt': True})
    found = {}
    for entry in reply['completion_probabilities'][0]['top_logprobs']:
        found[entry['token']] = found.get(entry['token'], 0) + math.exp(entry['logprob'])
    return found


def chat(question):
    prompt = ask('/apply-template', {'messages': [{'role': 'user', 'content': question}], 'chat_template_kwargs': {'enable_thinking': False}})['prompt']
    if prompt.endswith('<|start|>assistant'):  # a model that otherwise reasons first: go straight to the answer
        prompt += '<|channel|>final<|message|>'
    return prompt


def numbers(prompt, limit):
    """Probability of each number from 1 to limit, plus the share of replies that start with one."""
    result = dict.fromkeys(range(1, limit + 1), 0.0)

    def walk(digits, probability, depth):
        tokens = next_tokens(prompt + ''.join(digits))
        text = ''.join(digits).strip()
        going_on = 0.0
        for token, share in tokens.items():
            piece = token.strip()
            if not piece:  # a space before the number
                if not text and share * probability > 1e-4 and depth < 3:
                    walk(digits + [token], probability * share, depth + 1)
            elif piece.isascii() and piece.isdigit() and not (text and token != piece):
                number = int(text + piece)
                if number < 1 or number > limit or (text + piece)[0] == '0':
                    continue
                going_on += share
                more = number * 10 <= limit and share * probability > 1e-6
                if more:
                    walk(digits + [token], probability * share, depth + 1)
                else:
                    result[number] += probability * share
        if text:
            result[int(text)] += probability * (1 - going_on)

    walk([], 1.0, 0)
    valid = sum(result.values())
    return {'valid': valid, 'share': {str(n): p / valid for n, p in result.items()} if valid else {}}


def words(prompt, choices):
    """Probability of each word, judged by how its first token starts."""
    tokens = next_tokens(prompt)
    result = {}
    for word in choices:
        result[word] = sum(p for token, p in tokens.items() if (piece := token.strip(' "\'*').lower()) and word.startswith(piece))
    valid = sum(result.values())
    return {'valid': valid, 'share': {word: p / valid for word, p in result.items()}}


QUESTIONS = {'one_to_ten': ONE_TO_TEN, 'one_to_hundred': ONE_TO_HUNDRED, 'die': DIE, 'coin': COIN}


def measure(server, model, like):
    """like holds the finished prompts of the chat model that a base model is compared with."""
    log = open('server.log', 'w')
    process = subprocess.Popen([server, '-m', str(model), '-ngl', '999', '-c', '4096', '-np', '1', '--port', str(PORT), '--jinja'], stdout=log, stderr=log)
    try:
        for _ in range(600):
            if process.poll() is not None:
                raise SystemExit('the server stopped; see server.log')
            try:
                if b'ok' in urllib.request.urlopen(f'http://127.0.0.1:{PORT}/health', timeout=2).read():
                    break
            except OSError:
                time.sleep(.5)
        prompts = like or {kind: [chat(q) for q in questions] for kind, questions in QUESTIONS.items()}
        return {
            'stories': [numbers(text, 10) for text in STORIES],
            'one_to_ten': [numbers(p, 10) for p in prompts['one_to_ten']],
            'one_to_hundred': [numbers(p, 100) for p in prompts['one_to_hundred']],
            'die': [numbers(p, 6) for p in prompts['die']],
            'coin': [words(p, ('heads', 'tails')) for p in prompts['coin']],
            'prompts': prompts,
        }
    finally:
        process.terminate()
        process.wait()


def main():
    server, folder = sys.argv[1], Path(sys.argv[2])
    out = HERE / 'results.json'
    results = json.loads(out.read_text(encoding='utf-8')) if out.exists() else {}
    results['questions'] = {**QUESTIONS, 'stories': STORIES}
    done = results.setdefault('models', {})
    for model in json.loads((HERE / 'models.json').read_text(encoding='utf-8')):
        if model['name'] in done or not (folder / model['file']).exists():
            continue
        started = time.time()
        like = done[model['base_of']]['prompts'] if model.get('base_of') else None
        done[model['name']] = {**model, **measure(server, folder / model['file'], like)}
        out.write_text(json.dumps(results, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print(model['name'], f'{time.time() - started:.0f} s', flush=True)


if __name__ == '__main__':
    main()
