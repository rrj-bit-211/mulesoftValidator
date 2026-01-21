from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import tempfile
import shutil
import os

from config import MAX_ZIP_SIZE_MB, MAX_FILE_COUNT, TEMP_BASE_DIR
from zip_utils import validate_zip, ZipValidationError
from detector import detect_mulesoft_project

app = FastAPI(title="MuleSoft Project Detection API")

@app.get("/")
def read_root():
    return {"message": "MuleSoft Validator API is running", "version": "1.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/detect/mulesoft")
async def detect_mulesoft(file: UploadFile = File(...)):
    if not file.filename.endswith(".zip"):
        return JSONResponse(
            status_code=400,
            content={"errorCode": "INVALID_FILE_TYPE", "message": "Only ZIP files are allowed"}
        )

    try:
        chunk = await file.read()
        size_mb = len(chunk) / (1024 * 1024)

        if size_mb > MAX_ZIP_SIZE_MB:
            return JSONResponse(
                status_code=400,
                content={"errorCode": "FILE_TOO_LARGE", "message": "ZIP file exceeds size limit"}
            )

        temp_dir = tempfile.mkdtemp(dir=TEMP_BASE_DIR)
        zip_path = os.path.join(temp_dir, file.filename)

        with open(zip_path, "wb") as f:
            f.write(chunk)

        validate_zip(zip_path, MAX_FILE_COUNT)
        shutil.unpack_archive(zip_path, temp_dir)

        result = detect_mulesoft_project(temp_dir)
        return JSONResponse(status_code=200, content=result)

    except ZipValidationError as e:
        return JSONResponse(
            status_code=400,
            content={"errorCode": "INVALID_ZIP", "message": str(e)}
        )

    except Exception as e:
        return JSONResponse(
            status_code=422,
            content={"errorCode": "PROCESSING_ERROR", "message": "Failed to analyze ZIP"}
        )

    finally:
        if 'temp_dir' in locals():
            shutil.rmtree(temp_dir, ignore_errors=True)