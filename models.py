from collections import defaultdict

class Materia:
    def __init__(self, nombre: str, prioridad: int, dificultad: int):
        self.nombre = nombre
        self.prioridad = prioridad
        self.dificultad = dificultad
        
        # Atributos calculados por el agente
        self.score = 0
        self.horas_asignadas = 0
        self.ajuste = 1.0
        
        # NUEVO: Almacena la distribución por día (e.g., {'Lunes': 1.5, 'Miércoles': 2.0})
        self.plan_semanal = defaultdict(float) 
        self.horas_restantes_distribuir = 0 
        
        self.justificacion = ""

    def calcular_score(self):
        """Calcula la puntuación de la materia según prioridad y dificultad."""
        self.score = self.prioridad * self.dificultad
        return self.score