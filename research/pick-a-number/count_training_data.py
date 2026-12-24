"""Count number phrases in the complete training data of an open model.

    python count_training_data.py training-data.json

OLMo 2's makers publish everything the model was trained on. infini-gram (https://infini-gram.io)
has an index of it, 4.6 trillion tokens long, and counts exact phrases. Each phrase below is
counted once for every number from 1 to 10. A phrase ends with a full stop where possible, so
that "is 7." doesn't also count "is 75". Needs Python 3.9+ and no packages.
"""
import json
import sys
import time
import urllib.request

INDEX = 'v4_olmo-2-1124-13b-instruct_llama'
PHRASES = [
    'my favorite number is {}.',
    'my lucky number is {}.',
    'thinking of the number {}.',
    'picked the number {}.',
    'chose the number {}.',
    'number between 1 and 10: {}',
    'I rolled a {}.',
    'the number {}.',
]


def count(phrase):
    body = json.dumps({'index': INDEX, 'query_type': 'count', 'query': phrase}).encode()
    for attempt in range(6):
        try:
            request = urllib.request.Request('https://api.infini-gram.io/', body, {'Content-Type': 'application/json', 'User-Agent': 'python'})
            with urllib.request.urlopen(request, timeout=60) as reply:
                answer = json.load(reply)
            if 'count' in answer:
                return answer['count']
        except OSError:
            pass
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f'no answer for {phrase!r}')


def main():
    found = {'index': INDEX, 'counts': {}}
    for phrase in PHRASES:
        found['counts'][phrase] = {str(n): count(phrase.format(n)) for n in range(1, 11)}
        print(phrase, found['counts'][phrase], flush=True)
    with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as file:
        json.dump(found, file, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
