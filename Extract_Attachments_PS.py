import pandas as pd
import requests
import os
import json

# path where the attachments need to be downloaded to
DOWNLOAD_DIR = r"C:\Users\kchipuri-EXT\OneDrive - Galapagos NV\Attachments"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# path where the python script file exists
os.chdir(r'C:\Users\kchipuri-EXT\OneDrive - Galapagos NV\Attachments')

# input csv file with doc id, major version and minor version columns
df = pd.read_csv(r"C:\Users\kchipuri-EXT\Downloads\LadExpCsv.csv")

VAULT_URL = 'https://glpg-qualitydocs.veevavault.com'
API_VERSION = 'v25.3'
USERNAME = 'YOUR_USERNAME'
PASSWORD = 'YOUR_PASSWORD'

# AUTH WITH DEBUG
auth_url = f'{VAULT_URL}/api/{API_VERSION}/auth'
auth_data = {'username': USERNAME, 'password': PASSWORD}

r = requests.post(auth_url, data=auth_data)

print("Auth Response: ", r.status_code)
print("Auth JSON:", json.dumps(r.json(), indent=2)[:5000])

if r.status_code == 200:

    auth_json = r.json()
    session_id = (
        auth_json.get('sessionId')
        or auth_json.get('data', {}).get('sessionId')
        or auth_json.get('response', {}).get('sessionId')
    )

    if session_id:
        print(f"Session Created. Session ID: {session_id[:200]}...")
    else:
        print("No session found. Full response:", auth_json)

else:
    print("Auth Failed:", r.text)
    exit(1)

# Download Loop
print(f"Authenticated. Processing {len(df)} documents...")

for i, row in df.iterrows():

    url = (
        f"{VAULT_URL}/api/{API_VERSION}/objects/documents/"
        f"{row['id']}/versions/"
        f"{row['major_version_number__v']}/"
        f"{row['minor_version_number__v']}/attachments"
    )

    resp = requests.get(
        url,
        headers={'Authorization': session_id}
    )

    if resp.status_code == 200:

        filename = (
            f"attachments_doc_{row['id']}_"
            f"v{row['major_version_number__v']}."
            f"{row['minor_version_number__v']}.zip"
        )

        save_path = os.path.join(DOWNLOAD_DIR, filename)

        with open(save_path, 'wb') as f:
            f.write(resp.content)

        print(f"[{i+1}/{len(df)}] Saved: {filename}")

    else:
        print(f"[{i+1}] Doc {row['doc_id']}: {resp.status_code}")

print("Download Complete!!")