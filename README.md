# Unser Jahr in zehn Bildern

Ten questions, ten photos, one sentence each. Everyone fills it in on their own, and on
New Year's Eve the host shows all answers as a slideshow, by question or by person, with an
optional guessing mode.

Answers are rows in a Google Sheet, photos are files in a Google Drive folder, both in the
host's own Google account. Nothing personal is stored in this repository.

## Setup (once)

1. **Sheet and folder.** In your Google account, create an empty Google Sheet and a Drive
   folder. Copy their ids from the URLs (see `.streamlit/secrets.toml.example`).
2. **Google Cloud project.** At console.cloud.google.com, create a project and enable the
   *Google Drive API* and the *Google Sheets API*.
3. **OAuth consent screen.** User type *External*, add yourself as test user, then click
   *Publish app* and set it to *In production*. In *Testing* mode Google expires the
   refresh token after seven days, and the app stops working.
4. **OAuth client.** Credentials, Create credentials, OAuth client ID, type *Desktop app*.
   Download the JSON.
5. **Refresh token.** On your computer:

   ```bash
   pip install -r requirements.txt google-auth-oauthlib
   python get_refresh_token.py ~/Downloads/client_secret_....json
   ```

   Log in with the account that owns the Sheet and the folder. Google warns that the app
   is unverified, which is expected for your own app: continue anyway.
6. **Secrets.** Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and
   fill in the passwords, the two ids and the printed `[google]` block.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub (private is fine).
2. At share.streamlit.io, *Create app*, pick the repository, branch `main`, file `app.py`.
3. Under *Advanced settings*, *Secrets*, paste the content of your `secrets.toml`.
4. Share the app link and the participant password with your friends.

## Use

- **Friends** log in with their name and the participant password. The name is the key:
  logging in again under the same name brings back the saved answers.
- **You** log in with the host password. With a name you can also fill in your own
  answers, or those of a friend who sent you the photos by message. The sidebar has the
  overview and the slideshow.
