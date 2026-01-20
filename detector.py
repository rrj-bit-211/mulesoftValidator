import os
import xml.etree.ElementTree as ET
import json
import re

MULE_NAMESPACES = [
    "http://www.mulesoft.org/schema/mule/core",
    "http://www.mulesoft.org/schema/mule/http",
    "http://www.mulesoft.org/schema/mule/db"
]

def detect_mulesoft_project(root: str) -> dict:
    strong = 0
    weak = 0
    reasons = []
    warnings = []
    metadata = {
        "hasFlows": False,
        "flowCount": 0,
        "hasDataWeave": False
    }

    pom_found = False
    mule_plugin_found = False
    mule_dirs_found = False
    mule_xml_found = False
    mule_version = None

    # Walk project
    for path, dirs, files in os.walk(root):
        for file in files:
            full_path = os.path.join(path, file)

            # pom.xml
            if file == "pom.xml":
                pom_found = True
                try:
                    # Open file with context manager to ensure it is closed
                    with open(full_path, 'rb') as fh:
                        tree = ET.parse(fh)
                        text = ET.tostring(tree.getroot(), encoding="unicode")
                    if "mule-maven-plugin" in text:
                        mule_plugin_found = True
                        reasons.append("pom.xml contains mule-maven-plugin")
                    version_match = re.search(r"<mule.version>(.*?)</mule.version>", text)
                    if version_match:
                        mule_version = version_match.group(1)
                except Exception:
                    warnings.append("Failed to fully parse pom.xml")

            # Mule XML detection
            if file.endswith(".xml"):
                try:
                    # Read XML file safely and close the handle
                    with open(full_path, encoding="utf-8", errors="ignore") as fh:
                        content = fh.read()
                    for ns in MULE_NAMESPACES:
                        if ns in content:
                            mule_xml_found = True
                            metadata["hasFlows"] = True
                            metadata["flowCount"] += content.count("<flow")
                            reasons.append("Mule XML namespace detected")
                            break
                except Exception:
                    continue

            # DataWeave
            if file.endswith(".dwl"):
                metadata["hasDataWeave"] = True

            # mule-artifact.json
            if file == "mule-artifact.json":
                try:
                    # Use context manager when loading JSON
                    with open(full_path, encoding="utf-8", errors="ignore") as fh:
                        data = json.load(fh)
                    mule_version = data.get("minMuleVersion", mule_version)
                except Exception:
                    warnings.append("Failed to parse mule-artifact.json")

        # Directory-based detection
        normalized = path.replace("\\", "/")
        if normalized.endswith("src/main/mule") or normalized.endswith("src/main/resources/mule"):
            mule_dirs_found = True
            reasons.append("Mule project directory found")

    # Strong indicators
    if pom_found and mule_plugin_found:
        strong += 1
    if mule_dirs_found:
        strong += 1
    if mule_xml_found:
        strong += 1

    # Weak indicators
    if metadata["hasDataWeave"]:
        weak += 1
    if mule_version:
        weak += 1

    # Confidence
    if strong >= 2:
        confidence = "HIGH"
    elif strong == 1 and weak >= 1:
        confidence = "MEDIUM"
    elif weak > 0:
        confidence = "LOW"
    else:
        confidence = "NONE"

    is_mulesoft = confidence in ("HIGH", "MEDIUM")

    return {
        "isMuleSoftProject": is_mulesoft,
        "confidence": confidence,
        "projectType": "Mule 4" if mule_version else None,
        "muleRuntimeVersion": mule_version,
        "hasDWL": metadata["hasDataWeave"],
        "buildTool": "Maven" if pom_found else None,
        "reasons": list(set(reasons)) or ["No MuleSoft indicators found"],
        "warnings": warnings,
        "metadata": metadata
    }