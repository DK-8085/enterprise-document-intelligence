from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


MAX_FILE_SIZE = 10 * 1024 * 1024

STORAGE_DIR = (
    Path(__file__).resolve().parents[2]
    / "storage"
    / "documents"
)


async def save_upload_file(
    upload_file: UploadFile,
    suffix: str,
) -> tuple[Path, int]:

    STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid4()}{suffix}"
    file_path = STORAGE_DIR / filename

    total_size = 0

    try:
        with file_path.open("wb") as destination:
            while chunk := await upload_file.read(1024 * 1024):
                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise ValueError(
                        "File exceeds the 10 MB limit"
                    )

                destination.write(chunk)

        # Reject empty files
        if total_size == 0:
            raise ValueError("Uploaded file is empty")

        # Return both values
        return file_path, total_size

    except Exception:
        file_path.unlink(missing_ok=True)
        raise

    finally:
        await upload_file.close()
