import json
import time
from datetime import date
from getpass import getpass
from pathlib import Path

import pandas as pd
import requests
from tqdm import tqdm

BASE = Path(__file__).resolve().parent
SOURCE = BASE / 'tmdb_5000_movies.csv'
OUTPUT = BASE / 'tmdb_5000_movies_updated.csv'
CHECKPOINT = BASE / 'bollywood_checkpoint.jsonl'
TARGET = 5000
JSON_COLUMNS = {'genres', 'keywords', 'production_companies', 'production_countries', 'spoken_languages'}

original = pd.read_csv(SOURCE)
columns = original.columns.tolist()
if 'id' not in columns:
    raise ValueError('Original CSV must contain an id column.')
existing_ids = set(pd.to_numeric(original['id'], errors='raise').astype(int))
api_key = getpass('Enter your TMDB API key (v3): ').strip()
session = requests.Session()

def fetch(endpoint, **params):
    for attempt in range(8):
        try:
            response = session.get('https://api.themoviedb.org/3/' + endpoint,
                                   params={'api_key': api_key, 'language': 'en-US', **params}, timeout=30)
            if response.status_code in (401, 403):
                raise SystemExit('TMDB authentication failed. Check your API key.')
            if response.status_code == 429 or response.status_code >= 500:
                delay = response.headers.get('Retry-After', '')
                time.sleep(float(delay) if delay.isdigit() else min(60, 2 ** attempt))
                continue
            response.raise_for_status()
            time.sleep(0.08)
            return response.json()
        except (requests.ConnectionError, requests.Timeout):
            time.sleep(min(60, 2 ** attempt))
    raise RuntimeError('TMDB request failed repeatedly. Rerun to resume.')

def make_row(movie):
    row = {c: movie.get(c) for c in columns}
    for c in JSON_COLUMNS.intersection(columns):
        value = movie.get(c) or []
        if c == 'keywords':
            value = value.get('keywords', []) if isinstance(value, dict) else value
        fields = {'genres': ('id','name'), 'keywords': ('id','name'),
                  'production_companies': ('id','name'),
                  'production_countries': ('iso_3166_1','name'),
                  'spoken_languages': ('iso_639_1','name')}[c]
        row[c] = json.dumps([{k: item.get(k) for k in fields} for item in value], ensure_ascii=False)
    return row

cached = {}
if CHECKPOINT.exists():
    with CHECKPOINT.open(encoding='utf-8') as f:
        for line in f:
            try:
                row = json.loads(line)
                cached[int(row['id'])] = row
            except (ValueError, KeyError):
                continue

rows = []
seen = set(existing_ids)
today = date.today().isoformat()
# Search each year newest to oldest, avoiding TMDB's 500-page ceiling.
with tqdm(total=TARGET, desc='Hindi movies collected', unit='movie') as bar:
    for year in range(date.today().year, 1894, -1):
        if len(rows) >= TARGET:
            break
        filters = {'with_original_language': 'hi', 'with_origin_country': 'IN',
                   'sort_by': 'primary_release_date.desc', 'include_adult': 'false',
                   'include_video': 'false', 'primary_release_date.gte': f'{year}-01-01',
                   'primary_release_date.lte': min(today, f'{year}-12-31')}
        page = 1
        while len(rows) < TARGET:
            result = fetch('discover/movie', page=page, **filters)
            for item in result.get('results', []):
                mid = int(item['id'])
                if mid in seen:
                    continue
                seen.add(mid)
                if mid in cached:
                    row = cached[mid]
                else:
                    movie = fetch(f'movie/{mid}', append_to_response='keywords')
                    if movie.get('status') != 'Released' or not movie.get('release_date') or movie['release_date'] > today:
                        continue
                    row = make_row(movie)
                    with CHECKPOINT.open('a', encoding='utf-8') as f:
                        f.write(json.dumps(row, ensure_ascii=False) + '\n')
                rows.append(row)
                bar.update(1)
                if len(rows) >= TARGET:
                    break
            if page >= min(500, result.get('total_pages', 0)):
                break
            page += 1

new = pd.DataFrame(rows, columns=columns)
if 'release_date' in columns:
    new = new.sort_values('release_date', ascending=False, kind='stable')
combined = pd.concat([original, new], ignore_index=True)
combined.to_csv(OUTPUT, index=False, encoding='utf-8-sig')
print(f'Original movies: {len(original)}; added: {len(new)}; total: {len(combined)}')
print(f'Saved to: {OUTPUT}')
if len(new) < TARGET:
    print('Warning: fewer than 5000 eligible movies were returned.')
