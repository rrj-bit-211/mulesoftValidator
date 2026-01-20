import zipfile
import os

class ZipValidationError(Exception):
    pass


def validate_zip(zip_path: str, max_files: int):
    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            if z.namelist() != z.namelist():
                raise ZipValidationError("Password-protected ZIP not allowed")

            if len(z.namelist()) > max_files:
                raise ZipValidationError("ZIP contains too many files")

            for name in z.namelist():
                if name.endswith(".zip"):
                    raise ZipValidationError("Nested ZIP files are not allowed")

                # ZIP Slip protection
                if ".." in name or name.startswith("/"):
                    raise ZipValidationError("ZIP path traversal detected")

    except zipfile.BadZipFile:
        raise ZipValidationError("Invalid ZIP archive")