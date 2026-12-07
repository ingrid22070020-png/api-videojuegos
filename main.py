from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from typing import List

# 1. Inicialización con metadatos para la documentación OpenAPI / Swagger
app = FastAPI(
    title="API de Inventario de Videojuegos",
    description="API RESTful con operaciones CRUD, validación y manejo de errores.",
    version="1.0.0"
)

# 2. Esquemas JSON de entrada, salida y errores (Pydantic)
class MensajeError(BaseModel):
    detail: str = Field(..., example="Descripción del error")

class VideojuegoBase(BaseModel):
    titulo: str = Field(..., min_length=1, example="The Legend of Zelda")
    plataforma: str = Field(..., example="Nintendo Switch")
    precio: float = Field(..., gt=0, example=59.99)
    stock: int = Field(..., ge=0, example=15)

class Videojuego(VideojuegoBase):
    id: int

# Base de datos simulada en memoria
inventario_db: List[Videojuego] = [
    Videojuego(id=1, titulo="Elden Ring", plataforma="PC", precio=59.99, stock=10),
    Videojuego(id=2, titulo="God of War Ragnarök", plataforma="PS5", precio=69.99, stock=5)
]

# Manejador para convertir errores de datos inválidos en código 400 Bad Request
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": "Datos de entrada inválidos o incompletos"}
    )

# --- OPERACIONES CRUD ---

# READ (Todos) -> Código 200 OK
@app.get(
    "/videojuegos",
    response_model=List[Videojuego],
    status_code=status.HTTP_200_OK,
    responses={500: {"model": MensajeError}},
    tags=["Videojuegos"]
)
def obtener_videojuegos():
    return inventario_db

# READ (Uno por ID) -> Código 200 OK o 404 Not Found
@app.get(
    "/videojuegos/{juego_id}",
    response_model=Videojuego,
    status_code=status.HTTP_200_OK,
    responses={404: {"model": MensajeError}, 500: {"model": MensajeError}},
    tags=["Videojuegos"]
)
def obtener_videojuego(juego_id: int):
    for juego in inventario_db:
        if juego.id == juego_id:
            return juego
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Videojuego no encontrado")

# CREATE -> Código 201 Created o 400 Bad Request
@app.post(
    "/videojuegos",
    response_model=Videojuego,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": MensajeError}, 500: {"model": MensajeError}},
    tags=["Videojuegos"]
)
def crear_videojuego(nuevo_juego: VideojuegoBase):
    for juego in inventario_db:
        if juego.titulo.lower() == nuevo_juego.titulo.lower() and juego.plataforma.lower() == nuevo_juego.plataforma.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este videojuego ya existe en esa plataforma."
            )
    nuevo_id = max([j.id for j in inventario_db], default=0) + 1
    juego_creado = Videojuego(id=nuevo_id, **nuevo_juego.model_dump())
    inventario_db.append(juego_creado)
    return juego_creado

# UPDATE -> Código 200 OK o 404 Not Found
@app.put(
    "/videojuegos/{juego_id}",
    response_model=Videojuego,
    status_code=status.HTTP_200_OK,
    responses={400: {"model": MensajeError}, 404: {"model": MensajeError}, 500: {"model": MensajeError}},
    tags=["Videojuegos"]
)
def actualizar_videojuego(juego_id: int, datos_actualizados: VideojuegoBase):
    for index, juego in enumerate(inventario_db):
        if juego.id == juego_id:
            juego_editado = Videojuego(id=juego_id, **datos_actualizados.model_dump())
            inventario_db[index] = juego_editado
            return juego_editado
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Videojuego no encontrado para actualizar")

# DELETE -> Código 200 OK o 404 Not Found
@app.delete(
    "/videojuegos/{juego_id}",
    status_code=status.HTTP_200_OK,
    responses={404: {"model": MensajeError}, 500: {"model": MensajeError}},
    tags=["Videojuegos"]
)
def eliminar_videojuego(juego_id: int):
    for index, juego in enumerate(inventario_db):
        if juego.id == juego_id:
            inventario_db.pop(index)
            return {"mensaje": f"Videojuego con ID {juego_id} eliminado correctamente"}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Videojuego no encontrado para eliminar")

# Endpoint extra para demostrar manejo de error 500 si el profesor lo pide probar
@app.get("/simular-error", responses={500: {"model": MensajeError}}, tags=["Pruebas"])
def simular_error():
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error interno simulado del servidor")