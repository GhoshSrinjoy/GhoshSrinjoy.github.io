"""Charts for the articles, as plain HTML. They take their colors from the site's theme, need no script, and stay
readable on a phone. Every number stands next to its mark, so nothing depends on color or on hovering."""
from html import escape as E


def percent(share, digits=0):
    """0.284 becomes 28%. A share that would round to 0 or 100 but isn't gets a < or > instead."""
    value = share * 100
    step = 10 ** -digits
    if 0 < value < step / 2: return f'<{step:g}%'
    if 100 > value > 100 - step / 2: return f'>{100 - step:g}%'
    return f'{value:.{digits}f}%'


def heat(corner, columns, rows, note=''):
    """A table of shares. rows: (name, small print, [share per column], strong). The larger the share, the brighter its cell."""
    head = ''.join(f'<th scope="col">{E(str(c))}</th>' for c in columns)
    body = ''
    for name, about, shares, strong in rows:
        cells = ''
        for column, share in zip(columns, shares):
            text = percent(share).rstrip('%') if share >= .005 else ''
            kind = ' '.join(name for name, yes in (('is-bright', share > .42), ('is-long', len(text) > 2)) if yes)
            cells += f'<td{f" class={kind!r}" if kind else ""} style="--v:{share * 100:.1f}%" data-tip="{E(f"{name}: {column} gets {percent(share, 1)}")}">{E(text) or "<span>0</span>"}</td>'
        body += f'<tr{" class=is-apart" if strong else ""}><th scope="row">{E(name)}<small>{E(about)}</small></th>{cells}</tr>'
    after = f'<p class="chart-note">{note}</p>' if note else ''
    return f'<div class="table-scroll"><table class="heat"><thead><tr><th scope="col">{E(corner)}</th>{head}</tr></thead><tbody>{body}</tbody></table></div>{after}'


def bars(rows, most, unit='', strong=()):
    """Horizontal bars. rows: (name, small print, value, text). The rows whose name is in strong stand out."""
    out = ''
    for name, about, value, text in rows:
        small = f'<small>{E(about)}</small>' if about else ''
        out += f'<li{"" if not strong or name in strong else " class=is-quiet"}><span class="bar-name">{E(name)}{small}</span><span class="bar-track"><i style="--v:{100 * value / most:.2f}%"></i></span><b>{E(text)}{E(unit)}</b></li>'
    return f'<ol class="bars">{out}</ol>'


def pairs(rows, before, after, digits=0, most=1):
    """Two bars per row, for a share before and after something. rows: (name, small print, share before, share after).
    `most` is the share that fills the whole width."""
    out = ''
    for name, about, first, second in rows:
        out += (f'<li><span class="bar-name">{E(name)}<small>{E(about)}</small></span><span class="bar-pair">'
                f'<span class="bar-track is-quiet"><i style="--v:{first / most * 100:.2f}%"></i><b>{E(percent(first, digits))}</b></span>'
                f'<span class="bar-track"><i style="--v:{second / most * 100:.2f}%"></i><b>{E(percent(second, digits))}</b></span></span></li>')
    return f'<p class="chart-key"><span class="is-quiet">{E(before)}</span><span>{E(after)}</span></p><ol class="bars is-paired">{out}</ol>'


def meters(columns, rows, caption):
    """A table whose cells can carry a small bar. A cell is a text, or (text, share) for a bar of that length."""
    head = ''.join(f'<th scope="col">{E(c)}</th>' for c in columns)
    body = ''
    for name, about, cells, strong in rows:
        inner = ''
        for column, cell in zip(columns[1:], cells):
            text, share = cell if isinstance(cell, tuple) else (cell, None)
            bar = f'<i style="--v:{max(0, min(1, share)) * 100:.1f}%"></i>' if share is not None else ''
            inner += f'<td data-label="{E(column)}"><b>{E(text)}</b>{bar}</td>'
        body += f'<tr{" class=is-strong" if strong else ""}><th scope="row">{E(name)}<small>{E(about)}</small></th>{inner}</tr>'
    return f'<div class="table-scroll" role="region" aria-label="{E(caption)}" tabindex="0"><table class="meters"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
