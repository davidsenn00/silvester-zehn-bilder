"""Midnight blue and brass look of the original page, as CSS and small HTML snippets."""

from html import escape

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,500;0,6..96,700;1,6..96,500&family=Archivo:wght@400;500;600&display=swap');

:root {
  --ink: #0a0f24; --ink-2: #121833; --ink-3: #1b2348; --line: #2a3360;
  --brass: #d7a84b; --brass-soft: #f1d79c; --paper: #f3efe6; --muted: #9ba3cb;
  --display: "Bodoni Moda", Georgia, "Times New Roman", serif;
  --body: "Archivo", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}
.stApp {
  background:
    radial-gradient(1100px 620px at 50% -14%, #1a2150 0%, rgba(26,33,80,0) 62%),
    radial-gradient(760px 420px at 88% 8%, rgba(215,168,75,.10) 0%, rgba(215,168,75,0) 70%),
    var(--ink);
}
.stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button p,
.stApp li, .stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"],
.qtitle, .qhint, .sub, .person, .pill, .show-text, .show-count { font-family: var(--body) !important; }
.stApp h1, .stApp h2, .stApp h3, .stApp h1 span, .stApp h2 span, .stApp h3 span {
  font-family: var(--display) !important; font-weight: 700 !important;
  color: var(--paper); letter-spacing: -.01em;
}
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
.block-container { max-width: 900px; padding-top: 2.5rem; }

/* Karten */
[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--ink-2); border: 1px solid var(--line) !important;
  border-radius: 14px !important; box-shadow: 0 18px 50px rgba(3,6,20,.55);
}
[data-testid="stForm"] { border: 0 !important; padding: 0 !important; }

/* Buttons */
.stButton button, .stFormSubmitButton button {
  border-radius: 999px !important; border: 1px solid var(--line) !important;
  background: var(--ink-2) !important; color: var(--paper) !important;
  font-weight: 600 !important; padding: .55rem 1.4rem !important;
}
.stButton button:hover, .stFormSubmitButton button:hover {
  border-color: var(--brass) !important; background: var(--ink-3) !important;
}
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primaryFormSubmit"],
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {
  background: linear-gradient(180deg, var(--brass-soft), var(--brass)) !important;
  color: #2a1d04 !important; border-color: transparent !important;
  box-shadow: 0 10px 26px rgba(215,168,75,.22);
}
.stButton button[kind="primary"] p, .stFormSubmitButton button[kind="primaryFormSubmit"] p,
button[data-testid="stBaseButton-primary"] p, button[data-testid="stBaseButton-primaryFormSubmit"] p {
  color: #2a1d04 !important;
}

/* Eingabefelder */
.stApp input, .stApp textarea {
  background: var(--ink) !important; color: var(--paper) !important; border-radius: 10px !important;
}
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="base-input"] {
  background: var(--ink) !important; border-color: var(--line) !important; border-radius: 10px !important;
}
.stApp label p { color: var(--muted) !important; font-size: .86rem; font-weight: 500; }
[data-testid="stFileUploaderDropzone"] {
  background: var(--ink) !important; border: 1.5px dashed var(--line) !important; border-radius: 12px !important;
}
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--brass) !important; }


/* Seitenleiste */
[data-testid="stSidebar"] { background: var(--ink-2); border-right: 1px solid var(--line); }

/* Bilder */
.stApp img { border-radius: 10px; }

/* Eigene Bausteine */
.hero { text-align: center; padding: 2.5rem 0 1.5rem; }
.eyebrow { font-size: 12px; letter-spacing: .22em; text-transform: uppercase; color: var(--brass);
  font-weight: 600; margin: 0 0 18px; }
.hero h1 { font-size: clamp(2.5rem, 7.2vw, 4.4rem) !important; line-height: 1.1 !important;
  margin: 0 !important; padding: 0 !important; }
.hero h1 [data-testid="stHeaderActionElements"] { display: none; }
.hero h1 em { font-style: italic; color: var(--brass-soft); }
.lede { max-width: 48ch; margin: 20px auto 0 !important; text-align: center; color: var(--muted); font-size: 1.075rem; line-height: 1.6; }
.qrow { display: grid; grid-template-columns: 48px 1fr; gap: 14px; align-items: baseline;
  padding: 11px 0; border-top: 1px solid var(--ink-3); }
.qrow:first-child { border-top: 0; }
.qnum { font-family: var(--display); font-size: 1.15rem; color: var(--brass); font-weight: 700;
  font-variant-numeric: tabular-nums; }
.qhead { display: grid; grid-template-columns: 52px 1fr; gap: 14px; align-items: start; margin-bottom: .4rem; }
.qhead .qnum { font-size: 1.5rem; }
.qtitle { font-size: 1.08rem; font-weight: 600; line-height: 1.35; color: var(--paper); }
.qhint { display: block; color: var(--muted); font-size: .875rem; margin-top: 2px; }
.sub { color: var(--muted); font-size: .95rem; margin: 0 0 .5rem; }
.person { font-weight: 600; font-size: 1.05rem; }
.pill { font-size: .78rem; padding: 3px 11px; border-radius: 999px; border: 1px solid var(--line);
  color: var(--muted); margin-left: 8px; }
.pill.done { color: #0d2417; background: #71c391; border-color: transparent; font-weight: 600; }
.show-q { font-family: var(--display); font-size: clamp(1.15rem, 2.6vw, 1.7rem); color: var(--brass-soft);
  line-height: 1.25; }
.show-count { color: var(--muted); font-size: .88rem; font-variant-numeric: tabular-nums; margin: .2rem 0 .8rem; }
.show-name { font-family: var(--display); font-size: clamp(1.3rem, 3vw, 2rem); color: var(--brass); margin-top: .6rem; }
.show-name.hidden-name { color: var(--muted); font-style: italic; }
.show-text { font-size: clamp(1rem, 2.2vw, 1.3rem); max-width: 58ch; color: var(--paper); }
</style>
"""


def apply() -> None:
    """Inject the page style once per run."""
    st.markdown(CSS, unsafe_allow_html=True)


def html(snippet: str) -> None:
    st.markdown(snippet, unsafe_allow_html=True)


def hero(year: int) -> None:
    html(
        f'<div class="hero"><p class="eyebrow">Silvester {year}</p>'
        "<h1>Unser Jahr in <em>zehn Bildern</em></h1>"
        '<p class="lede">Zehn Fragen, zehn Fotos, pro Foto ein Satz. Jeder füllt das für sich '
        "aus, und an Silvester schauen wir alles gemeinsam an.</p></div>"
    )


def question_list(questions: list[dict]) -> str:
    rows = "".join(
        f'<div class="qrow"><span class="qnum">{number:02d}</span><span>'
        f'<span class="qtitle">{escape(q["label"])}</span>'
        f'<span class="qhint">{escape(q["hint"])}</span></span></div>'
        for number, q in enumerate(questions, start=1)
    )
    return f"<div>{rows}</div>"


def question_head(number: int, question: dict) -> None:
    html(
        f'<div class="qhead"><span class="qnum">{number:02d}</span><div>'
        f'<div class="qtitle">{escape(question["label"])}</div>'
        f'<span class="qhint">{escape(question["hint"])}</span></div></div>'
    )


def person_line(name: str, done: int, total: int) -> None:
    finished = done == total
    pill = (
        '<span class="pill done">Fertig</span>'
        if finished
        else '<span class="pill">Offen</span>'
    )
    html(
        f'<span class="person">{escape(name)}</span>{pill}'
        f'<div class="sub">{done} von {total} beantwortet</div>'
    )


def slide_text(number: int, question: dict, index: int, total: int) -> None:
    html(
        f'<div class="show-q">{number:02d}&nbsp;&nbsp;{escape(question["label"])}</div>'
        f'<div class="show-count">{index + 1} / {total}</div>'
    )


def slide_caption(name: str, hidden: bool, text: str) -> None:
    name_html = (
        '<div class="show-name hidden-name">Wer war das?</div>'
        if hidden
        else f'<div class="show-name">{escape(name)}</div>'
    )
    text_html = f'<div class="show-text">{escape(text)}</div>' if text else ""
    html(name_html + text_html)
