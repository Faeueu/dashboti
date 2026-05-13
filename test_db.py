import httpx, json

config = json.load(open('config.json'))
base = config['supabase_url'].rstrip('/') + '/rest/v1'
headers = {
    'apikey': config['supabase_key'],
    'Authorization': 'Bearer ' + config['supabase_key']
}

for t in ['lojas', 'consultoras', 'realizados', 'metas']:
    r = httpx.get(f"{base}/{t}", headers=headers, params={"select": "*"})
    data = r.json() if r.status_code == 200 else r.text
    count = len(data) if isinstance(data, list) else 'ERROR'
    print(f"{t}: status={r.status_code}, count={count}")
    if isinstance(data, list) and data:
        print(f"  Sample: {data[0]}")
    elif not isinstance(data, list):
        print(f"  Error: {data[:200]}")
