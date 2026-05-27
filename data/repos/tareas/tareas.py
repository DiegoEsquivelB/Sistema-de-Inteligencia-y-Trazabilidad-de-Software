from datetime import datetime


class Tarea:
    def __init__(self, id, titulo, descripcion, prioridad="media"):
        self.id = id
        self.titulo = titulo
        self.descripcion = descripcion
        self.prioridad = prioridad
        self.completada = False
        self.fecha_creacion = datetime.now()
    
    def marcar_completada(self):
        """Marca la tarea como completada"""
        self.completada = True
        return f"Tarea '{self.titulo}' completada"
    
    def cambiar_prioridad(self, nueva_prioridad):
        """Cambia la prioridad de la tarea"""
        self.prioridad = nueva_prioridad
        return f"Prioridad cambiada a {nueva_prioridad}"
    
    def obtener_estado(self):
        """Retorna el estado actual de la tarea"""
        estado = "Completada" if self.completada else "Pendiente"
        return f"{self.titulo} - {estado} - Prioridad: {self.prioridad}"
