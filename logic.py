from models import Materia
from collections import defaultdict
import math 

# --- FUNCIÓN DE CONVERSIÓN DE HORAS ---
def convertir_horas_a_formato_hm(horas_decimales: float) -> str:
    """Convierte un valor decimal de horas (e.g., 2.5) a un string Hh Mmin (e.g., '2h 30min')."""
    if horas_decimales < 0:
        return "0min"
    
    horas_enteras = int(horas_decimales)
    minutos_decimales = horas_decimales - horas_enteras
    minutos = round(minutos_decimales * 60)
    
    if minutos == 60:
        horas_enteras += 1
        minutos = 0
    
    if horas_enteras == 0:
        return f"{minutos}min"
    elif minutos == 0:
        return f"{horas_enteras}h"
    else:
        return f"{horas_enteras}h {minutos}min"


class IAStudyAgent:
    def __init__(self):
        self.historial = {} 
        self.dias_opciones = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        # NUEVA CONSTANTE: Máximo de horas de estudio recomendadas por día para una sola materia.
        self.MAX_HORAS_DIA_MATERIA = 2.5 

    def percibir_datos(self, materias, tiempo_total, dia_semana_actual):
        self.materias = materias
        self.tiempo_total = tiempo_total
        self.dia_semana_actual = dia_semana_actual 

    def razonar(self):
        dias_mapa = {dia: i + 1 for i, dia in enumerate(self.dias_opciones)}
        
        dia_idx = dias_mapa.get(self.dia_semana_actual, 1)
        self.dias_restantes = 7 - dia_idx + 1
        dias_futuros = self.dias_opciones[dia_idx - 1:]

        # Factor temporal: Aumenta la urgencia si la semana está avanzada
        factor_temporal = 1 + ((7 - self.dias_restantes) * 0.1) 

        # 1. Cálculo del Score Base y Ajuste Total de Horas
        for m in self.materias:
            progreso = self.historial.get(m.nombre, 0)
            m.ajuste = 1.0 + (0.2 * (1 - progreso)) 
            
            score_base = m.prioridad * m.dificultad
            m.score = score_base * m.ajuste * factor_temporal 

        total_score = sum(m.score for m in self.materias)
        if total_score == 0:
            total_score = 1e-6 

        # Asignación de Horas Totales
        for m in self.materias:
            proporcion = m.score / total_score
            m.horas_asignadas = round(proporcion * self.tiempo_total, 2)
            m.horas_restantes_distribuir = m.horas_asignadas

        # 2. Distribución de horas por día 
        
        materias_ordenadas = sorted(self.materias, key=lambda x: x.dificultad, reverse=True)

        for m in materias_ordenadas:
            m.plan_semanal = defaultdict(float) 
            
      
            # Cálculo de días en base a Prioridad/Dificultad (Regla original)
            dias_por_pd = max(1, (m.prioridad + m.dificultad) // 3) 
            
            # Cálculo de días en base a la Carga Horaria 
            # math.ceil para asegurar que las horas totales se cubran completamente
            min_dias_requeridos = math.ceil(m.horas_asignadas / self.MAX_HORAS_DIA_MATERIA)
            
            # El número final de días a usar es el MAYOR de los dos, limitado a los días restantes.
            num_dias = min(max(dias_por_pd, min_dias_requeridos), self.dias_restantes)
            
            

            # Priorización de días (manteniendo la regla de Dificultad/Prioridad al inicio de la semana)
            dias_importantes = ['Lunes', 'Martes', 'Miércoles']
            dias_futuros_priorizados = [d for d in dias_futuros if d in dias_importantes]
            dias_futuros_resto = [d for d in dias_futuros if d not in dias_importantes]
            
            dias_asignados = (dias_futuros_priorizados + dias_futuros_resto)[:num_dias] 
            
            if dias_asignados:
                # Distribuir equitativamente las horas totales entre los días seleccionados
                horas_por_dia = m.horas_restantes_distribuir / len(dias_asignados)
                
                for dia in dias_asignados:
                    m.plan_semanal[dia] = round(horas_por_dia, 2)
            
            m.justificacion = self._generar_justificacion(m, factor_temporal)

        self.materias.sort(key=lambda x: x.score, reverse=True)

    def _generar_justificacion(self, m, factor_temporal):
        # Generar el string de horario diario
        horario_str = ", ".join([
            f"{dia}: {convertir_horas_a_formato_hm(horas)}"
            for dia, horas in m.plan_semanal.items() if horas > 0
        ])
        
        horas_formateadas_total = convertir_horas_a_formato_hm(m.horas_asignadas)
        prioridad_desc = "ALTA" if m.prioridad >= 4 else "MEDIA" if m.prioridad >= 2 else "BAJA"
        dificultad_desc = "ALTA" if m.dificultad >= 4 else "MEDIA" if m.dificultad >= 2 else "BAJA"
        
        num_dias = len(m.plan_semanal)
        if num_dias == 0:
            distribucion_str = "No se asignó tiempo."
        else:
            distribucion_str = f"Esto requiere {num_dias} día(s) para mantener una carga manejable (máximo {convertir_horas_a_formato_hm(self.MAX_HORAS_DIA_MATERIA)} por sesión)."
            
        return (
            f"Asignamos **{horas_formateadas_total}** ({horario_str}). Razón: Prioridad: {prioridad_desc} ({m.prioridad}), Dificultad: {dificultad_desc} ({m.dificultad}). {distribucion_str} "
            f"El **Score** final fue de **{m.score:.2f}**."
        )

    def actuar(self):
        return self.materias

    def aprender(self, resultados_usuario):
        for nombre, rendimiento in resultados_usuario.items():
            self.historial[nombre] = rendimiento


def calcular_plan_estudio(materias, tiempo_total, dia_semana_actual):
    """Función de conveniencia para ejecutar el ciclo completo del agente."""
    agente = IAStudyAgent()
    agente.percibir_datos(materias, tiempo_total, dia_semana_actual)
    agente.razonar()
    return agente.actuar()