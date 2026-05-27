from articulo import Articulo


class Carrito:
    def __init__(self):
        self.items = []
        self.cliente = ""
    
    def agregar_articulo(self, articulo, cantidad):
        """Agrega un artículo al carrito"""
        if articulo.stock >= cantidad:
            self.items.append({"articulo": articulo, "cantidad": cantidad})
            return f"{cantidad} unidades de {articulo.nombre} agregadas"
        return "Stock insuficiente"
    
    def calcular_total(self):
        """Calcula el total del carrito"""
        total = 0
        for item in self.items:
            articulo = item["articulo"]
            cantidad = item["cantidad"]
            total += articulo.obtener_precio_final() * cantidad
        return total
    
    def obtener_cantidad_items(self):
        """Retorna la cantidad de items en el carrito"""
        return sum(item["cantidad"] for item in self.items)
    
    def procesar_compra(self):
        """Procesa la compra reduciendo el stock"""
        for item in self.items:
            articulo = item["articulo"]
            cantidad = item["cantidad"]
            articulo.reducir_stock(cantidad)
        total = self.calcular_total()
        self.items = []
        return f"Compra realizada por ${total:.2f}"
