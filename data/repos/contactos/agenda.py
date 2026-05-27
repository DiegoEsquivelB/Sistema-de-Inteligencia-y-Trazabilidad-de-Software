from contacto import Contacto


class Agenda:
    def __init__(self):
        self.contactos = []
        self.contador_id = 1
    
    def agregar_contacto(self, nombre, email, telefono, empresa=""):
        """Agrega un nuevo contacto a la agenda"""
        contacto = Contacto(self.contador_id, nombre, email, telefono, empresa)
        self.contactos.append(contacto)
        self.contador_id += 1
        return f"Contacto {nombre} agregado con éxito"
    
    def buscar_por_nombre(self, nombre):
        """Busca un contacto por nombre"""
        resultados = []
        for contacto in self.contactos:
            if nombre.lower() in contacto.nombre.lower() and contacto.activo:
                resultados.append(contacto)
        return resultados
    
    def buscar_por_empresa(self, empresa):
        """Busca contactos de una empresa"""
        return [c for c in self.contactos if c.empresa.lower() == empresa.lower() and c.activo]
    
    def obtener_total_contactos(self):
        """Retorna el total de contactos activos"""
        return len([c for c in self.contactos if c.activo])
    
    def listar_todos(self):
        """Lista todos los contactos activos"""
        return [c.obtener_informacion() for c in self.contactos if c.activo]
