import os
from PIL import Image
import pytesseract
import fitz  # PyMuPDF for PDFs

# === CONFIGURATION ===
SCANS_FOLDER = r"C:\Users\ACER\OneDrive\Documents\Scans"
SUPPORTED_EXTENSIONS = (".pdf", ".jpg", ".jpeg", ".png")

# === FUNCTION: Extract text from a file ===
def extract_text(file_path):
    text = ""
    if file_path.lower().endswith(".pdf"):
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()
    elif file_path.lower().endswith((".jpg", ".jpeg", ".png")):
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
    return text.strip()

# === FUNCTION: Process all scanned files ===
def process_scanned_files(folder):
    results = {}
    for filename in os.listdir(folder):
        if filename.lower().endswith(SUPPORTED_EXTENSIONS):
            path = os.path.join(folder, filename)
            text = extract_text(path)
            results[filename] = text
    return results

# === MAIN EXECUTION ===
if __name__ == "__main__":
    scanned_texts = process_scanned_files(SCANS_FOLDER)
    
    if scanned_texts:
        for file, text in scanned_texts.items():
            print(f"\n=== {file} ===")
            print(text[:500] + ("..." if len(text) > 500 else ""))  # print first 500 chars
    else:
        print("No scanned files found.")
