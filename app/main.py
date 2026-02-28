from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
from typing import List
from datetime import datetime

app = FastAPI()


class Usuario(BaseModel):
    nombre: str
    correo: EmailStr

class Libro(BaseModel):
    id: int
    titulo: str = Field(..., min_length=2, max_length=100)
    anio: int = Field(..., gt=1450, le=datetime.now().year)
    paginas: int = Field(..., gt=1)
    estado: str = "disponible"

class Prestamo(BaseModel):
    libro_id: int
    usuario: Usuario


libros_db = [
    Libro(id=1, titulo="Rayuela", anio=1963, paginas=600, estado="disponible"),
    Libro(id=2, titulo="Cien años de soledad", anio=1967, paginas=471, estado="disponible"),
    Libro(id=3, titulo="El llano en llamas", anio=1953, paginas=150, estado="prestado")
]

prestamos_db = []



@app.get("/libros", response_model=List[Libro])
async def listar_libros():
    return libros_db

@app.post("/libros", status_code=status.HTTP_201_CREATED)
async def registrar_libro(libro: Libro):
   
    if any(l.id == libro.id for l in libros_db):
        raise HTTPException(status_code=400, detail="El ID ya existe")
    libros_db.append(libro)
    return libro

@app.post("/prestamos", status_code=status.HTTP_201_CREATED)
async def registrar_prestamo(prestamo: Prestamo):
    libro = next((l for l in libros_db if l.id == prestamo.libro_id), None)
    
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    if libro.estado == "prestado":
        raise HTTPException(status_code=409, detail="El libro ya está prestado")
    
    libro.estado = "prestado"
    prestamos_db.append(prestamo)
    return prestamo

@app.put("/libros/devolver/{libro_id}")
async def devolver_libro(libro_id: int):
    libro = next((l for l in libros_db if l.id == libro_id), None)
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    

    if not any(p.libro_id == libro_id for p in prestamos_db):
        raise HTTPException(status_code=409, detail="No hay registro de este préstamo")
    
    libro.estado = "disponible"
    return {"message": "Libro devuelto"}