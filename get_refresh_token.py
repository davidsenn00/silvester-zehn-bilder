"""Run once on your own computer to get the refresh token for .streamlit/secrets.toml.

    pip install google-auth-oauthlib
    python get_refresh_token.py path/to/client_secret.json

A browser window opens, you log in with the Google account that owns the Sheet and the
Drive folder, and the script prints client_id, client_secret and refresh_token.
"""

import sys

from google_auth_oauthlib.flow import InstalledAppFlow

from storage import SCOPES

flow = InstalledAppFlow.from_client_secrets_file(sys.argv[1], SCOPES)
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
print("[google]")
print(f'client_id = "{creds.client_id}"')
print(f'client_secret = "{creds.client_secret}"')
print(f'refresh_token = "{creds.refresh_token}"')
