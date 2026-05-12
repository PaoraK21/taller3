from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pyodbc
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="CRUD de Estudiantes con Azure SQL")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",  # Para el frontend local
        "http://127.0.0.1:5500",  # También en caso de localhost
        "https://frontestudiantespaola123.z13.web.core.windows.net"  # Para el frontend desplegado en Azure (si aplica)
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Estudiante(BaseModel):
    nombre: str
    carrera: str


def get_connection():
    server = os.getenv("DB_SERVER")
    database = os.getenv("DB_NAME")
    username = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")

    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={username};"
        f"PWD={password};"
        "Encrypt=yes;"
        "TrustServerCertificate=no;"
        "Connection Timeout=30;"
    )

    return pyodbc.connect(connection_string)


@app.get("/")
def home():
    return {
        "message": "API CRUD de Estudiantes funcionando correctamente"
    }


@app.get("/estudiantes")
def obtener_estudiantes():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, nombre, carrera FROM Estudiantes")
    rows = cursor.fetchall()

    estudiantes = []

    for row in rows:
        estudiantes.append({
            "id": row.id,
            "nombre": row.nombre,
            "carrera": row.carrera
        })

    conn.close()
    return estudiantes


@app.get("/estudiantes/{estudiante_id}")
def obtener_estudiante(estudiante_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, nombre, carrera FROM Estudiantes WHERE id = ?",
        estudiante_id
    )

    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")

    return {
        "id": row.id,
        "nombre": row.nombre,
        "carrera": row.carrera
    }


@app.post("/estudiantes")
def crear_estudiante(estudiante: Estudiante):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO Estudiantes (nombre, carrera)
        VALUES (?, ?)
        """,
        estudiante.nombre,
        estudiante.carrera
    )

    conn.commit()
    conn.close()

    return {
        "message": "Estudiante creado correctamente"
    }


@app.put("/estudiantes/{estudiante_id}")
def actualizar_estudiante(estudiante_id: int, estudiante: Estudiante):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE Estudiantes
        SET nombre = ?, carrera = ?
        WHERE id = ?
        """,
        estudiante.nombre,
        estudiante.carrera,
        estudiante_id
    )

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")

    conn.commit()
    conn.close()

    return {
        "message": "Estudiante actualizado correctamente"
    }


@app.delete("/estudiantes/{estudiante_id}")
def eliminar_estudiante(estudiante_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM Estudiantes WHERE id = ?",
        estudiante_id
    )

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")

    conn.commit()
    conn.close()

    return {
        "message": "Estudiante eliminado correctamente"
    }