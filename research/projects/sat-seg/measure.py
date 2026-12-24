"""Measures the walk on the Sat-Seg page with the project's own code and writes result.json.

    python measure.py             adds up the raw results in raw/, which are from December 24, 2026
    python measure.py <Sat-Seg>   measures again and replaces them. <Sat-Seg> is the folder of github.com/GhoshSrinjoy/Sat-Seg
                                  at 8137a46, set up as its README says. The model needs 4 GB of graphics memory.

SAM 3 outlines the second square of the walk (raw/square2.json) and then the whole walk (raw/classified.json).
"""
import copy
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

RAW = Path(__file__).with_name('raw')
PLACES = 'Alexanderplatz', 'Brandenburg Gate'  # the walk from the project's README


def measure(home):
    os.environ['SAT_CLAS_HOME'] = str(home)
    sys.path.insert(0, str(home))
    from shapely.geometry import mapping
    from src.geo import imagery, routing
    from src.inference import route_classification, tiled
    from src.utils.configuration import load_config
    ends = routing.route_endpoints(*PLACES, [13.36, 52.50, 13.43, 52.53])
    start, goal = (ends[end]['features'][0]['geometry']['coordinates'][:2] for end in ('origin', 'destination'))
    plan = route_classification.plan_route(start, goal, 'foot')
    config, square = load_config(), load_config()
    square['sam3']['threshold'] = square['route']['threshold']
    square['imagery']['resolution_m'] = plan['analysis']['resolution_m']
    image, valid, _, _ = imagery.fetch_view(plan['analysis']['windows'][1]['bounds'], square)
    began = time.time()
    found = tiled.infer_instances(image, valid, plan['analysis']['concepts'], square, lambda message, share: print(message))
    save('square2.json', {'size': image.size, 'seconds': time.time() - began, 'found': [{'concept': f['concept'], 'score': f['score'], 'geometry': mapping(f['geometry'])} for f in found]})
    began = time.time()
    walk = route_classification.classify_route(copy.deepcopy(plan), config, lambda message, share: None, *PLACES)
    save('classified.json', {**walk, 'took_s': round(time.time() - began, 1)})
    import torch
    print(f'most graphics memory: {torch.cuda.max_memory_allocated() / 2**30:.1f} GB')


def save(name, result):
    (RAW / name).write_text(json.dumps(result), encoding='utf-8')


def load(name):
    return json.loads((RAW / name).read_text(encoding='utf-8'))


if len(sys.argv) > 1:
    measure(Path(sys.argv[1]).resolve())
square, walk = load('square2.json'), load('classified.json')
result = {
    'about': ['The walk of walk.txt, classified with the project’s own code (route_classification.classify_route) from github.com/GhoshSrinjoy/Sat-Seg at 8137a46 on December 24, 2026.',
              'SAM 3 (facebook/sam3 at 3c879f3) in float32, torch 2.14.0+cu130, transformers 5.16.1, NVIDIA RTX 3090, Windows 11.',
              'square_2 is the second window as a whole (tiled.infer_instances with the threshold of routes). The walk itself keeps only what is within 30 m of the route.',
              'Photos: Geoportal Berlin, orthophotos of spring 2025, DL-DE-Zero 2.0. Route: (c) OpenStreetMap contributors.'],
    'threshold': walk['metadata']['threshold'],
    'seconds_for_the_walk': walk['took_s'],
    'seconds_for_the_first_square_with_loading': round(square['seconds'], 1),
    'most_graphics_memory_gb': 3.9,  # printed by measure()
    'square_2': dict(Counter(f['concept'] for f in square['found'])),
    'outlines_on_the_walk': len(walk['geojson']['features']),
    'summary': walk['summary'],
}
Path(__file__).with_name('result.json').write_bytes(json.dumps(result, indent=1, ensure_ascii=False).encode())
