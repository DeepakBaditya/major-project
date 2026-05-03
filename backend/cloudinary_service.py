import os
import base64
from typing import Optional, Tuple

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

CLOUDINARY_CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME", "")
CLOUDINARY_API_KEY = os.getenv("CLOUDINARY_API_KEY", "")
CLOUDINARY_API_SECRET = os.getenv("CLOUDINARY_API_SECRET", "")
CLOUDINARY_FOLDER = os.getenv("CLOUDINARY_FOLDER", "security-alerts")
CLOUDINARY_URL = os.getenv("CLOUDINARY_URL", "")

CLOUDINARY_ENABLED = bool(CLOUDINARY_URL) or all([CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET])

if CLOUDINARY_ENABLED:
    if CLOUDINARY_URL:
        cloudinary.config(cloudinary_url=CLOUDINARY_URL, secure=True)
    else:
        cloudinary.config(
            cloud_name=CLOUDINARY_CLOUD_NAME,
            api_key=CLOUDINARY_API_KEY,
            api_secret=CLOUDINARY_API_SECRET,
            secure=True,
        )
    print("Cloudinary enabled")
else:
    print("Cloudinary disabled: no valid credentials found")


def upload_image_bytes(image_bytes: bytes, public_id: str) -> Optional[Tuple[str, str]]:
    if not CLOUDINARY_ENABLED:
        print("Cloudinary disabled: missing CLOUDINARY_* environment variables")
        return None
    try:
        # Use data URI payload for consistent Cloudinary ingestion.
        b64 = base64.b64encode(image_bytes).decode("utf-8")
        data_uri = f"data:image/jpeg;base64,{b64}"
        result = cloudinary.uploader.upload(
            data_uri,
            folder=CLOUDINARY_FOLDER,
            public_id=public_id,
            resource_type="image",
            overwrite=True,
        )
        return result.get("secure_url"), result.get("public_id")
    except Exception as exc:
        print(f"Cloudinary image upload failed: {exc}")
        return None


def upload_video_file(video_path: str, public_id: str) -> Optional[Tuple[str, str, str]]:
    if not CLOUDINARY_ENABLED:
        print("Cloudinary disabled: missing CLOUDINARY_* environment variables")
        return None
    try:
        result = cloudinary.uploader.upload(
            video_path,
            folder=CLOUDINARY_FOLDER,
            public_id=public_id,
            resource_type="video",
            overwrite=True,
        )
        fmt = result.get("format") or "mp4"
        return result.get("secure_url"), result.get("public_id"), fmt
    except Exception as exc:
        print(f"Cloudinary video upload failed: {exc}")
        return None
