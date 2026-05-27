from tareas import Tarea


class GestorTareas:
    def __init__(self):
        self.tareas = []
        self.contador_id = 1
    
    def crear_tarea(self, titulo, descripcion, prioridad="media"):
        """Crea una nueva tarea"""
        tarea = Tarea(self.contador_id, titulo, descripcion, prioridad)
        self.tareas.append(tarea)
        self.contador_id += 1
        return f"Tarea creada con ID {tarea.id}"
    
    def obtener_tarea(self, id):
        """Obtiene una tarea por ID"""
        for tarea in self.tareas:
            if tarea.id == id:
                return tarea
        return None
    
    def listar_pendientes(self):
        """Lista todas las tareas pendientes"""
        return [t.obtener_estado() for t in self.tareas if not t.completada]
    
    def listar_completadas(self):
        """Lista todas las tareas completadas"""
        return [t.obtener_estado() for t in self.tareas if t.completada]
    
    def obtener_progreso(self):
        """Calcula el porcentaje de tareas completadas"""
        if not self.tareas:
            return 0
        completadas = sum(1 for t in self.tareas if t.completada)
        return (completadas / len(self.tareas)) * 100
