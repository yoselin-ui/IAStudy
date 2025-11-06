import tkinter as tk
from tkinter import ttk, messagebox
from logic import calcular_plan_estudio, convertir_horas_a_formato_hm
from models import Materia 
from collections import defaultdict 

#   DISEÑO DE INTERFAZ GRÁFICA CON TKINTER
COLOR_BACKGROUND = '#F5F5F5'  
COLOR_ACCENT = '#6A0DAD'    
COLOR_TEXT_DARK = '#333333'  
COLOR_LISTBOX_BG = '#FFFFFF' 
FONT_DEFAULT = 'Segoe UI'    
FONT_BOLD = (FONT_DEFAULT, 10, 'bold')


class IAStudyInterface(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🧠 IAStudy - Agente Planificador SEMANAL de Estudios")
        self.geometry("1100x650") 
        self.materias: list[Materia] = []
        # Aplicamos estilos ANTES de construir la UI
        self._setup_styles() 
        self._build_ui()
    
    def _setup_styles(self):
        """Configura los estilos de la ventana, Treeview y botones."""
        
        style = ttk.Style(self)
        self.configure(background=COLOR_BACKGROUND)
        
        
        try:
             style.theme_use('clam')
        except:
             pass 

        # Estilos generales y para LabelFrame
        style.configure('.', font=(FONT_DEFAULT, 10), background=COLOR_BACKGROUND, foreground=COLOR_TEXT_DARK)
        style.configure('TLabelFrame', foreground=COLOR_ACCENT, font=FONT_BOLD, background=COLOR_BACKGROUND)

        # 1. Estilos de Botones
        style.configure('Accent.TButton',
                        font=(FONT_DEFAULT, 10, 'bold'),
                        foreground='white',
                        background=COLOR_ACCENT,
                        borderwidth=0,
                        relief='flat',
                        padding=(10, 5))
        style.map('Accent.TButton',
                  background=[('active', '#8A2BE2')]) 

        style.configure('Light.TButton', 
                        font=(FONT_DEFAULT, 10),
                        foreground=COLOR_TEXT_DARK,
                        background='#EAEAEA',
                        relief='flat')
        style.map('Light.TButton',
                  background=[('active', '#DDDDDD')])

        # 2. Estilos de la Tabla
        style.configure("Treeview.Heading", 
                        font=(FONT_DEFAULT, 10, 'bold'), 
                        foreground='white',
                        background=COLOR_ACCENT, 
                        relief='flat') 
        style.configure("Treeview", 
                        rowheight=25, 
                        font=(FONT_DEFAULT, 9), 
                        background=COLOR_LISTBOX_BG)

        # 3. Tags de color para filas (Urgencia) - Aplicadas en _apply_tree_tags
        pass

    def _apply_tree_tags(self):
        """Aplica los tags de color una vez que self.tree existe."""
        self.tree.tag_configure('rojo', background='#FFDEDE')  # Rojo suave/pastel
        self.tree.tag_configure('amarillo', background='#FFFFAA') # Amarillo suave
        self.tree.tag_configure('verde', background='#E0FFD9') # Verde suave


    def _build_ui(self):
      
        main_frame = ttk.Frame(self, padding="15 15 15 15")
        main_frame.pack(fill=tk.BOTH, expand=True)

    
        entrada_frame = ttk.LabelFrame(main_frame, text="1. Observar (Datos de Planificación)", padding="15")
        entrada_frame.grid(row=0, column=0, padx=15, pady=0, sticky="n")

        # Día de la Semana Actual
        row_dia = ttk.Frame(entrada_frame)
        row_dia.pack(fill=tk.X, pady=4)
        ttk.Label(row_dia, text="Día actual:", font=(FONT_DEFAULT, 9)).pack(side=tk.LEFT, padx=5)
        
        self.dias_opciones = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        self.var_dia = tk.StringVar(value=self.dias_opciones[0]) 
        
        self.spin_dia = ttk.Spinbox(row_dia, values=self.dias_opciones, textvariable=self.var_dia, state='readonly', width=10)
        self.spin_dia.pack(side=tk.RIGHT, padx=5)

        # Tiempo Total Disponible (SEMANAL)
        row_time = ttk.Frame(entrada_frame)
        row_time.pack(fill=tk.X, pady=10)
        ttk.Label(row_time, text="Tiempo Disp. (Horas Semanales):", font=(FONT_DEFAULT, 9)).pack(side=tk.LEFT, padx=5)
  
        self.entry_tiempo = ttk.Entry(row_time, width=8)
        self.entry_tiempo.pack(side=tk.RIGHT, padx=5)
        
        # --- Entradas de Materia ---
        ttk.Separator(entrada_frame, orient='horizontal').pack(fill='x', pady=15) # Aumentar padding
        
        ttk.Label(entrada_frame, text="Nombre de la Materia:", font=(FONT_DEFAULT, 9)).pack(anchor=tk.W)
       
        self.entry_nombre = ttk.Entry(entrada_frame, width=30)
        self.entry_nombre.pack(pady=5, padx=5)

        # Prioridad (1-5)
        row_prio = ttk.Frame(entrada_frame)
        row_prio.pack(fill=tk.X, pady=4)
        ttk.Label(row_prio, text="Prioridad (1-5):", font=(FONT_DEFAULT, 9)).pack(side=tk.LEFT, padx=5)
        
        self.spin_prio = tk.Spinbox(row_prio, from_=1, to=5, width=5)
        self.spin_prio.pack(side=tk.RIGHT, padx=5)

        # Dificultad (1-5)
        row_diff = ttk.Frame(entrada_frame)
        row_diff.pack(fill=tk.X, pady=4)
        ttk.Label(row_diff, text="Dificultad (1-5):", font=(FONT_DEFAULT, 9)).pack(side=tk.LEFT, padx=5)
    
        self.spin_diff = tk.Spinbox(row_diff, from_=1, to=5, width=5)
        self.spin_diff.pack(side=tk.RIGHT, padx=5)

        # Botones de Acción de Entrada 
        ttk.Button(entrada_frame, text="➕ Añadir Materia", command=self.add_materia, style='Light.TButton').pack(fill=tk.X, pady=(10, 2))
        ttk.Button(entrada_frame, text="🗑️ Eliminar Seleccionada", command=self.remove_selected, style='Light.TButton').pack(fill=tk.X, pady=2)
        
        # Lista de Materias Agregadas
        ttk.Label(entrada_frame, text="Materias a Planificar:", font=FONT_BOLD).pack(anchor=tk.W, pady=(15, 5)) 
        self.listbox = tk.Listbox(entrada_frame, height=6, width=40, relief=tk.FLAT, borderwidth=1, highlightthickness=0, bg=COLOR_LISTBOX_BG)
        self.listbox.pack(pady=5)
        
        # Botón principal (RAZONAR) 
        ttk.Button(entrada_frame, text="▶️ RAZONAR y Generar Plan", command=self.calcular_plan, 
        style='Accent.TButton').pack(fill=tk.X, pady=15)
        
        # SALIDAS
        salida_frame = ttk.LabelFrame(main_frame, text="2. Actuar (Salidas del Agente)", padding="15")
        salida_frame.grid(row=0, column=1, padx=15, pady=0, sticky="nsew")
        main_frame.grid_columnconfigure(1, weight=1)

        # Usar la nueva fuente
        ttk.Label(salida_frame, text="Plan de Estudio SEMANAL y Desglose Diario:", font=FONT_BOLD).pack(anchor=tk.W)

        # Tabla con columna de Horario Diario
        cols = ("Materia", "Prioridad", "Dificultad", "Score", "Horas Totales", "Horario Sugerido")
        # Usar el estilo Treeview configurado en _setup_styles
        self.tree = ttk.Treeview(salida_frame, columns=cols, show="headings", height=10, style="Treeview")
        
        # Aumentar ancho de Horario Sugerido
        col_widths = {"Materia": 120, "Prioridad": 70, "Dificultad": 70, "Score": 70, "Horas Totales": 90, "Horario Sugerido": 250}
        
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=col_widths.get(c, 100), anchor=tk.CENTER)
            
        self.tree.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Aplicar tags de color después de crear el Treeview
        self._apply_tree_tags()
        
        # Área de texto para la Justificación Completa
        ttk.Label(salida_frame, text="📝 Justificación Detallada y Orden Sugerido:", font=FONT_BOLD).pack(anchor=tk.W, pady=(10, 5))
        # Mejorar Text con fondo blanco y estilo plano
        self.text_explicacion = tk.Text(salida_frame, height=12, width=50, relief=tk.FLAT, borderwidth=1, highlightthickness=0, bg=COLOR_LISTBOX_BG)
        self.text_explicacion.pack(fill=tk.X)

    # MÉTODO DE MANEJO DE CAMBIOS 

    def add_materia(self):
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            messagebox.showwarning("Atención", "Ingrese el nombre de la materia.")
            return
        
        try:
            p = int(self.spin_prio.get())
            d = int(self.spin_diff.get())
            if not (1 <= p <= 5 and 1 <= d <= 5):
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Prioridad y Dificultad deben ser números enteros entre 1 y 5.")
            return

        m = Materia(nombre, p, d)
        self.materias.append(m)
        self.listbox.insert(tk.END, f"{m.nombre} (P:{p}, D:{d})")
        self.entry_nombre.delete(0, tk.END)

    def remove_selected(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        del self.materias[idx]
        self.listbox.delete(idx)


    def calcular_plan(self):
        if not self.materias:
            messagebox.showwarning("Atención", "Agregue al menos una materia.")
            return

        # Validación de campo vacío y valor numérico
        tiempo_str = self.entry_tiempo.get().strip()
        if not tiempo_str:
            messagebox.showwarning("Atención", "Debe de ingresar horas disponibles.")
            return

        try:
            tiempo = float(tiempo_str)
            if tiempo <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Ingrese un número válido y positivo de horas disponibles.")
            return
        
        dia_actual = self.var_dia.get() 
        
        # RAZONAR y ACTUAR 
        plan_resultante = calcular_plan_estudio(self.materias, tiempo, dia_actual)
        
        self.mostrar_resultados(plan_resultante)
        messagebox.showinfo("Listo", "Plan calculado con éxito.")

    def mostrar_resultados(self, plan):
        # 1. Limpiar áreas de salida
        for i in self.tree.get_children():
            self.tree.delete(i)
        self.text_explicacion.delete(1.0, tk.END)

        orden_sugerido = []
        
        # Obtener rango de scores para la coloración
        scores = [m.score for m in plan]
        min_score = min(scores) if scores else 0
        max_score = max(scores) if scores else 0
        score_range = max_score - min_score

        self.text_explicacion.insert(tk.END, "--- ANÁLISIS DETALLADO DEL AGENTE IAStudy ---\n\n")

        # 2. Llenar la tabla, aplicar color y generar justificación
        for i, m in enumerate(plan):
            horas_formateadas_total = convertir_horas_a_formato_hm(m.horas_asignadas)
            
            # Generar el string del Horario Sugerido para la tabla
            horario_sugerido_str = ", ".join([
                f"{dia}: {convertir_horas_a_formato_hm(horas)}"
                for dia, horas in m.plan_semanal.items() if horas > 0
            ])
            
            # Determinar el tag de color basado en el Score (Urgencia)
            tag = ''
            if score_range > 0:
                normalized_score = (m.score - min_score) / score_range
                if normalized_score >= 0.7:
                    tag = 'rojo' # Urgente (Score muy alto)
                elif normalized_score >= 0.3:
                    tag = 'amarillo' # Medio
                else:
                    tag = 'verde' # Bajo (Score bajo)

            # Llenar la fila de la tabla con el Horario Sugerido y el tag de color
            self.tree.insert("", tk.END, values=(
                m.nombre, m.prioridad, m.dificultad, f"{m.score:.2f}", 
                horas_formateadas_total, horario_sugerido_str 
            ), tags=(tag,))
            
            # Generar el listado del Orden Sugerido
            orden_sugerido.append(f"{i+1}. {m.nombre} ({horas_formateadas_total})")
            
            # Imprimir la JUSTIFICACIÓN DETALLADA GENERADA por el Agente
            self.text_explicacion.insert(tk.END, f"[{i+1}] {m.nombre} (Urgencia: {tag.upper() or 'N/A'}):\n")
            self.text_explicacion.insert(tk.END, f"{m.justificacion}\n\n")


        # 3. Mostrar el Orden Sugerido al final
        self.text_explicacion.insert(tk.END, "\n--- ORDEN DE ESTUDIO SUGERIDO (Mayor Score) ---\n")
        self.text_explicacion.insert(tk.END, "\n".join(orden_sugerido))