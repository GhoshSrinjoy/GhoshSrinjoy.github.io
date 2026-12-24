"""Writes usual.txt: how long an ad is usually online in Germany, worked out by the project's own function.

    python usual.py <folder of github.com/GhoshSrinjoy/linkedin-job-mcp at 18be393>
"""
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from ghostradar.analysis.baselines import baseline_for

JOBS = {'Bricklayer': 'Maurer', 'Plumber': 'Anlagenmechaniker SHK', 'Electrician': 'Elektroniker für Betriebstechnik', 'Nurse': 'Pflegefachkraft',
        'Software engineer': 'Software Engineer', 'Marketing manager': 'Marketing Manager', 'Office clerk': 'Bürokaufmann'}
lines = ['#: baseline_for(title).expected_days in ghostradar/analysis/baselines.py of github.com/GhoshSrinjoy/linkedin-job-mcp at 18be393, December 24, 2026.',
         '#: How long an ad is usually online in Germany: the median vacancy time of the occupation in 2025, plus 30 days because ads go up earlier.',
         '#: Data: Statistik der Bundesagentur für Arbeit, Engpassanalyse 2025.']
for name, title in JOBS.items():
    usual = baseline_for(f'{title} (m/w/d)')
    if usual.note: sys.exit(f'{title}: {usual.note}')  # a guess for lack of data doesn't belong in the chart
    lines.append(f'{name} | {title} | {usual.expected_days}')
Path(__file__).with_name('usual.txt').write_bytes(('\n'.join(lines) + '\n').encode())
