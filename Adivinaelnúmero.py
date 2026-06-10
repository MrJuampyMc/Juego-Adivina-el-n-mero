import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
from datetime import datetime
import json
import os

class AdivinaElNumero:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("🎯 Adivina el Número - Juego Interactivo")
        self.ventana.geometry("850x750")
        self.ventana.resizable(False, False)
        self.ventana.configure(bg='#1a1a2e')

        self.numero_secreto = 0
        self.intentos = 0
        self.max_intentos = 10
        self.rango_min = 1
        self.rango_max = 100
        self.puntaje = 0
        self.records = []
        self.jugador_actual = tk.StringVar(value="Jugador")
        self.dificultad = tk.StringVar(value="normal")
        self.tiempo_inicio = 0
        self.juego_activo = False

        self.niveles = {
            'facil': {'min': 1, 'max': 50, 'intentos': 15, 'color': '#27ae60'},
            'normal': {'min': 1, 'max': 100, 'intentos': 10, 'color': '#3498db'},
            'dificil': {'min': 1, 'max': 200, 'intentos': 8, 'color': '#e67e22'},
            'experto': {'min': 1, 'max': 500, 'intentos': 6, 'color': '#e74c3c'}
        }
        
        self.cargar_records()
        self.crear_interfaz()
        self.nuevo_juego()
    
    def crear_interfaz(self):
        """Crear toda la interfaz del juego"""

        canvas = tk.Canvas(self.ventana, bg='#1a1a2e', highlightthickness=0)
        scrollbar = tk.Scrollbar(self.ventana, orient="vertical", command=canvas.yview)
        self.frame_scrollable = tk.Frame(canvas, bg='#1a1a2e')
        
        self.frame_scrollable.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.frame_scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        titulo = tk.Label(
            self.frame_scrollable,
            text="🎲 ADIVINA EL NÚMERO 🎲",
            font=('Arial', 24, 'bold'),
            bg='#1a1a2e',
            fg='#e94560'
        )
        titulo.pack(pady=(20, 10))

        subtitulo = tk.Label(
            self.frame_scrollable,
            text="¿Podrás adivinar el número secreto?",
            font=('Arial', 12),
            bg='#1a1a2e',
            fg='#a8a8b5'
        )
        subtitulo.pack(pady=(0, 20))

        self.crear_panel_configuracion()

        self.crear_panel_juego()

        self.crear_panel_estadisticas()

        self.crear_panel_records()
    
    def crear_panel_configuracion(self):
        """Panel de configuración del juego"""
        frame_config = tk.LabelFrame(
            self.frame_scrollable,
            text="⚙️ CONFIGURACIÓN",
            font=('Arial', 12, 'bold'),
            bg='#16213e',
            fg='white',
            relief=tk.RAISED,
            bd=1
        )
        frame_config.pack(fill='x', pady=(0, 15), padx=20)

        frame_nombre = tk.Frame(frame_config, bg='#16213e')
        frame_nombre.pack(pady=10, padx=15)
        
        tk.Label(
            frame_nombre,
            text="👤 Jugador:",
            font=('Arial', 10, 'bold'),
            bg='#16213e',
            fg='white'
        ).pack(side='left', padx=(0, 10))
        
        self.entry_nombre = tk.Entry(
            frame_nombre,
            textvariable=self.jugador_actual,
            font=('Arial', 10),
            bg='white',
            width=20
        )
        self.entry_nombre.pack(side='left')

        frame_dificultad = tk.Frame(frame_config, bg='#16213e')
        frame_dificultad.pack(pady=10, padx=15)
        
        tk.Label(
            frame_dificultad,
            text="🎮 Dificultad:",
            font=('Arial', 10, 'bold'),
            bg='#16213e',
            fg='white'
        ).pack(side='left', padx=(0, 10))
        
        for nivel in ['facil', 'normal', 'dificil', 'experto']:
            rb = tk.Radiobutton(
                frame_dificultad,
                text=nivel.capitalize(),
                variable=self.dificultad,
                value=nivel,
                bg='#16213e',
                fg='white',
                selectcolor='#16213e',
                activebackground='#16213e',
                command=self.cambiar_dificultad
            )
            rb.pack(side='left', padx=5)

        btn_nuevo = tk.Button(
            frame_config,
            text="🔄 NUEVO JUEGO",
            font=('Arial', 10, 'bold'),
            bg='#e94560',
            fg='white',
            activebackground='#c73d54',
            padx=20,
            pady=5,
            cursor='hand2',
            command=self.nuevo_juego
        )
        btn_nuevo.pack(pady=10)
    
    def crear_panel_juego(self):
        """Panel principal del juego"""
        frame_juego = tk.LabelFrame(
            self.frame_scrollable,
            text="🎮 JUEGO",
            font=('Arial', 12, 'bold'),
            bg='#16213e',
            fg='white',
            relief=tk.RAISED,
            bd=1
        )
        frame_juego.pack(fill='x', pady=(0, 15), padx=20)

        frame_info = tk.Frame(frame_juego, bg='#16213e')
        frame_info.pack(pady=15)

        self.label_rango = tk.Label(
            frame_info,
            text="Rango: 1 - 100",
            font=('Arial', 14, 'bold'),
            bg='#16213e',
            fg='#4ade80'
        )
        self.label_rango.pack()
        self.label_intentos = tk.Label(
            frame_info,
            text=f"Intentos restantes: {self.max_intentos}",
            font=('Arial', 12),
            bg='#16213e',
            fg='#facc15'
        )
        self.label_intentos.pack(pady=5)
        self.label_tiempo = tk.Label(
            frame_info,
            text="Tiempo: 0s",
            font=('Arial', 11),
            bg='#16213e',
            fg='#a8a8b5'
        )
        self.label_tiempo.pack()
        frame_entrada = tk.Frame(frame_juego, bg='#16213e')
        frame_entrada.pack(pady=15)
        
        tk.Label(
            frame_entrada,
            text="Tu número:",
            font=('Arial', 12, 'bold'),
            bg='#16213e',
            fg='white'
        ).pack(side='left', padx=(0, 10))
        
        self.entry_numero = tk.Entry(
            frame_entrada,
            font=('Arial', 14),
            width=10,
            justify='center'
        )
        self.entry_numero.pack(side='left', padx=(0, 10))
        self.entry_numero.bind('<Return>', lambda e: self.adivinar())
        
        btn_adivinar = tk.Button(
            frame_entrada,
            text="🔍 ADIVINAR",
            font=('Arial', 10, 'bold'),
            bg='#3b82f6',
            fg='white',
            activebackground='#2563eb',
            padx=15,
            pady=5,
            cursor='hand2',
            command=self.adivinar
        )
        btn_adivinar.pack(side='left')
        
        self.label_pista = tk.Label(
            frame_juego,
            text="💡 Ingresa un número y presiona 'Adivinar'",
            font=('Arial', 11, 'italic'),
            bg='#16213e',
            fg='#a8a8b5',
            wraplength=600
        )
        self.label_pista.pack(pady=10)
        frame_historial = tk.Frame(frame_juego, bg='#16213e')
        frame_historial.pack(fill='x', padx=20, pady=(0, 15))
        
        tk.Label(
            frame_historial,
            text="📝 Historial de intentos:",
            font=('Arial', 10, 'bold'),
            bg='#16213e',
            fg='white'
        ).pack(anchor='w')
        
        frame_text = tk.Frame(frame_historial, bg='#16213e')
        frame_text.pack(fill='x', pady=5)
        
        self.text_historial = tk.Text(
            frame_text,
            height=6,
            width=70,
            font=('Courier', 10),
            bg='#0f172a',
            fg='#4ade80',
            relief=tk.FLAT
        )
        self.text_historial.pack(side='left', fill='x', expand=True)
        
        scroll_historial = tk.Scrollbar(frame_text, command=self.text_historial.yview)
        scroll_historial.pack(side='right', fill='y')
        self.text_historial.config(yscrollcommand=scroll_historial.set)
    
    def crear_panel_estadisticas(self):
        """Panel de estadísticas del juego actual"""
        frame_stats = tk.LabelFrame(
            self.frame_scrollable,
            text="📊 ESTADÍSTICAS ACTUALES",
            font=('Arial', 12, 'bold'),
            bg='#16213e',
            fg='white',
            relief=tk.RAISED,
            bd=1
        )
        frame_stats.pack(fill='x', pady=(0, 15), padx=20)
        
        frame_stats_inner = tk.Frame(frame_stats, bg='#16213e')
        frame_stats_inner.pack(pady=10, padx=15)
        
        self.label_puntaje = tk.Label(
            frame_stats_inner,
            text="🏆 Puntaje: 0",
            font=('Arial', 11, 'bold'),
            bg='#16213e',
            fg='#facc15'
        )
        self.label_puntaje.grid(row=0, column=0, padx=20, pady=5)
        
        self.label_racha = tk.Label(
            frame_stats_inner,
            text="🔥 Racha: 0",
            font=('Arial', 11, 'bold'),
            bg='#16213e',
            fg='#e94560'
        )
        self.label_racha.grid(row=0, column=1, padx=20, pady=5)
        
        self.label_porcentaje = tk.Label(
            frame_stats_inner,
            text="📈 Éxito: 0%",
            font=('Arial', 11, 'bold'),
            bg='#16213e',
            fg='#4ade80'
        )
        self.label_porcentaje.grid(row=1, column=0, padx=20, pady=5)
        
        self.label_mejor = tk.Label(
            frame_stats_inner,
            text="⭐ Mejor: --",
            font=('Arial', 11, 'bold'),
            bg='#16213e',
            fg='#8b5cf6'
        )
        self.label_mejor.grid(row=1, column=1, padx=20, pady=5)
    
    def crear_panel_records(self):
        """Panel de records y puntuaciones altas"""
        frame_records = tk.LabelFrame(
            self.frame_scrollable,
            text="🏆 RECORDS",
            font=('Arial', 12, 'bold'),
            bg='#16213e',
            fg='white',
            relief=tk.RAISED,
            bd=1
        )
        frame_records.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        frame_tree = tk.Frame(frame_records, bg='#16213e')
        frame_tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.tree_records = ttk.Treeview(
            frame_tree,
            columns=('pos', 'jugador', 'puntaje', 'intentos', 'dificultad', 'fecha'),
            show='headings',
            height=6
        )
        
        self.tree_records.heading('pos', text='#')
        self.tree_records.heading('jugador', text='Jugador')
        self.tree_records.heading('puntaje', text='Puntaje')
        self.tree_records.heading('intentos', text='Intentos')
        self.tree_records.heading('dificultad', text='Dificultad')
        self.tree_records.heading('fecha', text='Fecha')
        self.tree_records.column('pos', width=40)
        self.tree_records.column('jugador', width=120)
        self.tree_records.column('puntaje', width=80)
        self.tree_records.column('intentos', width=80)
        self.tree_records.column('dificultad', width=80)
        self.tree_records.column('fecha', width=120)
        scroll_tree = tk.Scrollbar(frame_tree, orient="vertical", command=self.tree_records.yview)
        self.tree_records.configure(yscrollcommand=scroll_tree.set)
        
        self.tree_records.pack(side='left', fill='both', expand=True)
        scroll_tree.pack(side='right', fill='y')
        
        frame_botones_records = tk.Frame(frame_records, bg='#16213e')
        frame_botones_records.pack(pady=10)
        
        btn_limpiar = tk.Button(
            frame_botones_records,
            text="🗑️ Limpiar Records",
            font=('Arial', 9),
            bg='#e74c3c',
            fg='white',
            cursor='hand2',
            command=self.limpiar_records
        )
        btn_limpiar.pack(side='left', padx=5)
        
        btn_exportar = tk.Button(
            frame_botones_records,
            text="💾 Exportar Records",
            font=('Arial', 9),
            bg='#27ae60',
            fg='white',
            cursor='hand2',
            command=self.exportar_records
        )
        btn_exportar.pack(side='left', padx=5)
    
    def nuevo_juego(self):
        """Iniciar un nuevo juego"""
        nivel = self.niveles[self.dificultad.get()]
        self.rango_min = nivel['min']
        self.rango_max = nivel['max']
        self.max_intentos = nivel['intentos']
        
        self.numero_secreto = random.randint(self.rango_min, self.rango_max)
        self.intentos = 0
        self.juego_activo = True
        self.tiempo_inicio = time.time()
        
        self.label_rango.config(text=f"Rango: {self.rango_min} - {self.rango_max}")
        self.label_intentos.config(text=f"Intentos restantes: {self.max_intentos}")
        self.label_pista.config(text="💡 ¡Nuevo juego! Ingresa tu primer número", fg='#4ade80')
        self.label_puntaje.config(text=f"🏆 Puntaje: {self.puntaje}")
        self.text_historial.delete(1.0, tk.END)
        self.entry_numero.delete(0, tk.END)
        self.entry_numero.config(state='normal')
        
        self.actualizar_tiempo()
    
    def adivinar(self):
        """Procesar el intento del jugador"""
        if not self.juego_activo:
            messagebox.showinfo("Info", "El juego ha terminado. Presiona 'Nuevo Juego' para continuar")
            return
        
        try:
            numero = int(self.entry_numero.get())
        except ValueError:
            messagebox.showwarning("Error", "Por favor, ingresa un número válido")
            return
        
        if numero < self.rango_min or numero > self.rango_max:
            messagebox.showwarning(
                "Fuera de rango",
                f"El número debe estar entre {self.rango_min} y {self.rango_max}"
            )
            return
        
        self.intentos += 1
        intentos_restantes = self.max_intentos - self.intentos
        
        self.registrar_intento(numero, intentos_restantes)
        
        if numero == self.numero_secreto:
            self.juego_activo = False
            tiempo_total = int(time.time() - self.tiempo_inicio)
            puntaje_base = 1000
            bonificacion_intentos = (self.max_intentos - self.intentos + 1) * 50
            bonificacion_tiempo = max(0, 300 - tiempo_total) * 2
            puntaje_total = puntaje_base + bonificacion_intentos + bonificacion_tiempo
            
            self.puntaje += puntaje_total
            
            mensaje = f"""🎉 ¡FELICIDADES! 🎉
            
✨ Adivinaste el número {self.numero_secreto}
📊 Intentos: {self.intentos}
🎯 Puntaje obtenido: {puntaje_total}
🏆 Puntaje total: {self.puntaje}
⏱️ Tiempo: {tiempo_total} segundos

¿Quieres seguir jugando? Presiona 'Nuevo Juego'"""
            
            messagebox.showinfo("¡Victoria!", mensaje)
            
            self.guardar_record(puntaje_total, self.intentos)
            self.actualizar_records()
            
            self.actualizar_estadisticas(True)
            
            self.entry_numero.config(state='disabled')
            
        elif numero < self.numero_secreto:
            pista = f"📈 El número {numero} es MENOR que el número secreto"
            self.label_pista.config(text=pista, fg='#facc15')
        else:
            pista = f"📉 El número {numero} es MAYOR que el número secreto"
            self.label_pista.config(text=pista, fg='#facc15')
        
        if intentos_restantes <= 0 and numero != self.numero_secreto:
            self.juego_activo = False
            messagebox.showinfo(
                "Game Over",
                f"💀 ¡Has perdido!\n\n"
                f"El número secreto era: {self.numero_secreto}\n"
                f"Intentos realizados: {self.intentos}\n\n"
                f"Presiona 'Nuevo Juego' para intentarlo de nuevo"
            )
            self.actualizar_estadisticas(False)
            self.entry_numero.config(state='disabled')
        
        self.label_intentos.config(text=f"Intentos restantes: {intentos_restantes}")
        self.entry_numero.delete(0, tk.END)
        
        self.entry_numero.focus()
    
    def registrar_intento(self, numero, intentos_restantes):
        """Registrar intento en el historial"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        intento_text = f"[{timestamp}] Intentos restantes: {intentos_restantes} - Número: {numero}"
        
        if numero == self.numero_secreto:
            intento_text += " ✅ ¡CORRECTO!"
        elif numero < self.numero_secreto:
            intento_text += " ⬆️ Muy bajo"
        else:
            intento_text += " ⬇️ Muy alto"
        
        self.text_historial.insert(1.0, intento_text + "\n")
    
    def actualizar_estadisticas(self, ganado):
        """Actualizar estadísticas del juego"""
        if ganado:
            porcentaje = round((self.max_intentos - self.intentos + 1) / self.max_intentos * 100)
            self.label_porcentaje.config(text=f"📈 Éxito: {porcentaje}%")
            
            mejor_actual_text = self.label_mejor.cget("text")
            if "⭐ Mejor: " in mejor_actual_text:
                mejor_actual = mejor_actual_text.split("⭐ Mejor: ")[1]
                if mejor_actual == "--" or self.intentos < int(mejor_actual):
                    self.label_mejor.config(text=f"⭐ Mejor: {self.intentos}")
            else:
                self.label_mejor.config(text=f"⭐ Mejor: {self.intentos}")
        else:
            self.label_porcentaje.config(text="📈 Éxito: 0%")
        
        if ganado:
            racha_actual_text = self.label_racha.cget("text")
            if "🔥 Racha: " in racha_actual_text:
                racha_actual = int(racha_actual_text.split("🔥 Racha: ")[1])
                self.label_racha.config(text=f"🔥 Racha: {racha_actual + 1}")
            else:
                self.label_racha.config(text="🔥 Racha: 1")
        else:
            self.label_racha.config(text="🔥 Racha: 0")
    
    def actualizar_tiempo(self):
        """Actualizar el temporizador"""
        if self.juego_activo:
            tiempo_transcurrido = int(time.time() - self.tiempo_inicio)
            self.label_tiempo.config(text=f"Tiempo: {tiempo_transcurrido}s")
            self.ventana.after(1000, self.actualizar_tiempo)
    
    def cambiar_dificultad(self):
        """Cambiar la dificultad del juego"""
        if not self.juego_activo:
            self.nuevo_juego()
        else:
            respuesta = messagebox.askyesno(
                "Cambiar dificultad",
                "Cambiar la dificultad reiniciará el juego actual. ¿Deseas continuar?"
            )
            if respuesta:
                self.nuevo_juego()
    
    def guardar_record(self, puntaje, intentos):
        """Guardar record en archivo"""
        record = {
            'jugador': self.jugador_actual.get(),
            'puntaje': puntaje,
            'intentos': intentos,
            'dificultad': self.dificultad.get(),
            'fecha': datetime.now().strftime("%d/%m/%Y %H:%M")
        }
        
        self.records.append(record)
        self.records.sort(key=lambda x: x['puntaje'], reverse=True)
        self.records = self.records[:10]
        
        try:
            with open('records_adivina.json', 'w', encoding='utf-8') as f:
                json.dump(self.records, f, indent=2, ensure_ascii=False)
        except:
            pass
    
    def cargar_records(self):
        """Cargar records desde archivo"""
        try:
            with open('records_adivina.json', 'r', encoding='utf-8') as f:
                self.records = json.load(f)
        except:
            self.records = []
    
    def actualizar_records(self):
        """Actualizar el treeview de records"""
        if not hasattr(self, 'tree_records'):
            return
        
        for item in self.tree_records.get_children():
            self.tree_records.delete(item)
        
        for i, record in enumerate(self.records, 1):
            self.tree_records.insert('', 'end', values=(
                i,
                record['jugador'],
                record['puntaje'],
                record['intentos'],
                record['dificultad'].capitalize(),
                record['fecha']
            ))
    
    def limpiar_records(self):
        """Limpiar todos los records"""
        respuesta = messagebox.askyesno(
            "Limpiar Records",
            "¿Estás seguro de que quieres eliminar todos los records?",
            icon='warning'
        )
        if respuesta:
            self.records = []
            self.actualizar_records()
            if os.path.exists('records_adivina.json'):
                os.remove('records_adivina.json')
            messagebox.showinfo("Éxito", "Records eliminados correctamente")
    
    def exportar_records(self):
        """Exportar records a archivo de texto"""
        if not self.records:
            messagebox.showwarning("Sin datos", "No hay records para exportar")
            return
        
        filename = f"records_adivina_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("🏆 RECORDS - ADIVINA EL NÚMERO 🏆\n")
                f.write("="*60 + "\n\n")
                
                for i, record in enumerate(self.records, 1):
                    f.write(f"{i}. {record['jugador']}\n")
                    f.write(f"   Puntaje: {record['puntaje']}\n")
                    f.write(f"   Intentos: {record['intentos']}\n")
                    f.write(f"   Dificultad: {record['dificultad']}\n")
                    f.write(f"   Fecha: {record['fecha']}\n")
                    f.write("-"*40 + "\n")
            
            messagebox.showinfo("Éxito", f"Records exportados a: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar: {e}")

if __name__ == "__main__":
    ventana = tk.Tk()
    juego = AdivinaElNumero(ventana)
    ventana.mainloop()