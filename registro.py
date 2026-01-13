from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mysql.connector import connect, Error
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# --- Modelo de Datos ---
# Define la estructura que esperamos del formulario.
# Los nombres deben coincidir con los 'name' de los campos del HTML.
class Registro(BaseModel):
    actividades_culturales: str
    actividades_educativas: str
    horario: str
    estudiantes: str

# --- Configuración de la Aplicación ---
app = FastAPI(
    title="API de Registro de Actividades",
    description="API para registrar actividades escolares en la base de datos.",
    version="1.0.1"
)

# --- Middleware de CORS ---
# Permite que el frontend (HTML) se comunique con este backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Configuración de la Base de Datos ---
db_config = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'php' # Nombre de la base de datos
}

# --- Endpoint de la API ---
@app.post("/registrar/")
async def registrar_actividad(registro: Registro):
    """
    Endpoint para recibir los datos del formulario y guardarlos
    en la tabla 'registros' de la base de datos 'php'.
    """
    try:
        with connect(**db_config) as conn:
            if not conn.is_connected():
                raise HTTPException(status_code=500, detail="No se pudo conectar a la base de datos.")

            with conn.cursor() as cursor:
                # Consulta SQL corregida para la tabla 'registros'
                sql_query = """
                INSERT INTO registros (actividades_culturales, actividades_educativas, horario, estudiantes)
                VALUES (%s, %s, %s, %s)
                """
                # Valores tomados del modelo Pydantic
                valores = (
                    registro.actividades_culturales,
                    registro.actividades_educativas,
                    registro.horario,
                    registro.estudiantes,
                )
                
                cursor.execute(sql_query, valores)
                conn.commit()

                return {"mensaje": "Actividad registrada con éxito."}

    except Error as e:
        print(f"Error en la base de datos: {e}")
        raise HTTPException(status_code=500, detail=f"Error en la base de datos: {e}")
    except Exception as ex:
        print(f"Error inesperado: {ex}")
        raise HTTPException(status_code=500, detail=f"Ocurrió un error inesperado: {ex}")

# --- Ejecución del Servidor ---
if __name__ == "__main__":
    print("Iniciando servidor FastAPI en http://127.0.0.1:8000")
    print("El endpoint de registro está en http://127.0.0.1:8000/registrar/")
    print("Accede a la documentación de la API en http://127.0.0.1:8000/docs")
    uvicorn.run(app, host="127.0.0.1", port=8000)
