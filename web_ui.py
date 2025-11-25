import os
import shutil
import time
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from urllib.parse import unquote
from jose import JWTError, jwt
import pymysql
import secrets
from datetime import datetime, timedelta
from urllib.parse import unquote

# FastAPI core
from fastapi import FastAPI, Request, Form, UploadFile, File, Depends, HTTPException, status, Query, Body
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# ==============================
# Configuration
# ==============================
SORTED_FOLDER = r"C:\Users\User\Downloads\Record_FilesV5.0\RecordFolder_sorted"
NEW_FILE_WINDOW = 5 * 60  # 5 minutes
SECRET_KEY = secrets.token_urlsafe(32)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# ==============================
# Database Connection
# ==============================
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",  # Update if you have a password
        database="record_rms",
        cursorclass=pymysql.cursors.DictCursor
    )

# ==============================
# Auth Functions
# ==============================
def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def authenticate_user(username: str, password: str):
    try:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                user = cursor.fetchone()
                if user and user['password'] == password:
                    return user
        finally:
            conn.close()
    except Exception as e:
        print(f"Authentication error: {e}")
    return None

# ==============================
# Routes
# ==============================
@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return RedirectResponse(url="/login")

@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    user = authenticate_user(username, password)
    if not user:
        return templates.TemplateResponse("index.html", {"request": request, "error": "Invalid credentials"})
    access_token = create_access_token(data={"sub": user['username']})
    response = RedirectResponse(url="/dashboard", status_code=302)
    response.set_cookie(key="access_token", value=access_token, httponly=True)
    return response

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse(url="/login")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            return RedirectResponse(url="/login")
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
        conn.close()
        if not user:
            return RedirectResponse(url="/login")
        return templates.TemplateResponse("dashboard.html", {"request": request, "user": user})
    except JWTError:
        return RedirectResponse(url="/login")

@app.get("/forgot-password", response_class=HTMLResponse)
def forgot_password_page(request: Request):
    return templates.TemplateResponse("forgot.html", {"request": request})

@app.post("/forgot-password")
async def forgot_password(request: Request, email: str = Form(...)):
    try:
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
                user = cursor.fetchone()
        finally:
            conn.close()
        if user:
            reset_token = create_access_token(data={"sub": user['username']}, expires_delta=timedelta(hours=1))
            reset_link = f"http://localhost:8000/reset-password?token={reset_token}"
            return templates.TemplateResponse("forgot_success.html", {"request": request, "reset_link": reset_link, "email": email})
        return templates.TemplateResponse("forgot_success.html", {"request": request, "reset_link": None, "email": email})
    except Exception as e:
        print(f"Forgot password error: {e}")
        return templates.TemplateResponse("forgot_success.html", {"request": request, "reset_link": None, "email": email})

@app.get("/reset-password", response_class=HTMLResponse)
def reset_password_page(request: Request, token: str):
    return templates.TemplateResponse("reset.html", {"request": request, "token": token})

@app.post("/reset-password")
async def reset_password(request: Request, token: str = Form(...), password: str = Form(...), confirm_password: str = Form(...)):
    try:
        if password != confirm_password:
            return templates.TemplateResponse("reset.html", {"request": request, "token": token, "error": "Passwords do not match"})
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("UPDATE users SET password = %s WHERE username = %s", (password, username))
            conn.commit()
        finally:
            conn.close()
        return RedirectResponse(url="/login", status_code=302)
    except JWTError:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    except Exception as e:
        print(f"Reset password error: {e}")
        raise HTTPException(status_code=500, detail="Error resetting password")

@app.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie("access_token")
    return response

@app.post("/verify-user")
async def verify_user(request: Request):
    try:
        data = await request.json()
        username = data.get("username")
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                user = cursor.fetchone()
        finally:
            conn.close()
        return {"exists": user is not None}
    except Exception as e:
        print(f"Verify user error: {e}")
        return {"exists": False}

#===============================
# function for updating profile
#==============================
@app.get("/changeprofile", response_class=HTMLResponse)
def change_profile(request: Request):
    return templates.TemplateResponse("changeprofile.html", {"request": request})


# ==============================
# Utility Functions
# ==============================
def get_categories(path=SORTED_FOLDER):
    """Recursively scan folder and return nested dict."""
    categories = {}
    current_time = time.time()
    for name in os.listdir(path):
        full_path = os.path.join(path, name)
        if os.path.isdir(full_path):
            categories[name] = get_categories(full_path)
        else:
            is_new = current_time - os.path.getmtime(full_path) <= NEW_FILE_WINDOW
            categories.setdefault("_files", []).append({"name": name, "is_new": is_new})
    return categories

# ==============================
# HTML Pages
# ==============================
@app.get("/", response_class=HTMLResponse)
@app.get("/folder/{folder_path:path}", response_class=HTMLResponse)
def home(request: Request, folder_path: str = None):
    categories = get_categories()
    folder_path = folder_path or ""
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "categories": categories,
            "current_folder": folder_path
        }
    )

# ==============================
# API Endpoints
# ==============================
@app.get("/api/categories")
def api_categories():
    """Return all nested folders/files recursively."""
    return get_categories()


@app.get("/api/list")
def api_list(path: str = Query("")):
    path = unquote(path)
    abs_path = os.path.normpath(os.path.join(SORTED_FOLDER, path))
    print("Requested path:", path)
    print("Absolute path:", abs_path)

    if not os.path.exists(abs_path) or not os.path.isdir(abs_path):
        return JSONResponse(status_code=404, content={"error": "Folder not found"})

    folders, files = [], []
    for entry in os.listdir(abs_path):
        full_path = os.path.join(abs_path, entry)
        if os.path.isdir(full_path):
            folders.append(entry)
        else:
            files.append(entry)
    return {"path": path, "folders": folders, "files": files}

@app.post("/api/create-folder")
def create_folder(payload: dict = Body(...)):
    folder_name = payload.get("name")
    path = payload.get("path", "")

    if not folder_name:
        return JSONResponse(status_code=400, content={"error": "Folder name required"})

    abs_path = os.path.join(SORTED_FOLDER, path, folder_name)

    # Security: prevent folder traversal
    if not os.path.abspath(abs_path).startswith(os.path.abspath(SORTED_FOLDER)):
        return JSONResponse(status_code=403, content={"error": "Access denied"})

    if os.path.exists(abs_path):
        return JSONResponse(status_code=400, content={"error": "Folder already exists"})

    try:
        os.makedirs(abs_path)
        return {"success": True, "path": os.path.join(path, folder_name)}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# ==============================
# Serve Files
# ==============================
@app.get("/files/{file_path:path}")
def serve_file(file_path: str):
    file_path = unquote(file_path)
    abs_path = os.path.join(SORTED_FOLDER, file_path)

    if not os.path.abspath(abs_path).startswith(os.path.abspath(SORTED_FOLDER)):
        raise HTTPException(status_code=403, detail="Access denied")

    if os.path.exists(abs_path) and os.path.isfile(abs_path):
        return FileResponse(abs_path)
    else:
        raise HTTPException(status_code=404, detail="File not found")

# ==============================
# Rename Folder
# ==============================
@app.post("/api/rename-folder")
def rename_folder(data: dict = Body(...)):
    old_path = os.path.join(SORTED_FOLDER, data["path"], data["old_name"])
    new_path = os.path.join(SORTED_FOLDER, data["path"], data["new_name"])

    if not os.path.exists(old_path):
        return JSONResponse(status_code=404, content={"error": "Folder not found"})
    
    if os.path.exists(new_path):
        return JSONResponse(status_code=400, content={"error": "Folder with new name already exists"})
    
    try:
        os.rename(old_path, new_path)
        return {"success": True}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# ==============================
# Delete Folder
# ==============================
BASE_FOLDER = r"C:\xampp\Record Folder_sorted"

@app.post("/api/delete-folder")
async def delete_folder(request: Request):
    data = await request.json()
    path = unquote(data.get("path", ""))
    name = unquote(data.get("name", ""))

    if not name:
        return JSONResponse({"success": False, "error": "No folder name provided"}, status_code=400)

    full_path = os.path.join(BASE_FOLDER, path, name)
    print(f"Deleting folder at: {full_path}")

    if not os.path.exists(full_path):
        return JSONResponse({"success": False, "error": "Folder not found"}, status_code=404)

    try:
        shutil.rmtree(full_path)
        return {"success": True}
    except Exception as e:
        return JSONResponse({"success": False, "error": str(e)}, status_code=500)

# ==============================
# Move File
# ==============================
@app.post("/api/move-file")
async def move_file(req: Request):
    try:
        data = await req.json()
        path = data.get("path", "").strip()
        file_name = data.get("file", "").strip()
        destination = data.get("destination", "").strip()

        if not path or not file_name or not destination:
            return JSONResponse(status_code=400, content={"success": False, "error": "Missing path, file, or destination"})

        src = os.path.join(BASE_FOLDER, path, file_name)
        dest_folder = os.path.join(BASE_FOLDER, destination)
        dest = os.path.join(dest_folder, file_name)

        if not os.path.exists(src):
            return JSONResponse(status_code=400, content={"success": False, "error": "Source file does not exist"})

        if not os.path.exists(dest_folder):
            return JSONResponse(status_code=400, content={"success": False, "error": "Destination folder does not exist"})

        shutil.move(src, dest)
        return {"success": True}

    except Exception as e:
        return JSONResponse(status_code=500, content={"success": False, "error": str(e)})


# ==============================
# Upload File
# ==============================
@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...), path: str = Form(""), scan: bool = Form(False)):
    """Accept a multipart upload and save into `BASE_FOLDER` under `path`.

    - `path` is a relative folder under `BASE_FOLDER` (sanitized).
    - `scan` (bool) if true and `auto_sort_ai.SCANS_FOLDER` exists, the uploaded file
      will be moved into the scans folder so the sorter can pick it up.
    """
    # Normalize and validate destination folder
    dest_folder = os.path.normpath(os.path.join(BASE_FOLDER, path))
    if not os.path.abspath(dest_folder).startswith(os.path.abspath(BASE_FOLDER)):
        return JSONResponse(status_code=403, content={"error": "Access denied"})

    os.makedirs(dest_folder, exist_ok=True)

    # Basic filename sanitization
    filename = os.path.basename(file.filename or "upload")
    name, ext = os.path.splitext(filename)
    allowed_exts = (".pdf", ".jpg", ".jpeg", ".png")
    if ext.lower() not in allowed_exts:
        return JSONResponse(status_code=400, content={"error": "File type not allowed"})

    dest_path = os.path.join(dest_folder, filename)
    # Avoid overwriting existing files
    counter = 1
    while os.path.exists(dest_path):
        dest_path = os.path.join(dest_folder, f"{name}_{counter}{ext}")
        counter += 1

    try:
        with open(dest_path, "wb") as out:
            shutil.copyfileobj(file.file, out)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

    # Optionally move uploaded file into SCANS_FOLDER for auto-sorting
    if scan:
        try:
            import auto_sort_ai
            scans = getattr(auto_sort_ai, "SCANS_FOLDER", None)
            if scans and os.path.isdir(scans):
                target = os.path.join(scans, os.path.basename(dest_path))
                # avoid clobber
                tname, text = os.path.splitext(os.path.basename(target))
                i = 1
                while os.path.exists(target):
                    target = os.path.join(scans, f"{tname}_{i}{text}")
                    i += 1
                shutil.move(dest_path, target)
                return {"success": True, "moved_to_scans": True, "filename": os.path.basename(target), "path": path}
        except Exception:
            # If integration fails, leave file where it was and continue
            pass

    return {"success": True, "filename": os.path.basename(dest_path), "path": path}

# ==============================
# Delete File
# ==============================
@app.post("/api/delete-file")
async def delete_file(request: Request):
    data = await request.json()
    path = unquote(data.get("path", ""))
    name = unquote(data.get("name", ""))

    if not name:
        return JSONResponse({"success": False, "error": "No file name provided"}, status_code=400)

    full_path = os.path.join(BASE_FOLDER, path, name)
    print(f"Deleting file at: {full_path}")

    if not os.path.exists(full_path) or not os.path.isfile(full_path):
        return JSONResponse({"success": False, "error": "File not found"}, status_code=404)

    try:
        os.remove(full_path)
        return {"success": True}
    except Exception as e:
        return JSONResponse({"success": False, "error": str(e)}, status_code=500)

# ==============================
# Change Profile Password Page
# ==============================
@app.get("/changeprofilepass.html", response_class=HTMLResponse)
async def change_pass(request: Request):
    return templates.TemplateResponse("changeprofilepass.html", {"request": request})

# ==============================
# View File
# ==============================
@app.get("/api/view-file")
def view_file(path: str):
    safe_path = unquote(path)
    abs_path = os.path.join(BASE_FOLDER, safe_path)

    if not os.path.abspath(abs_path).startswith(os.path.abspath(BASE_FOLDER)):
        raise HTTPException(status_code=403, detail="Access denied")

    if not os.path.exists(abs_path) or not os.path.isfile(abs_path):
        raise HTTPException(status_code=404, detail=f"File not found: {abs_path}")

    return FileResponse(abs_path)