# from fastapi import FastAPI
# from fastapi.responses import FileResponse
# import pymysql
# import os

# app = FastAPI()

# # Database config
# DB_HOST = "localhost"
# DB_USER = "root"
# DB_PASS = ""
# DB_NAME = "rms_db"

# def connect_db():
#     return pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)

# @app.get("/categories")
# def get_categories():
#     conn = connect_db()
#     cursor = conn.cursor()
#     cursor.execute("SELECT DISTINCT category FROM documents")
#     categories = [row[0] for row in cursor.fetchall()]
#     conn.close()
#     return {"categories": categories}

# @app.get("/files/{category}")
# def get_files(category: str):
#     conn = connect_db()
#     cursor = conn.cursor()
#     cursor.execute("SELECT id, filename FROM documents WHERE category=%s", (category,))
#     files = [{"id": row[0], "filename": row[1]} for row in cursor.fetchall()]
#     conn.close()
#     return {"files": files}

# @app.get("/file/{file_id}")
# def serve_file(file_id: int):
#     conn = connect_db()
#     cursor = conn.cursor()
#     cursor.execute("SELECT path FROM documents WHERE id=%s", (file_id,))
#     result = cursor.fetchone()
#     conn.close()
#     if result:
#         return FileResponse(result[0])
#     return {"error": "File not found"}
