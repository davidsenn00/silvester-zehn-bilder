"""Answers in a Google Sheet, photos in a Google Drive folder, both under the host's account."""

import io
from datetime import UTC, datetime

import gspread
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets",
]
TOKEN_URI = "https://oauth2.googleapis.com/token"
HEADER = ["name", "question_id", "text", "file_id", "updated_at"]
MAX_SIDE = 2200
JPEG_QUALITY = 86


def credentials(client_id: str, client_secret: str, refresh_token: str) -> Credentials:
    """OAuth credentials of the host's Google account from a stored refresh token."""
    return Credentials(
        None,
        refresh_token=refresh_token,
        token_uri=TOKEN_URI,
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )


def name_key(name: str) -> str:
    """Key under which a participant's answers are stored, so that 'Anna ' and 'anna' match."""
    return " ".join(name.split()).casefold()


def shrink(data: bytes) -> bytes:
    """Rotate a photo upright and shrink it to at most MAX_SIDE pixels, as JPEG."""
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    image.save(out, format="JPEG", quality=JPEG_QUALITY)
    return out.getvalue()


class Store:
    """Read and write answers and photos.

    Each answer is one row of the worksheet `answers` with the columns of HEADER.
    """

    def __init__(self, creds: Credentials, sheet_id: str, folder_id: str):
        self.folder_id = folder_id
        self.drive = build("drive", "v3", credentials=creds, cache_discovery=False)
        spreadsheet = gspread.authorize(creds).open_by_key(sheet_id)
        try:
            self.sheet = spreadsheet.worksheet("answers")
        except gspread.WorksheetNotFound:
            self.sheet = spreadsheet.add_worksheet(
                "answers", rows=1000, cols=len(HEADER)
            )
        if self.sheet.row_values(1) != HEADER:
            self.sheet.update(range_name="A1:E1", values=[HEADER])

    def rows(self) -> list[dict]:
        """All answer rows as dicts with the keys of HEADER."""
        return self.sheet.get_all_records(expected_headers=HEADER)

    def upsert(self, name: str, question_id: str, text: str, file_id: str) -> None:
        """Write one answer, replacing the row of the same person and question if it exists."""
        values = [[name, question_id, text, file_id, datetime.now(UTC).isoformat()]]
        key = name_key(name)
        for index, row in enumerate(self.rows(), start=2):
            if name_key(str(row["name"])) == key and row["question_id"] == question_id:
                self.sheet.update(range_name=f"A{index}:E{index}", values=values)
                return
        self.sheet.append_row(values[0], value_input_option="RAW")

    def upload(self, data: bytes, filename: str) -> str:
        """Upload a shrunk photo into the Drive folder and return its file id."""
        media = MediaIoBaseUpload(io.BytesIO(shrink(data)), mimetype="image/jpeg")
        body = {"name": filename, "parents": [self.folder_id]}
        return (
            self.drive.files()
            .create(body=body, media_body=media, fields="id")
            .execute()["id"]
        )

    def download(self, file_id: str) -> bytes:
        """Bytes of one photo."""
        return self.drive.files().get_media(fileId=file_id).execute()
