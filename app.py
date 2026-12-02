"""Unser Jahr in zehn Bildern: everyone answers ten questions with a photo and a sentence,
and on New Year's Eve the host shows all answers as a slideshow.

    streamlit run app.py
"""

from datetime import date

import streamlit as st

from questions import QUESTIONS
from storage import Store, credentials, name_key

st.set_page_config(page_title="Unser Jahr in zehn Bildern", layout="centered")


@st.cache_resource
def store() -> Store:
    google = st.secrets["google"]
    creds = credentials(
        google["client_id"], google["client_secret"], google["refresh_token"]
    )
    return Store(creds, st.secrets["sheet_id"], st.secrets["drive_folder_id"])


@st.cache_data(ttl=20, show_spinner=False)
def all_rows() -> list[dict]:
    return store().rows()


@st.cache_data(max_entries=300, show_spinner=False)
def photo(file_id: str) -> bytes:
    return store().download(file_id)


def answers_of(name: str) -> dict[str, dict]:
    key = name_key(name)
    return {
        row["question_id"]: row
        for row in all_rows()
        if name_key(str(row["name"])) == key
    }


def is_answered(row: dict | None) -> bool:
    return bool(row) and bool(row["file_id"] or str(row["text"]).strip())


def people() -> dict[str, dict[str, dict]]:
    """Answers per person, keyed by the name as first entered."""
    grouped: dict[str, dict[str, dict]] = {}
    names: dict[str, str] = {}
    for row in all_rows():
        key = name_key(str(row["name"]))
        names.setdefault(key, str(row["name"]).strip())
        grouped.setdefault(names[key], {})[row["question_id"]] = row
    return grouped


def login() -> None:
    st.caption(f"Silvester {date.today().year}")
    st.title("Unser Jahr in zehn Bildern")
    st.write(
        "Zehn Fragen, zehn Fotos, pro Foto ein Satz. Jeder füllt das für sich aus, "
        "und an Silvester schauen wir alles gemeinsam an."
    )
    with st.form("login"):
        name = st.text_input("Dein Name", max_chars=40)
        password = st.text_input("Passwort", type="password")
        if st.form_submit_button("Los geht's", type="primary"):
            if password == st.secrets["host_password"]:
                st.session_state.update(role="host", name=name.strip())
                st.rerun()
            elif password == st.secrets["participant_password"] and name.strip():
                st.session_state.update(role="guest", name=name.strip())
                st.rerun()
            elif password == st.secrets["participant_password"]:
                st.error("Bitte gib deinen Namen ein.")
            else:
                st.error("Das Passwort stimmt nicht.")
    with st.expander("Die zehn Fragen"):
        for number, question in enumerate(QUESTIONS, start=1):
            st.markdown(f"**{number:02d}** {question['label']}  \n{question['hint']}")


def answer_page(name: str) -> None:
    st.header(f"Deine zehn Bilder, {name}")
    mine = answers_of(name)
    done = sum(is_answered(mine.get(q["id"])) for q in QUESTIONS)
    st.progress(done / len(QUESTIONS), text=f"{done} von {len(QUESTIONS)} beantwortet")
    st.caption(
        "Du kannst jederzeit zurückkommen und etwas ändern. Speichern nicht vergessen."
    )

    with st.form("answers", clear_on_submit=True):
        inputs = {}
        for number, question in enumerate(QUESTIONS, start=1):
            current = mine.get(question["id"], {})
            with st.container(border=True):
                st.markdown(f"**{number:02d}  {question['label']}**")
                st.caption(question["hint"])
                left, right = st.columns([1, 2])
                with left:
                    if current.get("file_id"):
                        st.image(photo(current["file_id"]), width="stretch")
                    upload = st.file_uploader(
                        "Foto ändern" if current.get("file_id") else "Foto",
                        type=["jpg", "jpeg", "png", "heic", "webp"],
                        key=f"photo-{question['id']}",
                    )
                with right:
                    text = st.text_area(
                        "Dein Satz dazu",
                        value=str(current.get("text", "")),
                        max_chars=280,
                        placeholder="Ein Satz reicht.",
                        key=f"text-{question['id']}",
                    )
                inputs[question["id"]] = (current, upload, text)
        submitted = st.form_submit_button("Speichern", type="primary")

    if submitted:
        with st.spinner("Speichert…"):
            for question_id, (current, upload, text) in inputs.items():
                file_id = str(current.get("file_id", ""))
                if upload is not None:
                    file_id = store().upload(
                        upload.getvalue(), f"{name_key(name)}-{question_id}.jpg"
                    )
                if file_id != str(current.get("file_id", "")) or text != str(
                    current.get("text", "")
                ):
                    store().upsert(name, question_id, text, file_id)
        all_rows.clear()
        st.success("Gespeichert.")
        st.rerun()


def overview_page() -> None:
    st.header("Übersicht")
    everyone = people()
    photos = sum(
        bool(row["file_id"]) for rows in everyone.values() for row in rows.values()
    )
    st.write(f"**{len(everyone)}** Teilnehmer, **{photos}** Fotos")
    if not everyone:
        st.info(
            "Noch keine Antworten. Teile den Link und das Passwort mit deinen Freunden."
        )
    for person, rows in sorted(everyone.items()):
        done = sum(is_answered(rows.get(q["id"])) for q in QUESTIONS)
        with st.container(border=True):
            status = "Fertig" if done == len(QUESTIONS) else "Offen"
            st.markdown(
                f"**{person}**: {done} von {len(QUESTIONS)} beantwortet, {status}"
            )
            thumbs = st.columns(len(QUESTIONS))
            for column, question in zip(thumbs, QUESTIONS):
                row = rows.get(question["id"])
                if row and row["file_id"]:
                    column.image(photo(row["file_id"]), width="stretch")
    st.caption(
        "Wer dir die Fotos per Nachricht schickt: Melde dich unter seinem Namen "
        "mit dem Teilnehmer-Passwort an und fülle die Antworten für ihn aus."
    )


def slides(order: str) -> list[tuple[int, dict, str, dict]]:
    everyone = sorted(people().items())
    numbered = list(enumerate(QUESTIONS, start=1))
    if order == "Nach Frage":
        pairs = [(q, p, rows) for q in numbered for p, rows in everyone]
    else:
        pairs = [(q, p, rows) for p, rows in everyone for q in numbered]
    return [
        (number, question, person, rows[question["id"]])
        for (number, question), person, rows in pairs
        if is_answered(rows.get(question["id"]))
    ]


def show_page() -> None:
    controls = st.columns([2, 2, 1])
    order = controls[0].radio(
        "Reihenfolge", ["Nach Frage", "Nach Person"], horizontal=True
    )
    guess = controls[1].toggle("Raten-Modus")
    if controls[2].button("Neu laden"):
        all_rows.clear()

    items = slides(order)
    if not items:
        st.info("Sobald eure Antworten da sind, läuft hier die Show.")
        return
    if st.session_state.get("show_order") != order:
        st.session_state.update(show_order=order, slide=0, revealed=False)
    index = min(st.session_state.get("slide", 0), len(items) - 1)
    number, question, person, row = items[index]

    st.subheader(f"{number:02d}  {question['label']}")
    st.caption(f"{index + 1} / {len(items)}")
    if row["file_id"]:
        st.image(photo(row["file_id"]), width="stretch")
    else:
        st.write("Kein Foto, nur Worte.")
    hidden = guess and not st.session_state.get("revealed", False)
    st.markdown(f"### {'Wer war das?' if hidden else person}")
    if str(row["text"]).strip():
        st.write(str(row["text"]).strip())

    back, reveal, forward = st.columns(3)
    if back.button("Zurück", width="stretch", disabled=index == 0):
        st.session_state.update(slide=index - 1, revealed=False)
        st.rerun()
    if guess and reveal.button("Namen zeigen", width="stretch"):
        st.session_state.revealed = True
        st.rerun()
    if forward.button(
        "Weiter",
        type="primary",
        width="stretch",
        disabled=index == len(items) - 1,
    ):
        st.session_state.update(slide=index + 1, revealed=False)
        st.rerun()


def main() -> None:
    role = st.session_state.get("role")
    if role is None:
        login()
        return
    name = st.session_state["name"]
    with st.sidebar:
        st.write(f"Angemeldet als **{name or 'Gastgeber'}**")
        if role == "host":
            pages = (["Meine Antworten"] if name else []) + [
                "Übersicht",
                "Silvester-Show",
            ]
            page = st.radio("Seite", pages)
        else:
            page = "Meine Antworten"
        if st.button("Abmelden"):
            st.session_state.clear()
            st.rerun()
    if page == "Meine Antworten":
        answer_page(name)
    elif page == "Übersicht":
        overview_page()
    else:
        show_page()


main()
