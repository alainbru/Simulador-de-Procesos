import csv
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as mpatches

# ===================== CLASE =====================
class Proceso:
    def __init__(self, nombre, llegada, cpu):
        self.nombre = nombre
        self.llegada = llegada
        self.cpu = cpu
        self.inicio = 0
        self.fin = 0
        self.retorno = 0
        self.espera = 0

# ===================== LECTURA =====================
def leer_procesos_por_caso(archivo, caso):
    procesos = []
    vistos = set()

    with open(archivo, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter=';')
        
        for row in reader:
            if int(row['CASO']) == caso:
                key = (row['PROCESO'], row['LLEGADA'], row['CPU'])
                
                if key not in vistos:
                    procesos.append(
                        Proceso(
                            row['PROCESO'],
                            int(row['LLEGADA']),
                            int(row['CPU'])
                        )
                    )
                    vistos.add(key)

    return procesos

def obtener_casos_disponibles(archivo):
    casos = set()
    with open(archivo, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            casos.add(int(row['CASO']))
    return sorted(casos)

# ===================== ALGORITMOS =====================
def fcfs(procesos):
    procesos = [Proceso(p.nombre, p.llegada, p.cpu) for p in procesos]
    procesos.sort(key=lambda p: p.llegada)
    tiempo = 0
    for p in procesos:
        if tiempo < p.llegada:
            tiempo = p.llegada
        p.inicio = tiempo
        p.fin = tiempo + p.cpu
        p.retorno = p.fin - p.llegada
        p.espera = p.inicio - p.llegada
        tiempo = p.fin
    return procesos

def spn(procesos):
    procesos = [Proceso(p.nombre, p.llegada, p.cpu) for p in procesos]
    tiempo = 0
    completados = []
    pendientes = procesos.copy()

    while pendientes:
        disponibles = [p for p in pendientes if p.llegada <= tiempo]

        if not disponibles:
            tiempo = min(p.llegada for p in pendientes)
            continue

        # 🔥 desempate correcto
        p = min(disponibles, key=lambda x: (x.cpu, x.llegada))
        pendientes.remove(p)

        p.inicio = tiempo
        p.fin = tiempo + p.cpu
        p.retorno = p.fin - p.llegada
        p.espera = p.inicio - p.llegada

        tiempo = p.fin
        completados.append(p)

    return completados

# ===================== GANTT MEJORADO =====================
colores = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E2']

def dibujar_gantt_mejorado(ax, procesos, titulo):
    ax.clear()
    
    # ===== DIBUJAR BARRAS =====
    y_pos = 0
    for i, p in enumerate(procesos):
        color = colores[i % len(colores)]
        ax.barh(y_pos, p.cpu, left=p.inicio, height=0.55,
                color=color, edgecolor='black', linewidth=2.5)
        
        ax.text(p.inicio + p.cpu/2, y_pos, p.nombre,
                ha='center', va='center',
                fontweight='bold', fontsize=11, color='white')
        y_pos += 1

    # ===== CALCULAR PROMEDIOS =====
    total_r = sum(p.retorno for p in procesos)
    total_e = sum(p.espera for p in procesos)
    n = len(procesos)

    prom_r = total_r / n
    prom_e = total_e / n

    # ===== TEXTO TIPO DASHBOARD =====
    texto = f"Retorno Prom: {prom_r:.2f}\nEspera Prom: {prom_e:.2f}"

    ax.text(
        0.98, 0.02, texto,                # posición (abajo derecha)
        transform=ax.transAxes,
        fontsize=10,
        verticalalignment='bottom',
        horizontalalignment='right',
        bbox=dict(
            boxstyle="round,pad=0.4",
            edgecolor="black",
            linewidth=1.5
        )
    )

    # ===== CONFIGURACIÓN =====
    ax.set_title(titulo, fontsize=14, fontweight='bold', pad=10)
    ax.set_xlabel("Tiempo (unidades)", fontsize=11, fontweight='bold')
    ax.set_ylim(-0.5, len(procesos) - 0.3)
    ax.set_yticks([])
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.set_xlim(-1, max([p.fin for p in procesos]) + 1)

# ===================== TABLA MEJORADA =====================
def actualizar_tabla(tabla, procesos, lbl_prom):
    for row in tabla.get_children():
        tabla.delete(row)

    total_r = total_e = 0

    for p in procesos:
        tabla.insert("", "end", values=(
            p.nombre, p.llegada, p.cpu,
            p.inicio, p.fin, f"{p.retorno:.1f}", f"{p.espera:.1f}"
        ))
        total_r += p.retorno
        total_e += p.espera

    n = len(procesos)
    prom_r = total_r / n
    prom_e = total_e / n

    lbl_prom.config(
        text=f"⏱ Promedio Retorno: {prom_r:.2f}  |  ⏰ Promedio Espera: {prom_e:.2f}"
    )

# ===================== ACTUALIZAR VISTA =====================
def actualizar_vista(caso):
    global procesos_base
    procesos_base = leer_procesos_por_caso("PROCESOS.csv", caso)
    
    # FCFS
    procesos_fcfs = fcfs(procesos_base)
    dibujar_gantt_mejorado(ax1, procesos_fcfs, "FCFS (First Come, First Served)")
    actualizar_tabla(tabla1, procesos_fcfs, lbl_prom1)
    
    # SPN
    procesos_spn = spn(procesos_base)
    dibujar_gantt_mejorado(ax2, procesos_spn, "SPN (Shortest Process Next)")
    actualizar_tabla(tabla2, procesos_spn, lbl_prom2)
    
    canvas1.draw()
    canvas2.draw()

# ===================== VENTANA PRINCIPAL =====================
root = tk.Tk()
root.title("Simulador de Planificación de Procesos")
root.geometry("1400x1000")
root.config(bg='#f0f0f0')
root.state('zoomed')
root.tk.call('tk', 'scaling', 1.3)

# --- HEADER ---
header = tk.Frame(root, bg='#2c3e50', height=60)
header.pack(fill='x', padx=0, pady=0)

lbl_titulo = tk.Label(header, text="Simulador de Planificación de Procesos", 
                      font=("Arial", 16, "bold"), bg='#2c3e50', fg='white')
lbl_titulo.pack(pady=10)

# --- SELECTOR DE CASO ---
frame_caso = tk.Frame(header, bg='#2c3e50')
frame_caso.pack(pady=5)

tk.Label(frame_caso, text="Seleccionar Caso:", font=("Arial", 11, "bold"), 
         bg='#2c3e50', fg='white').pack(side='left', padx=10)

casos_disponibles = obtener_casos_disponibles("PROCESOS.csv")
var_caso = tk.IntVar(value=casos_disponibles[0])

for caso in casos_disponibles:
    tk.Radiobutton(frame_caso, text=f"Caso {caso}", variable=var_caso, value=caso,
                   command=lambda c=caso: actualizar_vista(c),
                   font=("Arial", 10), bg='#2c3e50', fg='white', 
                   selectcolor='#3498db', activebackground='#2c3e50',
                   activeforeground='white').pack(side='left', padx=5)

procesos_base = []

# --- CONTENEDOR GRÁFICOS ---
frame_graficos = tk.Frame(root, bg='#f0f0f0')
frame_graficos.pack(fill='both', expand=True, padx=10, pady=10)

# FCFS
frame_fcfs = tk.LabelFrame(frame_graficos, text="FCFS", font=("Arial", 12, "bold"), 
                           bg='#f0f0f0', padx=10, pady=10)
frame_fcfs.pack(side='left', fill='both', expand=True, padx=5)

fig1, ax1 = plt.subplots(figsize=(6, 4))
fig1.patch.set_facecolor('#f0f0f0')
canvas1 = FigureCanvasTkAgg(fig1, master=frame_fcfs)
canvas1.get_tk_widget().pack(fill='both', expand=True)

columns = ("Proceso", "Llegada", "CPU", "Inicio", "Fin", "Retorno", "Espera")
tabla1 = ttk.Treeview(frame_fcfs, columns=columns, show="headings", height=6)

for col in columns:
    tabla1.heading(col, text=col)
    tabla1.column(col, anchor="center", width=70)

tabla1.pack(fill='both', expand=True, pady=(20, 5))

lbl_prom1 = tk.Label(frame_fcfs, text="", font=("Arial", 10, "bold"), bg='#f0f0f0')
lbl_prom1.pack()

# SPN
frame_spn = tk.LabelFrame(frame_graficos, text="SPN", font=("Arial", 12, "bold"), 
                          bg='#f0f0f0', padx=10, pady=10)
frame_spn.pack(side='left', fill='both', expand=True, padx=5)

fig2, ax2 = plt.subplots(figsize=(6, 4))
fig2.patch.set_facecolor('#f0f0f0')
canvas2 = FigureCanvasTkAgg(fig2, master=frame_spn)
canvas2.get_tk_widget().pack(fill='both', expand=True)

tabla2 = ttk.Treeview(frame_spn, columns=columns, show="headings", height=6)

for col in columns:
    tabla2.heading(col, text=col)
    tabla2.column(col, anchor="center", width=70)

tabla2.pack(fill='both', expand=True, pady=(20, 5))

lbl_prom2 = tk.Label(frame_spn, text="", font=("Arial", 10, "bold"), bg='#f0f0f0')
lbl_prom2.pack()

# --- INICIO ---
actualizar_vista(casos_disponibles[0])

root.mainloop()