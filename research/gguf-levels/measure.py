"""Measure what each GGUF quantization level costs: size, distance from the original model, math problems solved, speed.

Every step saves into one results file and skips what is already there, so it can be stopped and started again.

    python measure.py quantize <work> <results.json> <name> <original.gguf> <calibration.txt>
    python measure.py distance <work> <results.json> <name> <original.gguf> <text.txt>
    python measure.py math     <work> <results.json> <name> <original.gguf> <gsm8k-test.jsonl> <level> ...
    python measure.py speed    <work> <results.json> <name> <original.gguf> <level> ...
    python measure.py formats  <work> <results.json> <name> <original.gguf> <level> ...   (needs: pip install gguf)
    python measure.py memory   <work> <results.json> <name> <original.gguf> <level> ...   (needs an Nvidia card)

<work> is a folder for the quantized files. Set LLAMA_CPP to the folder with the llama.cpp programs.
A level is a GGUF type such as Q4_K_M, or Q4_K_M+imatrix for a file made with an importance matrix.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LLAMA = Path(os.environ.get('LLAMA_CPP', ''))
PLAIN = ['Q8_0', 'Q6_K', 'Q5_K_M', 'Q4_K_M', 'Q4_K_S', 'Q4_0', 'Q3_K_M', 'Q2_K']
# The importance matrix changes how all levels round except Q8_0, which ignores it.
WEIGHTED = ['Q5_K_M', 'Q4_K_M', 'Q4_K_S', 'Q4_0', 'IQ4_XS', 'Q3_K_M', 'Q2_K']
PORT = 8198


def run(program, *args):
    done = subprocess.run([str(LLAMA / program), *map(str, args)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if done.returncode:
        raise SystemExit(f'{program} failed:\n' + (done.stdout + done.stderr)[-1500:])
    return done.stdout + done.stderr


class Results:
    def __init__(self, path, name):
        self.path = Path(path)
        self.all = json.loads(self.path.read_text(encoding='utf-8')) if self.path.exists() else {}
        self.model = self.all.setdefault(name, {'levels': {}})

    def level(self, name):
        return self.model['levels'].setdefault(name, {})

    def save(self):
        self.path.write_text(json.dumps(self.all, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')


def file_of(work, original, level):
    return Path(original) if level == 'BF16' else Path(work) / f'{Path(original).stem}-{level}.gguf'


def quantize(work, results, original, calibration):
    matrix = Path(work) / (Path(original).stem + '.imatrix.gguf')
    if not matrix.exists():
        run('llama-imatrix', '-m', original, '-f', calibration, '-o', matrix, '-ngl', 999, '-c', 512)
    results.level('BF16')['bytes'] = Path(original).stat().st_size
    jobs = [(q, []) for q in PLAIN] + [(q, ['--imatrix', matrix]) for q in WEIGHTED]
    for q, extra in jobs:
        level = q + ('+imatrix' if extra else '')
        target = file_of(work, original, level)
        if not target.exists():
            run('llama-quantize', *extra, original, target, q, 12)
        results.level(level)['bytes'] = target.stat().st_size
        results.save()
        print(level, round(target.stat().st_size / 1e9, 2), 'GB', flush=True)


def distance(work, results, original, text, chunks=100):
    """How far the next-word probabilities move away from the original's, over the same text."""
    base = Path(work) / (Path(original).stem + '.logits')
    if not base.exists():
        run('llama-perplexity', '-m', original, '-f', text, '--kl-divergence-base', base, '-ngl', 999, '-c', 512, '--chunks', chunks)
    for level in results.model['levels']:
        row = results.level(level)
        if level == 'BF16' or 'kl' in row:
            continue
        out = run('llama-perplexity', '-m', file_of(work, original, level), '--kl-divergence-base', base, '--kl-divergence', '-ngl', 999, '-c', 512)
        number = lambda label: [float(x) for x in re.search(re.escape(label).replace(r'\ ', r'\s+') + r'\s*:?\s*(-?[\d.]+)\s*±\s*([\d.]+)', out).groups()]
        row['kl'], row['kl_error'] = number('Mean KLD')
        row['same_top'], row['same_top_error'] = number('Same top p')
        row['perplexity'], _ = number('Mean PPL(Q)')
        results.model['perplexity_original'], _ = number('Mean PPL(base)')
        results.model['positions'] = chunks * 256
        results.save()
        print(level, 'KL', row['kl'], 'same top word', row['same_top'], flush=True)


class Server:
    def __init__(self, model, slots, context):
        self.log = open('server.log', 'w', encoding='utf-8')
        self.process = subprocess.Popen([str(LLAMA / 'llama-server'), '-m', str(model), '-ngl', '999', '-np', str(slots), '-c', str(context), '--kv-unified', '--port', str(PORT), '--jinja', '--backend-sampling', '--cache-ram', '0'],
                                        stdout=self.log, stderr=subprocess.STDOUT)

    def __enter__(self):
        for _ in range(240):
            if self.process.poll() is not None:
                raise SystemExit('the server stopped; see server.log')
            try:
                if json.load(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/health', timeout=2))['status'] == 'ok':
                    return self
            except OSError:
                time.sleep(.5)
        raise SystemExit('the server did not start')

    def __exit__(self, *_):
        self.process.terminate()
        self.process.wait(30)
        self.log.close()

    @staticmethod
    def ask(question):
        body = {'messages': [{'role': 'user', 'content': question + '\n\nThink step by step. End with one last line that reads "Answer: " and the number.'}],
                'temperature': 0, 'max_tokens': 1400, 'chat_template_kwargs': {'enable_thinking': False}}
        request = urllib.request.Request(f'http://127.0.0.1:{PORT}/v1/chat/completions', json.dumps(body).encode(), {'Content-Type': 'application/json'})
        for attempt in range(4):
            try:
                reply = json.load(urllib.request.urlopen(request, timeout=900))
                return reply['choices'][0]['message']['content'], reply['usage']['completion_tokens'], reply['choices'][0]['finish_reason']
            except OSError:  # the computer was short of memory for a moment; the answer is the same every time
                if attempt == 3:
                    raise
                time.sleep(5)


def last_number(text):
    numbers = re.findall(r'-?\d[\d,]*\.?\d*', text.replace('$', ''))
    return float(numbers[-1].replace(',', '').rstrip('.')) if numbers else None


def math(work, results, original, tests, levels, slots=32):
    """Grade-school word problems (GSM8K): the share whose final number is right. No sampling, one try each."""
    problems = [json.loads(line) for line in open(tests, encoding='utf-8')]
    truth = [float(p['answer'].split('####')[1].replace(',', '')) for p in problems]
    for level in levels:
        row = results.level(level)
        if 'solved' in row:
            continue
        start = time.time()
        row['bytes'] = file_of(work, original, level).stat().st_size
        # All questions share one pool of context. The most damaged levels give many endless answers: fewer at a time, so they always fit.
        together, context = (12, 20480) if level.startswith(('Q2', 'Q3')) else (slots, 16384)
        with Server(file_of(work, original, level), together, context) as server, ThreadPoolExecutor(together) as pool:
            replies = list(pool.map(server.ask, [p['question'] for p in problems]))
        right = [last_number(text) == t for (text, *_), t in zip(replies, truth)]
        row['solved'], row['problems'] = sum(right), len(right)
        row['solved_which'] = ''.join('1' if r else '0' for r in right)
        row['answer_tokens'] = sum(n for _, n, _ in replies)
        row['cut_off'] = sum(reason != 'stop' for *_, reason in replies)
        results.save()
        print(level, row['solved'], 'of', row['problems'], 'cut off', row['cut_off'], round(time.time() - start), 's', flush=True)


def speed(work, results, original, levels, rounds=3):
    """Tokens written per second, on the graphics card and on the processor: one number per round.

    Every round goes through all levels, so that a warm graphics card or a busy moment doesn't hit just one of them."""
    tests = {'gpu': ['-ngl', 999, '-n', 128, '-r', 3], 'cpu': ['-dev', 'none', '-ngl', 0, '-t', 8, '-n', 32, '-r', 2]}
    for number in range(rounds):
        for level in levels:
            row = results.level(level).setdefault('speed', {device: [] for device in tests})
            for device, args in tests.items():
                if len(row[device]) <= number:
                    out = run('llama-bench', '-m', file_of(work, original, level), '-p', 0, *args, '-o', 'json')
                    row[device].append(round(json.loads(out[out.index('[\n'):out.rindex(']') + 1])[0]['avg_ts'], 1))
                    results.save()
            print(level, row, flush=True)


def memory(work, results, original, levels):
    """How much memory the graphics card needs, in MiB, with room for conversations of several lengths (in tokens)."""
    used = lambda: int(subprocess.run(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits'], capture_output=True, text=True, check=True).stdout.split()[0])
    for level in levels:
        row = results.level(level).setdefault('memory', {})
        for context in (4096, 16384, 32768):
            if str(context) in row:
                continue
            before = used()
            with Server(file_of(work, original, level), 1, context):
                row[str(context)] = used() - before
            results.save()
            time.sleep(2)
        print(level, row, flush=True)


def formats(work, results, original, levels):
    """Which share of the weights is stored in which format. A level is a mix: Q4_K_M keeps some weights at 6 bits."""
    from gguf import GGUFReader
    for level in levels:
        weights = {}
        for tensor in GGUFReader(file_of(work, original, level)).tensors:
            kind = tensor.tensor_type.name
            weights[kind] = weights.get(kind, 0) + int(tensor.n_elements)
        results.model['weights'] = total = sum(weights.values())
        results.level(level)['formats'] = {kind: round(n / total, 4) for kind, n in sorted(weights.items(), key=lambda pair: -pair[1])}
        results.save()
        print(level, results.level(level)['formats'], flush=True)


if __name__ == '__main__':
    step, work, path, name, original, *rest = sys.argv[1:]
    results = Results(path, name)
    if step == 'quantize': quantize(work, results, original, *rest)
    elif step == 'distance': distance(work, results, original, *rest)
    elif step == 'math': math(work, results, original, rest[0], rest[1:])
    elif step == 'speed': speed(work, results, original, rest)
    elif step == 'formats': formats(work, results, original, rest)
    elif step == 'memory': memory(work, results, original, rest)
    else: raise SystemExit(__doc__)
