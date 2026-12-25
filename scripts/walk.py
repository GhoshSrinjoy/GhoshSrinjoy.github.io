"""The walkthrough on a project's page: its real steps, each with a large screen that shows what things look like there.

A page describes it as data (see scripts/pages/): walk=dict(title, steps=[dict(name, text, show, ...)]). `show` picks
one of the screens below, and the other keys belong to that screen. Everything is in the HTML: without assets/walk.js
the steps simply stand below each other.

    picture   file, width, height, alt, spots=[(x, y, name, text), (left, top, right, bottom, name, text)], clear, bare, wide, note
              A picture from assets/projects/ with points or areas that explain themselves, in percent of its size. On
              phones the picture is enlarged and moves to the spot being explained; zoom says how much, and focus=(x, y)
              where it starts. clear puts a checkered pattern behind a transparent picture, and bare leaves out the frame, for
              windows that float. wide is for a flat picture: on phones it gets only as high as zoom asks for instead of
              filling the screen.
    window    title, body or file, lines=(first, last), marks=[...], cells=(...), code, pace, note
              A terminal, or a file if code is True. Only text wraps, not code. file is a recorded output in
              research/projects/, of which lines picks a part. marks highlights pieces of text, and cells the columns of
              a CSV file, counted from 0. Lines that start with $ are commands. pace is the time between two lines in
              milliseconds.
    compare   before, after (files), width, height, alt, names=(left, right), note
    pick      items=[dict(name, about, screen=dict(show, ...))], ask, top
              A list to choose from, and what belongs to the choice. top puts the list above it, for wide code.
    flow      nodes=[dict(id, at=(column, row), icon, name, about, text)], links=[(from, to)], note
              Boxes with lines between them. With enough room, each box holds its text. Otherwise, the text shows up when
              someone points at the box. An item of `pick` may have its own list of links.
    table     columns, rows, note
    chart     html from charts.py, title, note
    frame     src, title, note
              A file that the project made, opened in a frame without access to this site.
"""
from html import escape as E
from pathlib import Path
from textwrap import dedent, wrap
import re

ROOT = Path(__file__).resolve().parents[1]
RECORDED = ROOT / 'research' / 'projects'


def note(s):
    return f'<p class="walk-note">{s["note"]}</p>' if s.get('note') else ''


def recorded(name):
    """A recorded output without the comment on top that says how it was made (lines starting with #: )."""
    lines = (RECORDED / name).read_text(encoding='utf-8').split('\n')
    while lines and lines[0].startswith('#: '): lines.pop(0)
    return '\n'.join(lines).strip('\n')


def excerpt(name, first, last):
    """Lines of a recorded file with their numbers, so that a page can show a part of real code."""
    lines = dedent('\n'.join(recorded(name).split('\n')[first - 1:last])).split('\n')
    return '\n'.join(f'{i:>3}  {line}'.rstrip() for i, line in enumerate(lines, first))


def picture(s, key, icon):
    spots = tips = ''
    for i, (*at, name, text) in enumerate(s.get('spots', [])):
        x, y, size = *at[:2], ''
        if len(at) == 4: x, y, size = (at[0] + at[2]) / 2, (at[1] + at[3]) / 2, f';--bw:{at[2] - at[0]:g};--bh:{at[3] - at[1]:g}'
        spots += f'<button class="walk-spot{" is-box" if size else ""}" type="button" style="--x:{x:g};--y:{y:g}{size}" aria-describedby="{key}-{i}" aria-label="{E(name)}"></button>'
        tips += f'<li class="walk-tip" id="{key}-{i}"><b>{E(name)}</b> {E(text)}</li>'
    fx, fy = s.get('focus', (50, 50))
    size = f'--w:{s["width"]};--h:{s["height"]};--zoom:{s.get("zoom", 2.2)};--fx:{fx};--fy:{fy}'
    return (f'<div class="walk-shot{"".join(f" is-{kind}" for kind in ("clear", "bare", "wide") if s.get(kind))}" style="{size}"><div class="walk-inner"><img src="../../assets/projects/{s["file"]}" width="{s["width"]}" height="{s["height"]}" alt="{E(s["alt"])}" loading="lazy" decoding="async">{spots}</div></div>'
            + (f'<ul class="walk-tips">{tips}</ul>' if tips else '') + note(s))


def mark(line, marks, cells=()):
    """The line as HTML, with the listed pieces of text or the cells of a CSV line highlighted."""
    if cells: return ','.join(f'<mark>{E(cell)}</mark>' if i in cells else E(cell) for i, cell in enumerate(line.split(',')))
    if not marks: return E(line)
    parts = re.split('(' + '|'.join(re.escape(m) for m in sorted(marks, key=len, reverse=True)) + ')', line)
    return ''.join(f'<mark>{E(p)}</mark>' if p in marks else E(p) for p in parts)


def window(s, key, icon):
    text = s['body'] if 'body' in s else recorded(s['file'])
    if 'lines' in s: text = dedent('\n'.join(text.split('\n')[s['lines'][0] - 1:s['lines'][1]]))
    lines = ''
    for i, line in enumerate(text.split('\n')):
        kind = ' is-command' if line.startswith('$ ') else ' is-quiet' if line.lstrip().startswith('#') and not s.get('code') else ''
        lines += f'<span class="ln{kind}" style="--i:{i}">{mark(line, s.get("marks"), s.get("cells")) or " "}</span>'
    rows = text.split('\n')
    count, longest = len(rows), max(map(len, rows))
    if longest > 120 and not s.get('code'):  # These lines wrap. The letters get as large as lines of 76 characters allow.
        count, longest = sum(len(wrap(row, 74)) or 1 for row in rows), 76
    style = f'--rows:{count};--cols:{longest}' + (f';--pace:{s["pace"]}ms' if 'pace' in s else '')
    return f'<div class="walk-window{" is-code" if s.get("code") else ""}" style="{style}"><p class="walk-bar"><i></i><i></i><i></i><span>{E(s["title"])}</span></p><pre tabindex="0"><code>{lines}</code></pre></div>' + note(s)


def compare(s, key, icon):
    left, right = s['names']
    image = lambda file, alt: f'<img src="../../assets/projects/{file}" width="{s["width"]}" height="{s["height"]}" alt="{E(alt)}" loading="lazy" decoding="async">'
    return (f'<div class="walk-compare" style="--w:{s["width"]};--h:{s["height"]}">{image(s["after"], s["alt"][1])}<div class="walk-before">{image(s["before"], s["alt"][0])}</div>'
            f'<span class="walk-side">{E(left)}</span><span class="walk-side is-right">{E(right)}</span><input type="range" min="0" max="100" value="50" step=".5" aria-label="Move between {E(left.lower())} and {E(right.lower())}"></div>') + note(s)


def pick(s, key, icon):
    names = shows = ''
    for i, item in enumerate(s['items']):
        on = ' is-on' if i == 0 else ''
        about = f'<small>{E(item["about"])}</small>' if item.get('about') else ''
        names += f'<button type="button" role="tab" id="{key}-t{i}" aria-controls="{key}-p{i}" aria-selected="{"true" if i == 0 else "false"}"{"" if i == 0 else " tabindex=-1"}>{E(item["name"])}{about}</button>'
        inner = dict(item['screen'])
        shows += f'<div class="walk-choice{on}" role="tabpanel" id="{key}-p{i}" aria-labelledby="{key}-t{i}"><p class="walk-chosen">{E(item["name"])}</p>{SCREENS[inner["show"]](inner, f"{key}-{i}", icon)}</div>'
    return f'<div class="walk-pick{" is-top" if s.get("top") else ""}"><div class="walk-options"><p>{E(s["ask"])}</p><div role="tablist" aria-label="{E(s["ask"])}">{names}</div></div><div class="walk-choices">{shows}</div></div>' + note(s)


def flow(s, key, icon):
    names = {n['id']: n['name'] for n in s['nodes']}
    boxes = ''
    for n in s['nodes']:
        column, row = n['at']
        about = f'<small>{E(n["about"])}</small>' if n.get('about') else ''
        quiet = ' is-quiet' if s.get('used') is not None and n['id'] not in s['used'] else ''
        boxes += f'<li class="walk-node{quiet}" data-node="{n["id"]}" style="--c:{column};--r:{row}"><button type="button" aria-describedby="{key}-{n["id"]}"><i class="walk-icon">{icon(n["icon"], 24)}</i><span><b>{E(n["name"])}</b>{about}</span></button></li>'
    tips = ''.join(f'<li class="walk-tip" id="{key}-{n["id"]}"><b>{E(n["name"])}</b> {E(n["text"])}</li>' for n in s['nodes'])
    links = ' '.join(f'{a}>{b}' for a, b in s['links'])
    said = 'From ' + ', '.join(f'{names[a]} to {names[b]}' for a, b in s['links']) + '.'
    columns, rows = (max(n['at'][i] for n in s['nodes']) for i in (0, 1))
    return f'<div class="walk-flow" data-links="{links}" style="--cols:{columns:g};--rows:{rows:g}"><svg aria-hidden="true"></svg><ol>{boxes}</ol><p class="sr-only">{E(said)}</p></div><ul class="walk-tips">{tips}</ul>' + note(s)


def table(s, key, icon):
    head = ''.join(f'<th scope="col">{E(c)}</th>' for c in s['columns'])
    marks = s.get('marks', ())
    cell = lambda c: f'<td{" class=is-marked" if c in marks else ""}>{E(c)}</td>'
    rows = ''.join(f'<tr class="ln" style="--i:{i}"><th scope="row">{E(r[0])}</th>' + ''.join(map(cell, r[1:])) + '</tr>' for i, r in enumerate(s['rows']))
    return f'<div class="walk-table" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>' + note(s)


def chart(s, key, icon):
    # The column for the numbers is as wide as the longest one.
    longest = max((len(re.sub('<[^>]+>', '', v)) for v in re.findall('<b>(.*?)</b>', s['html'])), default=0)
    return f'<div class="walk-chart"{f" style=--vals:{longest}" if longest > 5 else ""}><h4>{E(s["title"])}</h4>{s["html"]}</div>' + note(s)


def frame(s, key, icon):
    return f'<div class="walk-frame"><p class="walk-bar"><i></i><i></i><i></i><span>{E(s["title"])}</span><a href="{s["src"]}" target="_blank" rel="noopener">Open it in a tab</a></p><iframe src="{s["src"]}" title="{E(s["title"])}" loading="lazy" sandbox="allow-scripts" allow="clipboard-write"></iframe></div>' + note(s)


SCREENS = dict(picture=picture, window=window, compare=compare, pick=pick, flow=flow, table=table, chart=chart, frame=frame)


def walkthrough(walk, icon):
    """The whole panel. `icon` is the icon function of build.py."""
    steps = ''
    for i, step in enumerate(walk['steps']):
        key, on = f'step-{i + 1}', i == 0
        body = SCREENS[step['show']](step, key, icon)
        steps += (f'<section class="walk-step{" is-on" if on else ""}" data-step style="--time:{step.get("time", 8)}s"><h3 class="walk-name"><button type="button" aria-expanded="{"true" if on else "false"}" aria-controls="{key}"><i class="walk-no">{i + 1}</i><span>{E(step["name"])}</span></button></h3>'
                  f'<div class="walk-text" data-name="{E(step["name"])}"><p>{step["text"]}</p></div><div class="walk-screen is-{step["show"]}" id="{key}">{body}</div></section>')
    return (f'<section class="walk container is-wide" data-walk aria-labelledby="how-it-works"><div class="walk-box surface"><header class="walk-head"><h2 id="how-it-works">{walk.get("title", "How it works")}</h2>'
            f'<button class="walk-play" type="button" hidden aria-pressed="false">{icon("play", 15)}<span>Play</span></button></header>{steps}</div></section>')
