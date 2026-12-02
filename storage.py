"""Answers and photos in a private Supabase Storage bucket.

Each person's answers are one JSON file under `answers/`, each photo one JPEG under `photos/`.
"""

import hashlib
import io
import json
import uuid
from datetime import UTC, datetime

import requests
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()

BUCKET = "silvester"
MAX_SIDE = 2200
JPEG_QUALITY = 86
TIMEOUT = 30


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
    """Read and write answers and photos through the Supabase Storage API."""

    def __init__(self, url: str, key: str):
        self.base = f"{url.rstrip('/')}/storage/v1"
        self.session = requests.Session()
        self.session.headers["apikey"] = key
        # Legacy service_role keys are JWTs and also go in the Authorization header,
        # the newer sb_secret_ keys only in the apikey header.
        if key.startswith("eyJ"):
            self.session.headers["Authorization"] = f"Bearer {key}"
        self._ensure_bucket()

    def _ensure_bucket(self) -> None:
        response = self.session.get(f"{self.base}/bucket/{BUCKET}", timeout=TIMEOUT)
        if response.ok:
            return
        created = self.session.post(
            f"{self.base}/bucket",
            json={"id": BUCKET, "name": BUCKET, "public": False},
            timeout=TIMEOUT,
        )
        created.raise_for_status()

    def _put(self, path: str, data: bytes, content_type: str) -> None:
        response = self.session.post(
            f"{self.base}/object/{BUCKET}/{path}",
            data=data,
            headers={"Content-Type": content_type, "x-upsert": "true"},
            timeout=TIMEOUT,
        )
        response.raise_for_status()

    def _get(self, path: str) -> bytes:
        response = self.session.get(
            f"{self.base}/object/{BUCKET}/{path}", timeout=TIMEOUT
        )
        response.raise_for_status()
        return response.content

    @staticmethod
    def _answers_path(name: str) -> str:
        digest = hashlib.sha1(name_key(name).encode()).hexdigest()[:16]
        return f"answers/{digest}.json"

    def _person(self, name: str) -> dict:
        response = self.session.get(
            f"{self.base}/object/{BUCKET}/{self._answers_path(name)}", timeout=TIMEOUT
        )
        if response.status_code in (400, 404):
            return {"name": name.strip(), "answers": {}}
        response.raise_for_status()
        return response.json()

    def rows(self) -> list[dict]:
        """All answers as dicts with the keys name, question_id, text, file_id."""
        listing = self.session.post(
            f"{self.base}/object/list/{BUCKET}",
            json={"prefix": "answers", "limit": 1000},
            timeout=TIMEOUT,
        )
        listing.raise_for_status()
        rows = []
        for entry in listing.json():
            if not entry["name"].endswith(".json"):
                continue
            person = json.loads(self._get(f"answers/{entry['name']}"))
            rows += [
                {
                    "name": person["name"],
                    "question_id": question_id,
                    "text": answer.get("text", ""),
                    "file_id": answer.get("file_id", ""),
                }
                for question_id, answer in person["answers"].items()
            ]
        return rows

    def upsert(self, name: str, question_id: str, text: str, file_id: str) -> None:
        """Write one answer, replacing the earlier answer of the same person and question."""
        person = self._person(name)
        person["answers"][question_id] = {
            "text": text,
            "file_id": file_id,
            "updated_at": datetime.now(UTC).isoformat(),
        }
        body = json.dumps(person, ensure_ascii=False).encode()
        self._put(self._answers_path(name), body, "application/json")

    def upload(self, data: bytes, filename: str) -> str:
        """Store a shrunk photo and return its path, which serves as its file id."""
        path = f"photos/{uuid.uuid4().hex}.jpg"
        self._put(path, shrink(data), "image/jpeg")
        return path

    def download(self, file_id: str) -> bytes:
        """Bytes of one photo."""
        return self._get(file_id)
