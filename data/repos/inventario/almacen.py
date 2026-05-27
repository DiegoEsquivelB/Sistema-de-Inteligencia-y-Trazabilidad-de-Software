from productos import Producto


class Almacen:
    def __init__(self, nombre):
        self.nombre = nombre
        self.productos = []
    
    def agregar_producto(self, producto):
        """Agrega un producto al almacén"""
        self.productos.append(producto)
        return f"Producto {producto.nombre} agregado"
    
    def buscar_producto(self, nombre):
        """Busca un producto por nombre"""
        for producto in self.productos:
            if producto.nombre.lower() == nombre.lower():
                return producto
        return None
    
    def obtener_valor_inventario(self):
        """Calcula el valor total del inventario"""
        return sum(p.obtener_valor_total() for p in self.productos)
    
    def listar_productos(self):
        """Lista todos los productos del almacén"""
        return [str(p) for p in self.productos]
