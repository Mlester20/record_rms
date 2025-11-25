import os
import time
import shutil
import threading
import sqlite3
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from PIL import Image
import pytesseract
import fitz  # PyMuPDF
# OpenAI client
import openai

# === CONFIG ===
# Default configured paths (kept for backwards compatibility)
_CONFIG_SCANS = r"C:\Users\Andrea Gayle\OneDrive\Pictures\Scans"
SORTED_FOLDER = r"C:\xampp\Record Folder_sorted"

# Prefer a local `Scans` folder next to this script if it exists (makes the
# script portable when running inside this repository). If not present, fall
# back to the configured `_CONFIG_SCANS` path.
LOCAL_SCANS = os.path.join(os.path.dirname(__file__), "Scans")
# Prefer local `Scans/` only if it contains files; otherwise use the configured
# system scans path. This helps when the repo-local `Scans/` exists but is
# empty while the user's actual scanner deposits files in the configured folder.
if os.path.isdir(LOCAL_SCANS) and os.listdir(LOCAL_SCANS):
    SCANS_FOLDER = LOCAL_SCANS
elif os.path.isdir(_CONFIG_SCANS):
    SCANS_FOLDER = _CONFIG_SCANS
else:
    # Fallback: ensure local scans exists and use it
    os.makedirs(LOCAL_SCANS, exist_ok=True)
    SCANS_FOLDER = LOCAL_SCANS

SUPPORTED_EXTENSIONS = (".pdf", ".jpg", ".jpeg", ".png")

CATEGORIES = [
    "Internal Documents",
    "External Documents",
    "Staff Files",
    "Faculty Files",
    "Restricted Folder",
    "Confidential Folder"
]

# Tesseract OCR path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# === LOGGING ===
import logging
LOG_PATH = os.path.join(os.path.dirname(__file__), "auto_sort_ai.log")
logger = logging.getLogger("auto_sort_ai")
logger.setLevel(logging.INFO)
fmt = logging.Formatter("%(asctime)s %(levelname)s: %(message)s")
ch = logging.StreamHandler()
ch.setFormatter(fmt)
logger.addHandler(ch)
try:
    fh = logging.FileHandler(LOG_PATH, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
except Exception:
    logger.warning("Failed to create log file handler; continuing with console only")

# OpenAI key: prefer environment variable `OPENAI_API_KEY` if set.
env_key = os.getenv("OPENAI_API_KEY")
if env_key:
    try:
        openai.api_key = env_key
    except Exception:
        # some client setups ignore this attribute
        pass

# Option: disable AI usage by setting environment variable USE_AI=0
USE_AI = os.getenv("USE_AI", "1") not in ("0", "false", "False")

# If AI is enabled but no key is available, disable with a warning
if USE_AI and not env_key and not getattr(openai, "api_key", None):
    logger.warning("OPENAI_API_KEY not set - disabling AI features to avoid errors")
    USE_AI = False

# Ensure folders exist
for cat in CATEGORIES:
    try:
        os.makedirs(os.path.join(SORTED_FOLDER, cat), exist_ok=True)
    except Exception as e:
        logger.error("Failed to ensure category folder '%s': %s", cat, e)

# === TEXT EXTRACTION ===
def extract_text(file_path):
    text = ""
    try:
        ext = file_path.lower().split('.')[-1]
        if ext == "pdf":
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()
        elif ext in ("jpg", "jpeg", "png"):
            img = Image.open(file_path)
            text = pytesseract.image_to_string(img)
    except Exception as e:
        print(f"[ERROR] Failed to extract text: {e}")
    return text.strip()

def get_first_words(text, word_limit=500):
    """Return the first `word_limit` words from `text` (default 500)."""
    words = text.split()
    return " ".join(words[:word_limit])


def get_subject_from_text(text, max_words=20):
    """Try to extract a concise subject/title from raw text.

    Strategy:
    - Split into lines; return the first non-empty short line (<= `max_words`).
    - If none found, return the first `max_words` words from the text.
    """
    if not text:
        return ""
    # Prefer first short non-empty line (often the document title)
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        wcount = len(s.split())
        # Heuristic: prefer short lines that look like titles
        if 1 <= wcount <= max_words:
            return s

    # Fallback to the first max_words words
    words = text.split()
    return " ".join(words[:max_words])


def derive_subject_for_filename(file_path, text):
    """Use OCR/text to derive a subject for the filename.

    For images, we may re-run pytesseract with a page segmentation mode
    that tends to produce a good header/line output. For PDFs the `text`
    already contains extracted text via PyMuPDF.
    """
    subject = ""
    try:
        # If we already have text from PDF or previous OCR, try to extract a line
        if text:
            candidate = get_subject_from_text(get_first_words(text, 500), max_words=20)
            if candidate:
                return candidate

        # If no good candidate and file is an image, try a focused OCR pass
        ext = os.path.splitext(file_path)[1].lower()
        if ext in (".jpg", ".jpeg", ".png"):
            try:
                img = Image.open(file_path)
                # Use a psm which treats the image as a single block of text/lines
                ocr_text = pytesseract.image_to_string(img, config='--psm 6')
                candidate = get_subject_from_text(get_first_words(ocr_text, 500), max_words=20)
                if candidate:
                    return candidate
            except Exception:
                pass
    except Exception:
        pass
    return subject

# === AI FUNCTIONS ===
def ai_request(prompt):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[AI ERROR] {e}")
        return ""

def ai_category(text_preview):
    prompt = f"""
Classify this document into one of these categories ONLY:
- Internal Documents
- External Documents
- Staff Files
- Faculty Files
- Restricted Folder
- Confidential Folder

Document preview (first 300 words):
{text_preview}

Return ONLY the category name.
"""
    category = ai_request(prompt)
    if category not in CATEGORIES:
        category = "Restricted Folder"
    return category

def ai_title(text_preview):
    prompt = f"""
Generate a concise descriptive document title (3-7 words) based on this preview (first 300 words).
Return ONLY the title. No quotes or extra text.

{text_preview}
"""
    title = ai_request(prompt)
    # Clean for filename
    safe_title = "".join(c for c in title if c.isalnum() or c in "_- ")
    safe_title = safe_title.replace(" ", "_").strip("_")
    if not safe_title:
        safe_title = "Untitled"
    return safe_title


def categorize_text_ai(text):
    """Wrapper that classifies full text using existing AI helpers."""
    preview = get_first_words(text, 300)
    return ai_category(preview)


def extract_subject_and_type_ai(text):
    """Return (doc_type, subject) inferred from text using AI.

    - `doc_type` is chosen from a short list (Document, Memo, Invoice, Certificate,
      Receipt, Letter, Report, Form, Other).
    - `subject` is a short descriptive title generated by `ai_title`.
    """
    preview = get_first_words(text, 300)
    subject = ai_title(preview)

    prompt = f"""
Choose the best single-word document type from this list: Document, Memo, Invoice, Certificate, Receipt, Letter, Report, Form, Other.
Return ONLY the single word type.

Preview:
{preview}
"""
    doc_type = ai_request(prompt)
    if not doc_type:
        doc_type = "Document"
    # Keep only the first token and sanitize
    doc_type = doc_type.split()[0]
    safe_doc_type = "".join(c for c in doc_type if c.isalnum() or c in "_- ")
    safe_doc_type = safe_doc_type.replace(" ", "_") or "Document"
    return safe_doc_type, subject


def log_file_to_db(filename, category, storage_path, doc_type, subject, content):
    """Log document metadata and full text to a local sqlite DB `record_rms.db`.

    This creates a simple `documents` table if it doesn't exist. Using sqlite keeps
    the dependency footprint minimal for local logging; you can replace this with
    MySQL/MariaDB calls later if needed.
    """
    db_path = os.path.join(os.path.dirname(__file__), "record_rms.db")
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            subject TEXT,
            doc_type TEXT,
            storage_path TEXT,
            content TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            category TEXT
        )
        """)
        cur.execute(
            "INSERT INTO documents (filename, subject, doc_type, storage_path, content, category) VALUES (?,?,?,?,?,?)",
            (filename, subject, doc_type, storage_path, content, category)
        )
        conn.commit()
    except Exception as e:
        print(f"[DB ERROR] Failed to log to DB: {e}")
    finally:
        try:
            conn.close()
        except:
            pass


# === PROCESS FILE ===
def sort_file(file_path):
    """Sort a single file: extract text, classify, build filename, move, and log.

    Returns: (new_filename, category)
    """
    filename = os.path.basename(file_path)

    # Extract full text
    text = extract_text(file_path)

    # AI classification
    category = "Restricted Folder" if not text else categorize_text_ai(text)

    # AI subject + doc type
    if not text:
        doc_type, subject_ai = ("Document", os.path.splitext(filename)[0])
    else:
        doc_type, subject_ai = extract_subject_and_type_ai(text)

    # Prefer a Tesseract-derived subject (first line / header) for filenames;
    # fallback to AI-generated subject if OCR-derived subject is empty.
    subject_tess = derive_subject_for_filename(file_path, text)
    subject = subject_tess if subject_tess else subject_ai

    # sanitize subject and doc_type for filenames
    def _safe(s):
        s2 = "".join(c for c in s if c.isalnum() or c in " _-()").strip()
        return s2.replace(" ", "_") or "Unknown"

    doc_type_safe = _safe(doc_type)
    subject_safe = _safe(subject)

    # Create category folder
    category_folder = os.path.join(SORTED_FOLDER, category)
    os.makedirs(category_folder, exist_ok=True)

    # Final filename (do NOT include the original filename)
    ext = os.path.splitext(filename)[1]
    today_str = datetime.now().strftime("%Y-%m-%d")
    # Use the extracted subject as the title (first part of filename).
    # Keep doc_type stored in DB but do not prefix filenames with it.
    base_name = f"{subject_safe}_{today_str}"

    # Ensure filename is unique in destination by appending numeric suffixes
    new_filename = f"{base_name}{ext}"
    dest_path = os.path.join(category_folder, new_filename)
    suffix = 1
    while os.path.exists(dest_path):
        new_filename = f"{base_name}_{suffix}{ext}"
        dest_path = os.path.join(category_folder, new_filename)
        suffix += 1

    # Move the file
    try:
        shutil.move(file_path, dest_path)
    except Exception as e:
        print(f"[ERROR] Failed to move '{filename}': {e}")
        return None, None

    # Log to DB with full content text
    log_file_to_db(new_filename, category, dest_path, doc_type_safe, subject_safe, text)

    print(f"✅ Sorted '{filename}' → {category} → '{new_filename}'")
    return new_filename, category


def process_file(file_path):
    print(f"\n[PROCESSING] {os.path.basename(file_path)}")
    sort_file(file_path)

def process_existing_files():
    for filename in os.listdir(SCANS_FOLDER):
        file_path = os.path.join(SCANS_FOLDER, filename)
        if os.path.isfile(file_path) and file_path.lower().endswith(SUPPORTED_EXTENSIONS):
            process_file(file_path)

# === WATCHDOG ===
class ScanHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory and event.src_path.lower().endswith(SUPPORTED_EXTENSIONS):
            time.sleep(1)  # wait for file to finish writing
            threading.Thread(target=process_file, args=(event.src_path,)).start()

# === MAIN ===
def start_watch():
    print(f"Watching folder: {SCANS_FOLDER}")
    print("Categories:", ", ".join(CATEGORIES))
    print("Press Ctrl+C to stop.")

    observer = Observer()
    observer.schedule(ScanHandler(), SCANS_FOLDER, recursive=False)
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping...")
        observer.stop()
    observer.join()

if __name__ == "__main__":
    os.makedirs(SORTED_FOLDER, exist_ok=True)

    # Ensure the scans folder exists and show which folder we'll use
    os.makedirs(SCANS_FOLDER, exist_ok=True)
    print(f"Using scans folder: {SCANS_FOLDER}")

    # First process any existing/backlogged files, then start the watcher
    process_existing_files()
    start_watch()
