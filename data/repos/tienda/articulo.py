class Articulo:
    def __init__(self, codigo, nombre, precio, stock, categoria):
        self.codigo = codigo
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.categoria = categoria
        self.descuento = 0
    
    def aplicar_descuento(self, porcentaje):
        """Aplica un descuento al artículo"""
        self.descuento = porcentaje
        return f"Descuento de {porcentaje}% aplicado"
    
    def obtener_precio_final(self):
        """Calcula el precio final con descuento"""
        return self.precio * (1 - self.descuento / 100)
    
    def reducir_stock(self, cantidad):
        """Reduce el stock del artículo"""
        if cantidad <= self.stock:
            self.stock -= cantidad
            return f"Stock reducido en {cantidad} unidades"
        return "Stock insuficiente"
    
    def obtener_info(self):
        """Retorna la información del artículo"""
        precio_final = self.obtener_precio_final()
        return f"{self.nombre} - ${precio_final} - Stock: {self.stock} - {self.categoria}"
