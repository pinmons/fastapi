from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

nombreinge = "inge kiwi"
app = FastAPI()

productos = [
    {"codigo": 1, "nombre": "Esfero",   "valor": 3500, "existencias": 15},
    {"codigo": 2, "nombre": "Lapiz",    "valor": 1000, "existencias": 20},
    {"codigo": 3, "nombre": "Borrador", "valor": 500,  "existencias": 30},
]

class Producto(BaseModel):
    nombre: str
    valor: float
    existencias: int

def get_siguiente_codigo():
    if not productos:
        return 1
    return max(p["codigo"] for p in productos) + 1

@app.get("/")
def mensaje():
    return "Bienvenido al himalaya xdxdxdxd"

@app.get("/uno/")
def mensaje3(edad: int, nombre: str):
    return f"Inge {nombre} su edad es {edad}"

@app.get("/productos")
def listProductos():
    return productos

# ✅ V1: código mayor a cero | V2: mensaje si no existe
@app.get("/productos/{code}")
def searchProductos(code: int):
    if code <= 0:
        raise HTTPException(status_code=400, detail="El código debe ser mayor a cero")
    for product in productos:
        if product["codigo"] == code:
            return product
    raise HTTPException(status_code=404, detail=f"No existe producto con código {code}")

@app.get("/productos/buscar/")
def searchProductos2(nom: str):
    for product in productos:
        if product["nombre"] == nom:
            return product
    raise HTTPException(status_code=404, detail=f"No existe producto con nombre '{nom}'")

# ✅ V3: código consecutivo automático | V4: valor y existencias > 0
@app.post("/productos")
def crearProducto(producto: Producto):
    if producto.valor <= 0:
        raise HTTPException(status_code=400, detail="El valor debe ser mayor a cero")
    if producto.existencias <= 0:
        raise HTTPException(status_code=400, detail="Las existencias deben ser mayores a cero")

    nuevo_codigo = get_siguiente_codigo()
    nuevo = {
        "codigo": nuevo_codigo,
        "nombre": producto.nombre,
        "valor": producto.valor,
        "existencias": producto.existencias
    }
    productos.append(nuevo)
    return {
        "mensaje": f"Producto creado con código {nuevo_codigo}",
        "producto_creado": nuevo,
        "productos": productos
    }

# ✅ V5: error si no existe | V6: valor y existencias > 0 | V7: antes y después
@app.put("/producto/{code}")
def actualizarProducto(code: int, producto: Producto):
    if producto.valor <= 0:
        raise HTTPException(status_code=400, detail="El valor debe ser mayor a cero")
    if producto.existencias <= 0:
        raise HTTPException(status_code=400, detail="Las existencias deben ser mayores a cero")

    for prod in productos:
        if prod["codigo"] == code:
            antes = prod.copy()
            prod["nombre"] = producto.nombre
            prod["valor"] = producto.valor
            prod["existencias"] = producto.existencias
            despues = prod.copy()
            return {
                "mensaje": "Producto actualizado",
                "antes": antes,
                "despues": despues,
                "productos": productos
            }

    raise HTTPException(status_code=404, detail=f"No existe producto con código {code}")

# ✅ V8: error si no existe | muestra el producto eliminado
@app.delete("/producto/{code}")
def deleteProducto(code: int):
    for prod in productos:
        if prod["codigo"] == code:
            eliminado = prod.copy()
            productos.remove(prod)
            return {
                "mensaje": "Producto eliminado correctamente",
                "producto_eliminado": eliminado,
                "productos": productos
            }

    raise HTTPException(status_code=404, detail=f"No existe producto con código {code}")
