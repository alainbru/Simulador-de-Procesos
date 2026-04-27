import csv

def leer_procesos_por_caso(archivo, caso_elegido):
    procesos = []

    with open(archivo, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter=';')
        
        for row in reader:
            if int(row['CASO']) == caso_elegido:
                procesos.append(
                    Proceso(
                        row['PROCESO'],
                        int(row['LLEGADA']),
                        int(row['CPU'])
                    )
                )
    return procesos



class Proceso:
    def __init__(self, nombre, llegada, cpu):
        self.nombre = nombre
        self.llegada = llegada
        self.cpu = cpu
        self.inicio = 0
        self.fin = 0
        self.retorno = 0
        self.espera = 0

# Algoritmo First-Come, First-Served (FCFS)        
def fcfs(procesos):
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

# Algoritmo Shortest Process Next (SPN)
def spn(procesos):
    tiempo = 0
    completados = []
    pendientes = procesos.copy()
    
    while pendientes:
        disponibles = [p for p in pendientes if p.llegada <= tiempo]
        
        if not disponibles:
            tiempo += 1
            continue
        
        # elegir el de menor CPU
        p = min(disponibles, key=lambda x: x.cpu)
        pendientes.remove(p)
        
        p.inicio = tiempo
        p.fin = tiempo + p.cpu
        p.retorno = p.fin - p.llegada
        p.espera = p.inicio - p.llegada
        
        tiempo = p.fin
        completados.append(p)
    
    return completados

#mostrar resultados
def mostrar(procesos, titulo):
    print(f"\n=== {titulo} ===")
    print("Proceso | Llegada | CPU | Inicio | Fin | Retorno | Espera")
    
    total_retorno = 0
    total_espera = 0

    for p in procesos:
        print(f"{p.nombre:7} | {p.llegada:7} | {p.cpu:3} | {p.inicio:6} | {p.fin:3} | {p.retorno:7} | {p.espera:6}")
        
        total_retorno += p.retorno
        total_espera += p.espera

    n = len(procesos)
    promedio_retorno = total_retorno / n
    promedio_espera = total_espera / n

    print("\n--- PROMEDIOS ---")
    print(f"Retorno promedio: {promedio_retorno:.2f}")
    print(f"Espera promedio: {promedio_espera:.2f}")


########################################################################
########################################################################
#########################################################################        
procesos = leer_procesos_por_caso("PROCESOS.csv", 2)
# FCFS
resultado_fcfs = fcfs([Proceso(p.nombre, p.llegada, p.cpu) for p in procesos])
mostrar(resultado_fcfs, "FCFS")
# SPN
resultado_spn = spn([Proceso(p.nombre, p.llegada, p.cpu) for p in procesos])
mostrar(resultado_spn, "SPN")