from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import zipfile
import tempfile
import os
import shutil

app = FastAPI(title="MuleSoft Project Validator API")


def validate_mulesoft_project(extract_path: str) -> dict:
    """
    Validates whether extracted ZIP is a MuleSoft project
    """

    pom_exists = False
    mule_artifact_exists = False
    mule_flow_count = 0

    for root, dirs, files in os.walk(extract_path):
        if "pom.xml" in files:
            pom_exists = True

        if "mule-artifact.json" in files:
            mule_artifact_exists = True

        if "mule" in root.replace("\\", "/") and root.endswith("/mule"):
            mule_flow_count += len([f for f in files if f.endswith(".xml")])

    is_mulesoft = pom_exists and mule_artifact_exists

    return {
        "is_mulesoft_project": is_mulesoft,
        "details": {
            "pom.xml": pom_exists,
            "mule-artifact.json": mule_artifact_exists,
            "mule_flows_found": mule_flow_count
        }
    }


@app.post("/validate-mulesoft")
async def validate_mulesoft_zip(file: UploadFile = File(...)):
    if not file.filename.endswith(".zip"):
        return JSONResponse(
            status_code=400,
            content={"message": "Invalid file type. Please upload a ZIP file."}
        )

    temp_dir = tempfile.mkdtemp()

    try:
        zip_path = os.path.join(temp_dir, file.filename)

        with open(zip_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(temp_dir)

        validation_result = validate_mulesoft_project(temp_dir)

        if validation_result["is_mulesoft_project"]:
            return {
                "message": "Valid MuleSoft project detected",
                **validation_result
            }
        else:
            return {
                "message": "Not a MuleSoft project",
                **validation_result
            }

    except zipfile.BadZipFile:
        return JSONResponse(
            status_code=400,
            content={"message": "Invalid ZIP file"}
        )

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)