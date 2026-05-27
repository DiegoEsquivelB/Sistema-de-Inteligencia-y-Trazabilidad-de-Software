class Contacto:
    def __init__(self, id, nombre, email, telefono, empresa=""):
        self.id = id
        self.nombre = nombre
        self.email = email
        self.telefono = telefono
        self.empresa = empresa
        self.activo = True
    
    def actualizar_email(self, nuevo_email):
        """Actualiza el email del contacto"""
        self.email = nuevo_email
        return f"Email actualizado a {nuevo_email}"
    
    def actualizar_telefono(self, nuevo_telefono):
        """Actualiza el teléfono del contacto"""
        self.telefono = nuevo_telefono
        return f"Teléfono actualizado a {nuevo_telefono}"
    
    def desactivar(self):
        """Desactiva el contacto"""
        self.activo = False
        return f"Contacto {self.nombre} desactivado"
    
    def obtener_informacion(self):
        """Retorna la información del contacto"""
        estado = "Activo" if self.activo else "Inactivo"
        return f"{self.nombre} - {self.email} - {self.telefono} - {self.empresa} - {estado}"
