from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import openpyxl
import os

nombreinge = "inge kiwi"
app = FastAPI()

ARCHIVO = "productos.xlsx"

def inicializar_excel():
    if not os.path.exists(ARCHIVO):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Productos"
        ws.append(["codigo", "nombre", "valor", "existencias"])
        # Datos iniciales
        ws.append([1, "Esfero",   3500, 15])
        ws.append([2, "Lapiz",    1000, 20])
        ws.append([3, "Borrador", 500,  30])
        wb.save(ARCHIVO)

def leer_productos():
    wb = openpyxl.load_workbook(ARCHIVO)
    ws = wb.active
    productos = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is not None:
            productos.append({
                "codigo":      row[0],
                "nombre":      row[1],
                "valor":       row[2],
                "existencias": row[3]
            })
    return productos

def guardar_productos(productos):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Productos"
    ws.append(["codigo", "nombre", "valor", "existencias"])
    for p in productos:
        ws.append([p["codigo"], p["nombre"], p["valor"], p["existencias"]])
    wb.save(ARCHIVO)

def get_siguiente_codigo():
    productos = leer_productos()
    if not productos:
        return 1
    return max(p["codigo"] for p in productos) + 1

inicializar_excel()

class Producto(BaseModel):
    nombre: str
    valor: float
    existencias: int

@app.get("/")
def mensaje():
    return "Bienvenido al himalaya xdxdxdxd"

@app.get("/uno/")
def mensaje3(edad: int, nombre: str):
    return f"Inge {nombre} su edad es {edad}"

@app.get("/productos")
def listProductos():
    return leer_productos()

@app.get("/productos/{code}")
def searchProductos(code: int):
    if code <= 0:
        raise HTTPException(status_code=400, detail="El código debe ser mayor a cero")
    for product in leer_productos():
        if product["codigo"] == code:
            return product
    raise HTTPException(status_code=404, detail=f"No existe producto con código {code}")

@app.get("/productos/buscar/")
def searchProductos2(nom: str):
    for product in leer_productos():
        if product["nombre"] == nom:
            return product
    raise HTTPException(status_code=404, detail=f"No existe producto con nombre '{nom}'")

@app.post("/productos")
def crearProducto(producto: Producto):
    if producto.valor <= 0:
        raise HTTPException(status_code=400, detail="El valor debe ser mayor a cero")
    if producto.existencias <= 0:
        raise HTTPException(status_code=400, detail="Las existencias deben ser mayores a cero")

    nuevo_codigo = get_siguiente_codigo()
    nuevo = {
        "codigo":      nuevo_codigo,
        "nombre":      producto.nombre,
        "valor":       producto.valor,
        "existencias": producto.existencias
    }
    productos = leer_productos()
    productos.append(nuevo)
    guardar_productos(productos)

    return {
        "mensaje": f"Producto creado con código {nuevo_codigo}",
        "producto_creado": nuevo,
        "productos": leer_productos()
    }

@app.put("/producto/{code}")
def actualizarProducto(code: int, producto: Producto):
    if producto.valor <= 0:
        raise HTTPException(status_code=400, detail="El valor debe ser mayor a cero")
    if producto.existencias <= 0:
        raise HTTPException(status_code=400, detail="Las existencias deben ser mayores a cero")

    productos = leer_productos()
    for prod in productos:
        if prod["codigo"] == code:
            antes = prod.copy()
            prod["nombre"]      = producto.nombre
            prod["valor"]       = producto.valor
            prod["existencias"] = producto.existencias
            despues = prod.copy()
            guardar_productos(productos)
            return {
                "mensaje": "Producto actualizado",
                "antes":    antes,
                "despues":  despues,
                "productos": leer_productos()
            }

    raise HTTPException(status_code=404, detail=f"No existe producto con código {code}")

@app.delete("/producto/{code}")
def deleteProducto(code: int):
    productos = leer_productos()
    for prod in productos:
        if prod["codigo"] == code:
            eliminado = prod.copy()
            productos.remove(prod)
            guardar_productos(productos)
            return {
                "mensaje": "Producto eliminado correctamente",
                "producto_eliminado": eliminado,
                "productos": leer_productos()
            }

    raise HTTPException(status_code=404, detail=f"No existe producto con código {code}")
