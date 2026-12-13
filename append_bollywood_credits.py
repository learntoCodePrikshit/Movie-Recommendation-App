import json
import time
from getpass import getpass
from pathlib import Path
import pandas as pd
import requests
from tqdm import tqdm

BASE = Path(__file__).resolve().parent
original = pd.read_csv(BASE / 'tmdb_5000_movies.csv')
updated = pd.read_csv(BASE / 'tmdb_5000_movies_updated.csv')



credits = pd.read_csv(
    BASE / "tmdb_5000_credits.csv",
    low_memory=False,
    dtype={"movie_id": str}
)

# Validate CSV structure
expected_columns = ["movie_id", "title", "cast", "crew"]

if list(credits.columns) != expected_columns:
    raise ValueError(
        f"Invalid CSV structure. "
        f"Expected 4 columns but found {len(credits.columns)}."
    )

# Validate movie IDs
credits["movie_id"] = pd.to_numeric(
    credits["movie_id"],
    errors="raise"
).astype(int)

print("Credits dataset loaded successfully.")
print("Dataset shape:", credits.shape)




columns = credits.columns.tolist()
required = {'movie_id', 'title', 'cast', 'crew'}
if not required.issubset(columns):
    raise ValueError(f'Credits CSV must contain {required}')
original_ids = set(original['id'].astype(int))
existing_ids = set(credits['movie_id'].astype(int))
new = updated.loc[~updated['id'].astype(int).isin(original_ids)].drop_duplicates('id')
if new.empty:
    raise SystemExit('No appended movies found in updated CSV.')
checkpoint = BASE / 'bollywood_credits_checkpoint.jsonl'
output = BASE / 'tmdb_5000_credits_updated.csv'
cache = {}
if checkpoint.exists():
    for line in checkpoint.read_text(encoding='utf-8').splitlines():
        try:
            row = json.loads(line)
            cache[int(row['movie_id'])] = row
        except (ValueError, KeyError):
            continue
key = getpass('Enter TMDB API key (v3): ').strip()
with requests.Session() as session:
    def fetch(mid):
        for attempt in range(8):
            try:
                r = session.get(f'https://api.themoviedb.org/3/movie/{mid}/credits',
                                params={'api_key': key, 'language': 'en-US'}, timeout=30)
                if r.status_code in (401, 403):
                    raise SystemExit('Authentication failed. Check API key.')
                if r.status_code == 429 or r.status_code >= 500:
                    delay = r.headers.get('Retry-After', '')
                    time.sleep(int(delay) if delay.isdigit() else min(60, 2**attempt))
                    continue
                if r.status_code != 200:
                    raise RuntimeError(f'TMDB returned HTTP {r.status_code} for movie {mid}.')
                data = r.json()
                if not isinstance(data.get('cast'), list) or not isinstance(data.get('crew'), list):
                    raise RuntimeError(f'Invalid credits response for {mid}')
                time.sleep(0.08)
                return data
            except (requests.ConnectionError, requests.Timeout):
                time.sleep(min(60, 2**attempt))
        raise RuntimeError(f'Retries exhausted for {mid}. Rerun to resume.')
    rows = []
    for movie in tqdm(new.itertuples(index=False), total=len(new), desc='Movie credits', unit='movie'):
        mid = int(movie.id)
        if mid in existing_ids:
            continue
        if mid not in cache:
            data = fetch(mid)
            row = {'movie_id': mid, 'title': movie.title,
                   'cast': json.dumps(data['cast'], ensure_ascii=False),
                   'crew': json.dumps(data['crew'], ensure_ascii=False)}
            with checkpoint.open('a', encoding='utf-8') as f:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
            cache[mid] = row
        row = dict(cache[mid], title=movie.title)
        rows.append(row)
combined = pd.concat([credits, pd.DataFrame(rows, columns=columns)], ignore_index=True)
missing = set(new['id'].astype(int)) - set(combined['movie_id'].astype(int))
if missing:
    raise RuntimeError(f'Missing credits for {len(missing)} appended movies.')
combined.to_csv(output, index=False, encoding='utf-8-sig')
print(f'Original credits: {len(credits)}; added: {len(rows)}; total: {len(combined)}')
print(f'All {len(new)} appended movie IDs have matching credits rows.')
print(f'Saved: {output}')
