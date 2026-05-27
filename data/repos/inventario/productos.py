class Producto:
    def __init__(self, id, nombre, cantidad, precio):
        self.id = id
        self.nombre = nombre
        self.cantidad = cantidad
        self.precio = precio
    
    def actualizar_cantidad(self, cantidad):
        """Actualiza la cantidad de producto en inventario"""
        self.cantidad = cantidad
        return f"Cantidad actualizada a {cantidad}"
    
    def obtener_valor_total(self):
        """Calcula el valor total del producto en inventario"""
        return self.cantidad * self.precio
    
    def __str__(self):
        return f"{self.nombre} - Cantidad: {self.cantidad} - Precio: ${self.precio}"
