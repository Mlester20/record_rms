import os

# === CONFIGURATION ===
# Folder where scanned documents are stored
SCANS_FOLDER = r"C:\Users\ACER\OneDrive\Documents\Scans"

SUPPORTED_EXTENSIONS = (".pdf", ".jpg", ".jpeg", ".png")


# === FUNCTION: List scanned files ===
def list_scanned_files(folder):
    files = []
    for f in os.listdir(folder):
        if f.lower().endswith(SUPPORTED_EXTENSIONS):
            files.append(f)
    return files

# === MAIN EXECUTION ===
if __name__ == "__main__":
    scanned_files = list_scanned_files(SCANS_FOLDER)
    
    if scanned_files:
        print("Scanned documents found:")
        for file in scanned_files:
            print(f" - {file}")
    else:
        print("No scanned documents found in the folder.")
