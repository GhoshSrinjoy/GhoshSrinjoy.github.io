"""How long positions stay open in Germany, by occupation: the figures behind the chart in the ghost job article.

The source is the yearly skills shortage analysis by the statistics office of the German Federal Employment
Agency (Statistik der Bundesagentur für Arbeit). It gives the median "Vakanzzeit" of the postings closed in a
year: the days between the start date the employer wanted and the day the posting was withdrawn.

Usage: python vacancy_times.py <file.zip>   (the file behind SOURCE; needs openpyxl)
Writes vacancy-times.json. For every occupation it takes the skill level with the most employees.
"""
import io, json, statistics, sys, zipfile
from pathlib import Path

import openpyxl

SOURCE = 'https://statistik.arbeitsagentur.de/Statistikdaten/Detail/202512/arbeitsmarktberichte/fachkraefte-engpassanalyse/fachkraefte-engpassanalyse-dl-0-202512-zip.zip?__blob=publicationFile&v=1'
OCCUPATIONS = {
    '8231': 'Hairdressers', '8171': 'Physiotherapists', '3421': 'Plumbing and heating', '8147': 'Dentists', '5212': 'Truck drivers',
    '6210': 'Sales assistants', 'Pflegeberufe': 'Nurses', '2930': 'Cooks', '4341': 'Software developers', '7211': 'Bank clerks',
    '5131': 'Warehouse staff', 'Berufe in der Kindererziehung': 'Childcare workers', '9211': 'Marketing', '7151': 'Human resources', '7140': 'Office staff',
}

book = zipfile.ZipFile(sys.argv[1])
name = next(n for n in book.namelist() if n.endswith('Deutschland_Engpass.xlsx'))
sheets = openpyxl.load_workbook(io.BytesIO(book.read(name)), read_only=True, data_only=True)
found, medians = {}, []
for sheet in sheets:
    rows = list(sheet.iter_rows(values_only=True))
    column = next(i for row in rows[:9] for i, cell in enumerate(row) if cell and 'Vakanzzeit' in str(cell))
    for row in rows:
        title, days = str(row[0] or ''), row[column]
        if not isinstance(days, (int, float)):
            continue
        medians.append(days)
        key = title[:4] if title[:4].isdigit() else title
        if key in OCCUPATIONS:
            staff = row[1] if isinstance(row[1], (int, float)) else 0
            found.setdefault(key, []).append((staff, days, sheet.title, title))
missing = set(OCCUPATIONS) - set(found)
assert not missing, missing
rows = [{'name': OCCUPATIONS[key], 'official_name': best[3], 'level': best[2], 'days': best[1], 'employees': best[0]} for key, best in ((key, max(levels)) for key, levels in found.items())]
rows.sort(key=lambda row: -row['days'])
result = {'source': SOURCE, 'year': 2025, 'occupations_and_levels': len(medians), 'typical_days': statistics.median(medians), 'share_over_90_days': round(sum(d > 90 for d in medians) / len(medians), 3), 'rows': rows}
with open(Path(__file__).with_name('vacancy-times.json'), 'w', encoding='utf-8', newline='\n') as file:
    file.write(json.dumps(result, ensure_ascii=False, indent=1) + '\n')
print(result['occupations_and_levels'], 'medians, typical', result['typical_days'], 'days, over 90 days:', result['share_over_90_days'])
for row in rows:
    print(row['days'], row['name'], '|', row['official_name'], row['level'], row['employees'])
