# Unser Jahr in zehn Bildern

Ten questions, ten photos, one sentence each. Everyone fills it in on their own, and on
New Year's Eve the host shows all answers as a slideshow, by question or by person, with an
optional guessing mode.

Answers and photos live in a private Supabase Storage bucket: one JSON file per person
under `answers/`, one JPEG per photo under `photos/`. The app creates the bucket on its
first start. Nothing personal is stored in this repository.

## Setup

1. Create a free project at supabase.com.
2. Copy the **Project URL** (Project Settings, Data API) and a **secret key**
   (Project Settings, API Keys, `sb_secret_...`).
3. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill in the two
   passwords, the URL and the key.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. At share.streamlit.io, *Create app*, pick this repository, branch `main`, file `app.py`.
2. Under *Advanced settings*, *Secrets*, paste the content of your `secrets.toml`.
3. Share the app link and the participant password with your friends.

## Use

- **Friends** log in with their name and the participant password. The name is the key:
  logging in again under the same name brings back the saved answers.
- **You** log in with the host password. With a name you can also fill in your own
  answers, or those of a friend who sent you the photos by message. The sidebar has the
  overview and the slideshow.
