from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI(
    title="API de Inventario de Maquillaje",
    description="API RESTful para gestionar productos cosméticos con validación de datos y manejo de códigos de estado HTTP.",
    version="1.0.0"
)

# --- MODELOS PYDANTIC ---
class ProductoBase(BaseModel):
    nombre: str = Field(..., min_length=2, example="Labial Líquido Matte")
    marca: str = Field(..., min_length=2, example="Rare Beauty")
    categoria: str = Field(..., example="Labios")
    tono: str = Field(..., example="Ruby Red")
    precio: float = Field(..., gt=0, example=520.00)
    stock: int = Field(..., ge=0, example=25)

class Producto(ProductoBase):
    id: int

class MensajeError(BaseModel):
    detail: str

# --- BASE DE DATOS SIMULADA EN MEMORIA ---
inventario_db: List[Producto] = [
    Producto(id=1, nombre="Soft Pinch Liquid Blush", marca="Rare Beauty", categoria="Rostro", tono="Happy", precio=590.00, stock=15),
    Producto(id=2, nombre="Lash Sensational Sky High", marca="Maybelline", categoria="Ojos", tono="Very Black", precio=249.00, stock=40),
    Producto(id=3, nombre="Fenty Glow Universal Lip Luminizer", marca="Fenty Beauty", categoria="Labios", tono="Fenty Glow", precio=540.00, stock=12)
]
contador_id = 4

# --- ENDPOINTS (CRUD + CÓDIGOS HTTP) ---

@app.get(
    "/productos",
    response_model=List[Producto],
    status_code=status.HTTP_200_OK,
    summary="Obtener todos los productos de maquillaje"
)
def listar_productos():
    return inventario_db


@app.get(
    "/productos/{producto_id}",
    response_model=Producto,
    status_code=status.HTTP_200_OK,
    responses={404: {"model": MensajeError}},
    summary="Buscar un producto por su ID"
)
def obtener_producto(producto_id: int):
    for item in inventario_db:
        if item.id == producto_id:
            return item
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"El producto con ID {producto_id} no existe en el inventario."
    )


@app.post(
    "/productos",
    response_model=Producto,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": MensajeError}},
    summary="Agregar un nuevo producto de maquillaje"
)
def crear_producto(producto: ProductoBase):
    global contador_id
    # Validación extra (400 Bad Request) si se intenta registrar un producto duplicado (mismo nombre, marca y tono)
    for item in inventario_db:
        if (
            item.nombre.lower() == producto.nombre.lower()
            and item.marca.lower() == producto.marca.lower()
            and item.tono.lower() == producto.tono.lower()
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este producto con la misma marca y tono ya está registrado."
            )

    nuevo_producto = Producto(id=contador_id, **producto.dict())
    inventario_db.append(nuevo_producto)
    contador_id += 1
    return nuevo_producto


@app.put(
    "/productos/{producto_id}",
    response_model=Producto,
    status_code=status.HTTP_200_OK,
    responses={404: {"model": MensajeError}},
    summary="Actualizar datos o stock de un producto"
)
def actualizar_producto(producto_id: int, producto_actualizado: ProductoBase):
    for index, item in enumerate(inventario_db):
        if item.id == producto_id:
            actualizado = Producto(id=producto_id, **producto_actualizado.dict())
            inventario_db[index] = actualizado
            return actualizado
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Producto no encontrado para actualizar."
    )


@app.delete(
    "/productos/{producto_id}",
    status_code=status.HTTP_200_OK,
    responses={404: {"model": MensajeError}},
    summary="Eliminar un producto del inventario"
)
def eliminar_producto(producto_id: int):
    for index, item in enumerate(inventario_db):
        if item.id == producto_id:
            inventario_db.pop(index)
            return {"mensaje": f"Producto '{item.nombre}' eliminado correctamente."}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Producto no encontrado para eliminar."
    )


@app.get(
    "/simular-error",
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    responses={500: {"model": MensajeError}},
    summary="Simular un fallo interno del servidor (Código 500)"
)
def simular_error():
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Error interno del servidor al procesar el inventario de cosméticos."}
    )