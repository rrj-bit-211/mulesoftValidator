import os


MAX_ZIP_SIZE_MB = int(os.getenv("MAX_ZIP_SIZE_MB", "50"))
MAX_FILE_COUNT = int(os.getenv("MAX_FILE_COUNT", "10000"))
TEMP_BASE_DIR = os.getenv("TEMP_BASE_DIR", None)