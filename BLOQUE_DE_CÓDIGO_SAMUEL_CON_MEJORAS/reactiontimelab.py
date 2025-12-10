import pygame
import time
import random
import json
import os
from enum import Enum
from dataclasses import dataclass

pygame.init()
ANCHO, ALTO = 1920, 1080
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("LaboratorioTiempoReaccion")
reloj = pygame.time.Clock()

# -------------------------------
# Rutas de imágenes : SAMU
# -------------------------------
RUTA_S10 = "./BLOQUE_DE_CÓDIGO_SAMUEL_CON_MEJORAS/"
fondo_menu = pygame.image.load(os.path.join(RUTA_S10,"Foto2.jpg")).convert()
fondo_menu = pygame.transform.scale(fondo_menu, (ANCHO, ALTO))
fondo_usuario = pygame.image.load(os.path.join(RUTA_S10,"Foto1.jpg")).convert()
fondo_usuario = pygame.transform.scale(fondo_usuario, (ANCHO, ALTO))
imagen_circulo = pygame.image.load(os.path.join(RUTA_S10,"foto3.jpg")).convert_alpha()
imagen_circulo = pygame.transform.scale(imagen_circulo, (140, 140))

# -------------------------------
# Cargar fuentes : SAMU
# -------------------------------
RUTA_FUENTE = os.path.join(RUTA_S10,"ProFontIIxNerdFont-Regular.ttf")

def cargar_fuente(tamaño):
    """
    Carga una fuente desde archivo, o Arial como fallback.
    """
    try:
        return pygame.font.Font(RUTA_FUENTE, tamaño)
    except:
        return pygame.font.SysFont("Arial", tamaño)

FUENTES = {t: cargar_fuente(t) for t in [24,28,32,36,40,48,64,80,100]}

# -------------------------------
# Estados del juego : SAMU
# -------------------------------
class EstadoJuego(Enum):
    USUARIO = 1
    MENU = 2
    ESPERANDO = 3
    CLIC = 4
    RESULTADO = 5
    PUNTUACIONES = 6
    SELECCION_DIFICULTAD = 7
    ENTRENAMIENTO_APUNTE = 8

# -------------------------------
# Dificultades : SAMU
# -------------------------------
class Dificultad:
    """
    Representa una dificultad con nombre y rango de retraso para reacción.
    """
    def __init__(self,nombre,retraso_min,retraso_max):
        self.nombre = nombre
        self.retraso_min = retraso_min
        self.retraso_max = retraso_max

DIFICULTADES = {
    "Fácil": Dificultad("Fácil", 3.0, 6.0),
    "Normal": Dificultad("Normal", 2.0, 5.0),
    "Difícil": Dificultad("Difícil", 1.0, 4.0),
    "Extremo": Dificultad("Extremo", 0.5, 3.0)
}
dificultad_actual = DIFICULTADES["Normal"]

# -------------------------------
# Bases de datos
# -------------------------------
RUTA_DB_REACCION = os.path.join(RUTA_S10,"scores.json")
RUTA_DB_APUNTE = os.path.join(RUTA_S10,"aim_scores.json")

bd_reaccion = {"jugadores": {}}
bd_apunte = {"jugadores": {}}

def cargar_bd_reaccion():
    """
    Carga la base de datos de tiempos de reacción desde JSON.
    """
    global bd_reaccion
    if not os.path.exists(RUTA_DB_REACCION):
        guardar_bd_reaccion()
    try:
        with open(RUTA_DB_REACCION,"r") as f:
            bd_reaccion = json.load(f)
        if "jugadores" not in bd_reaccion:
            bd_reaccion = {"jugadores": {}}
    except:
        bd_reaccion = {"jugadores": {}}
        guardar_bd_reaccion()

def guardar_bd_reaccion():
    """Guarda la base de datos de tiempos de reacción en JSON."""
    with open(RUTA_DB_REACCION,"w") as f:
        json.dump(bd_reaccion,f,indent=4)

def cargar_bd_apunte():
    """
    Carga la base de datos de puntuaciones de Aim Training.
    """
    global bd_apunte
    if not os.path.exists(RUTA_DB_APUNTE):
        guardar_bd_apunte()
    try:
        with open(RUTA_DB_APUNTE,"r") as f:
            bd_apunte = json.load(f)
        if "jugadores" not in bd_apunte:
            bd_apunte = {"jugadores": {}}
    except:
        bd_apunte = {"jugadores": {}}
        guardar_bd_apunte()

def guardar_bd_apunte():
    """Guarda la base de datos de puntuaciones de Aim Training."""
    with open(RUTA_DB_APUNTE,"w") as f:
        json.dump(bd_apunte,f,indent=4)

def registrar_usuario(nombre):
    """
    Registra un usuario nuevo si no existe en ambas bases de datos.
    """
    if nombre not in bd_reaccion["jugadores"]:
        bd_reaccion["jugadores"][nombre] = float("inf")
    if nombre not in bd_apunte["jugadores"]:
        bd_apunte["jugadores"][nombre] = 0
    guardar_bd_reaccion()
    guardar_bd_apunte()

def actualizar_tiempo(nombre, tiempo):
    """
    Actualiza el mejor tiempo de reacción de un usuario.
    """
    if tiempo < bd_reaccion["jugadores"].get(nombre,float("inf")):
        bd_reaccion["jugadores"][nombre] = tiempo
        guardar_bd_reaccion()
        return True
    return False

def actualizar_puntuacion_apunte(nombre, puntos):
    """
    Actualiza la puntuación de Aim Training de un usuario si es mejor.
    """
    if puntos > bd_apunte["jugadores"].get(nombre, 0):
        bd_apunte["jugadores"][nombre] = puntos
        guardar_bd_apunte()

def obtener_todos_los_puntajes(modo="reaccion"):
    """
    Retorna todos los puntajes ordenados según modo.
    """
    if modo == "reaccion":
        jugadores = bd_reaccion["jugadores"]
        lista = [(jug, jugadores[jug] if jugadores[jug] != float("inf") else 9999) for jug in jugadores]
        lista.sort(key=lambda x: x[1])
    else:
        jugadores = bd_apunte["jugadores"]
        lista = [(jug, jugadores[jug]) for jug in jugadores]
        lista.sort(key=lambda x: x[1], reverse=True)
    return lista

cargar_bd_reaccion()
cargar_bd_apunte()

# -------------------------------
# Variables globales : SAMU
# -------------------------------
estado = EstadoJuego.USUARIO
usuario = ""
texto_entrada = ""
mensaje = ""

tiempo_inicio = None
tiempo_fin = None
retraso_espera = None
inicio_retraso = None

btn_puntuaciones = pygame.Rect(ANCHO - 320, 50, 300, 70)
btn_usuario = pygame.Rect(50, 50, 300, 70)
btn_reaccion = pygame.Rect(ANCHO//2 - 150, ALTO//2 - 150, 300, 70)
btn_apunte = pygame.Rect(ANCHO//2 - 150, ALTO//2, 300, 70)
btn_dificultad = pygame.Rect(ANCHO//2 - 150, ALTO//2 + 150, 300, 70)

scroll_y = 0
VELOCIDAD_SCROLL = 40

# -------------------------------
# Funciones de interfaz
# -------------------------------
def dibujar_degradado(c1, c2):
    """Dibuja un fondo degradado vertical."""
    for y in range(ALTO):
        r = int(c1[0]*(1 - y / (ALTO-1)) + c2[0] * (y / (ALTO-1)))
        g = int(c1[1]*(1 - y / (ALTO-1)) + c2[1] * (y / (ALTO-1)))
        b = int(c1[2]*(1 - y / (ALTO-1)) + c2[2] * (y / (ALTO-1)))
        pygame.draw.line(pantalla, (r,g,b), (0,y), (ANCHO,y))

def texto_centrado(texto, y, tamaño=32, color=(255,255,255)):
    """Dibuja texto centrado horizontalmente en la pantalla."""
    fuente = FUENTES.get(tamaño, FUENTES[32])
    renderizado = fuente.render(texto, True, color)
    pantalla.blit(renderizado, renderizado.get_rect(center=(ANCHO//2, y)))

def dibujar_boton(rect, texto):
    """Dibuja un botón con texto, cambia de color al pasar el mouse."""
    hover = rect.collidepoint(pygame.mouse.get_pos())
    color_fondo = (255,255,255) if hover else (200,200,200)
    pygame.draw.rect(pantalla, color_fondo, rect, border_radius=15)
    pygame.draw.rect(pantalla, (0,0,0), rect, 3, border_radius=15)
    t = FUENTES[36].render(texto, True, (0,0,0))
    pantalla.blit(t, t.get_rect(center=rect.center))
    return hover

# -------------------------------
# Manejo de eventos 
# -------------------------------
def actualizar_usuario(evento):
    """Maneja la entrada de nombre de usuario."""
    global usuario, texto_entrada, estado
    if evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_RETURN:
            usuario = texto_entrada.strip().lower() or "guest"
            registrar_usuario(usuario)
            estado = EstadoJuego.MENU
        elif evento.key == pygame.K_BACKSPACE:
            texto_entrada = texto_entrada[:-1]
        elif evento.key == pygame.K_ESCAPE:
            pygame.quit()
            exit()
        else:
            if len(texto_entrada)<16:
                texto_entrada += evento.unicode

def iniciar_espera():
    """Inicia la espera aleatoria antes de reaccionar."""
    global retraso_espera, inicio_retraso, estado
    retraso_espera = random.uniform(dificultad_actual.retraso_min, dificultad_actual.retraso_max)
    inicio_retraso = time.time()
    estado = EstadoJuego.ESPERANDO

def actualizar_menu(evento):
    """Maneja eventos en el menú principal."""
    global estado, mensaje, texto_entrada
    if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
        x,y = evento.pos
        if btn_puntuaciones.collidepoint(x,y):
            estado = EstadoJuego.PUNTUACIONES
            return
        if btn_usuario.collidepoint(x,y):
            texto_entrada = ""
            estado = EstadoJuego.USUARIO
            return
        if btn_reaccion.collidepoint(x,y):
            iniciar_espera()
            return
        if btn_apunte.collidepoint(x,y):
            iniciar_entrenamiento_apunte()
            estado = EstadoJuego.ENTRENAMIENTO_APUNTE
            return
        if btn_dificultad.collidepoint(x,y):
            estado = EstadoJuego.SELECCION_DIFICULTAD
            return
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
        pygame.quit()
        exit()

def actualizar_esperando(evento):
    """Maneja eventos mientras se espera el inicio de la reacción."""
    global estado, mensaje
    if evento.type == pygame.MOUSEBUTTONDOWN:
        mensaje = "Muy pronto. Inténtalo de nuevo."
        estado = EstadoJuego.MENU
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
        pygame.quit()
        exit()

def actualizar_click(evento):
    """Maneja eventos cuando se espera el clic de reacción."""
    global tiempo_fin, estado, mensaje
    if evento.type == pygame.MOUSEBUTTONDOWN:
        tiempo_fin = time.time()
        reaccion = round(tiempo_fin - tiempo_inicio, 3)
        if actualizar_tiempo(usuario, reaccion):
            mensaje = f"Nueva marca: {reaccion}s"
        else:
            mensaje = f"Tiempo: {reaccion}s"
        estado = EstadoJuego.RESULTADO
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
        pygame.quit()
        exit()

def actualizar_resultado(evento):
    """Maneja eventos en la pantalla de resultados."""
    global estado
    if evento.type == pygame.MOUSEBUTTONDOWN or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_SPACE):
        estado = EstadoJuego.MENU
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
        pygame.quit()
        exit()

def actualizar_puntajes(evento):
    """Maneja eventos en la pantalla de puntuaciones."""
    global estado, scroll_y
    if evento.type == pygame.MOUSEBUTTONDOWN:
        estado = EstadoJuego.MENU
    if evento.type == pygame.MOUSEWHEEL:
        scroll_y += -evento.y * VELOCIDAD_SCROLL
        scroll_y = max(min(scroll_y,0), -2000)
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
        pygame.quit()
        exit()

# -------------------------------
# Dibujo pantallas
# -------------------------------
def dibujar_usuario():
    """Dibuja la pantalla de entrada de usuario."""
    pantalla.blit(fondo_usuario, (0, 0))
    texto_centrado("Introduce nombre de usuario:",300,48)
    pygame.draw.rect(pantalla,(255,255,255),(ANCHO//2 -200, ALTO//2 -25, 400,50), border_radius=15)
    txt = FUENTES[48].render(texto_entrada, True, (0,0,0))
    pantalla.blit(txt, (ANCHO//2 - 180, ALTO//2 - 20))

def dibujar_menu():
    """Dibuja el menú principal."""
    pantalla.blit(fondo_menu, (0, 0))
    texto_centrado("Demuestra tus reflejos",150,80)
    dibujar_boton(btn_reaccion,"Modo Reacción")
    dibujar_boton(btn_apunte,"Aim-Training")
    dibujar_boton(btn_dificultad,"Cambiar Dificultad")
    dibujar_boton(btn_puntuaciones,"Puntuaciones")
    txt = FUENTES[36].render(f"Usuario: {usuario}", True, (255,255,255))
    pantalla.blit(txt,(300,70))

def dibujar_espera():
    """Dibuja pantalla de espera antes de reaccionar."""
    dibujar_degradado((20,20,20),(60,60,60))
    texto_centrado("¿PREPARADO?",500,64)
    puntos = int((time.time() - inicio_retraso)*2)%4
    texto_centrado("."*puntos,600,80)

def dibujar_click():
    """Dibuja la pantalla de clic de reacción."""
    dibujar_degradado((150,0,0),(80,0,0))
    texto_centrado("¡YA!",500,100)
    texto_centrado("Pulsa rápido",650,48)

def dibujar_resultado():
    """Dibuja pantalla de resultados de reacción."""
    dibujar_degradado((0,160,100),(0,60,20))
    reaccion = round(tiempo_fin - tiempo_inicio,3)
    texto_centrado("Tiempo de reacción:",400,64)
    texto_centrado(f"{reaccion} segundos",550,80)
    texto_centrado(mensaje,650,48)
    texto_centrado("Click o espacio para reiniciar",750,48)

def dibujar_puntajes():
    """Dibuja la pantalla de puntuaciones."""
    global scroll_y
    dibujar_degradado((10,10,40),(0,0,0))
    y = 100 + scroll_y
    texto_centrado("SCOREBOARD - REACCIÓN",y,64)
    y+=80
    for u,s in obtener_todos_los_puntajes("reaccion"):
        texto_centrado(f"{u} - {round(s,3)} s",y,48)
        y+=60
    y+=80
    texto_centrado("SCOREBOARD - AIM TRAINING",y,64)
    y+=80
    for u,s in obtener_todos_los_puntajes("apunte"):
        texto_centrado(f"{u} - {round(s,2)} pts",y,48)
        y+=60
    texto_centrado("Click o scroll para volver", ALTO-60,48)

# -------------------------------
# Selector dificultad  : SAMU
# -------------------------------
botones_dificultad = []
etiquetas_dificultad = list(DIFICULTADES.keys())
def inicializar_ui_dificultad():
    """Inicializa botones para seleccionar dificultad."""
    global botones_dificultad
    botones_dificultad=[]
    y=300
    for etiqueta in etiquetas_dificultad:
        rect = pygame.Rect(ANCHO//2-150,y,300,70)
        botones_dificultad.append((etiqueta, rect))
        y+=120
inicializar_ui_dificultad()

def dibujar_dificultad():
    """Dibuja pantalla de selección de dificultad."""
    dibujar_degradado((30,30,30),(0,0,0))
    texto_centrado("Selecciona dificultad",200,80)
    for etiqueta, rect in botones_dificultad:
        dibujar_boton(rect,etiqueta)

def manejar_dificultad(evento):
    """Maneja eventos en pantalla de selección de dificultad."""
    global estado, dificultad_actual
    if evento.type == pygame.MOUSEBUTTONDOWN and evento.button==1:
        mx,my = evento.pos
        for etiqueta, rect in botones_dificultad:
            if rect.collidepoint(mx,my):
                dificultad_actual = DIFICULTADES[etiqueta]
                estado = EstadoJuego.MENU
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
        pygame.quit()
        exit()

# -------------------------------
# Entrenamiento de puntería : SAMU MEJORADO CON CONTADOR
# -------------------------------
@dataclass
class EstadisticasApunte:
    """Almacena estadísticas de la sesión de aim training."""
    aciertos: int = 0
    fallos: int = 0
    tiempo_total: float = 0.0
    mejor_tiempo: float = float('inf')
    peor_tiempo: float = 0.0
    
    def registrar_acierto(self, tiempo_reaccion):
        self.aciertos += 1
        self.tiempo_total += tiempo_reaccion
        self.mejor_tiempo = min(self.mejor_tiempo, tiempo_reaccion)
        self.peor_tiempo = max(self.peor_tiempo, tiempo_reaccion)
    
    def registrar_fallo(self):
        self.fallos += 1
    
    def obtener_precision(self):
        total = self.aciertos + self.fallos
        return (self.aciertos / total * 100) if total > 0 else 0
    
    def obtener_tiempo_promedio(self):
        return (self.tiempo_total / self.aciertos) if self.aciertos > 0 else 0

class GestorApunte:
    """
    Gestiona el entrenamiento de puntería con contador de tiempo límite.
    : SAMU - Mejora con temporizador por círculo
    """
    def __init__(self, total_circulos=30, radio=70, tiempo_limite_circulo=3.0):
        self.total_circulos = total_circulos
        self.radio = radio
        self.tiempo_limite_circulo = tiempo_limite_circulo
        self.circulo = None
        self.puntuacion = 0
        self.inicio_circulo = None
        self.activo = False
        self.circulos_clicados = 0
        self.estadisticas = EstadisticasApunte()
        
        # NUEVA MEJORA : SAMU - Definir zonas prohibidas para generación de círculos
        self.zonas_prohibidas = self._calcular_zonas_prohibidas()
    
    def _calcular_zonas_prohibidas(self):
        """
        MEJORA : SAMU
        Calcula las zonas de la pantalla donde NO deben aparecer círculos
        para evitar tapar información importante (contador, estadísticas, etc.)
        
        Retorna una lista de pygame.Rect con las áreas bloqueadas.
        """
        zonas = []
        
        # Zona superior: Barra de progreso y contadores (todo el ancho, altura 400px)
        zonas.append(pygame.Rect(0, 0, ANCHO, 400))
        
        # Zona inferior: Instrucciones (todo el ancho, últimos 120px)
        zonas.append(pygame.Rect(0, ALTO - 120, ANCHO, 120))
        
        # Zona derecha: Panel de estadísticas (350px de ancho, altura media)
        zonas.append(pygame.Rect(ANCHO - 380, 100, 380, 250))
        
        return zonas
    
    def _colisiona_con_zonas_prohibidas(self, rect_circulo):
        """
        MEJORA : SAMU
        Verifica si un círculo colisiona con alguna zona prohibida.
        
        Args:
            rect_circulo: pygame.Rect del círculo a verificar
            
        Returns:
            bool: True si hay colisión, False si está libre
        """
        for zona in self.zonas_prohibidas:
            if rect_circulo.colliderect(zona):
                return True
        return False
    
    def reset(self):
        self.circulo = None
        self.puntuacion = 0
        self.inicio_circulo = None
        self.activo = False
        self.circulos_clicados = 0
        self.estadisticas = EstadisticasApunte()
    
    def iniciar(self):
        self.reset()
        self.circulo = self.generar_circulo()
        self.inicio_circulo = time.time()
        self.activo = True
    
    def generar_circulo(self):
        """
        MEJORA : SAMU
        Genera un círculo en una posición aleatoria que NO tape elementos UI.
        Intenta hasta 50 veces encontrar una posición válida.
        Si no encuentra, coloca en el centro de la zona segura.
        """
        margen = 100
        intentos_maximos = 50
        
        for _ in range(intentos_maximos):
            # Generar posición aleatoria
            x = random.randint(self.radio + margen, ANCHO - self.radio - margen)
            y = random.randint(self.radio + margen, ALTO - self.radio - margen)
            
            # Crear rect del círculo propuesto
            rect_propuesto = pygame.Rect(x - self.radio, y - self.radio, 
                                         self.radio * 2, self.radio * 2)
            
            # Verificar si NO colisiona con zonas prohibidas
            if not self._colisiona_con_zonas_prohibidas(rect_propuesto):
                return rect_propuesto
        
        # Si después de 50 intentos no encontró posición, usar zona segura central
        # Esta es la zona entre las estadísticas y el contador
        x_seguro = ANCHO // 2
        y_seguro = (400 + (ALTO - 120)) // 2  # Centro vertical entre zonas prohibidas
        return pygame.Rect(x_seguro - self.radio, y_seguro - self.radio,
                          self.radio * 2, self.radio * 2)
    
    def obtener_tiempo_restante(self):
        """
        NUEVO : SAMU
        Retorna el tiempo restante para pulsar el círculo actual.
        """
        if not self.inicio_circulo:
            return 0
        transcurrido = time.time() - self.inicio_circulo
        restante = self.tiempo_limite_circulo - transcurrido
        return max(0, restante)
    
    def verificar_timeout(self):
        """
        NUEVO : SAMU
        Verifica si se agotó el tiempo para el círculo actual.
        Retorna True si hay timeout.
        """
        return self.obtener_tiempo_restante() <= 0
    
    def procesar_clic(self, pos):
        """
        Procesa un clic y retorna (acierto, puntos_ganados, terminado)
        """
        if not self.activo:
            return False, 0, False
        
        if self.circulo.collidepoint(pos):
            # Acierto
            tiempo_reaccion = time.time() - self.inicio_circulo
            self.estadisticas.registrar_acierto(tiempo_reaccion)
            
            # Cálculo de puntos con bonificación por velocidad
            puntos_base = max(0, 10 - tiempo_reaccion)
            puntos_totales = round(puntos_base, 2)
            
            self.puntuacion += puntos_totales
            self.circulos_clicados += 1
            
            # Verificar si terminó
            if self.circulos_clicados >= self.total_circulos:
                self.activo = False
                return True, puntos_totales, True
            
            # Generar nuevo círculo
            self.circulo = self.generar_circulo()
            self.inicio_circulo = time.time()
            return True, puntos_totales, False
        else:
            # Fallo
            self.estadisticas.registrar_fallo()
            self.puntuacion = max(0, self.puntuacion - 5)
            return False, -5, False
    
    def procesar_timeout(self):
        """
        NUEVO : SAMU
        Procesa cuando se agota el tiempo sin hacer clic.
        Genera un nuevo círculo y registra como fallo.
        """
        if not self.activo:
            return False
        
        self.estadisticas.registrar_fallo()
        self.puntuacion = max(0, self.puntuacion - 8)  # Penalización mayor por timeout
        
        # Verificar si terminó
        if self.circulos_clicados >= self.total_circulos:
            self.activo = False
            return True
        
        # Generar nuevo círculo
        self.circulo = self.generar_circulo()
        self.inicio_circulo = time.time()
        return False
    
    def obtener_progreso(self):
        """Retorna el progreso actual (0.0 a 1.0)."""
        return self.circulos_clicados / self.total_circulos
    
    def obtener_resumen(self):
        """Retorna un resumen de la sesión."""
        return {
            'puntuacion': int(self.puntuacion),
            'precision': round(self.estadisticas.obtener_precision(), 1),
            'tiempo_promedio': round(self.estadisticas.obtener_tiempo_promedio() * 1000, 0),
            'mejor_tiempo': round(self.estadisticas.mejor_tiempo * 1000, 0) if self.estadisticas.mejor_tiempo != float('inf') else 0,
            'aciertos': self.estadisticas.aciertos,
            'fallos': self.estadisticas.fallos
        }

# Instancia global del gestor : SAMU (ahora con tiempo límite de 3 segundos)
gestor_apunte = GestorApunte(30, 70, tiempo_limite_circulo=3.0)

def iniciar_entrenamiento_apunte():
    """Inicia el entrenamiento de Aim Training."""
    gestor_apunte.iniciar()

def actualizar_apunte(evento):
    """
    Maneja el entrenamiento de puntería con el gestor mejorado.
    : SAMU
    """
    global estado
    if not gestor_apunte.activo:
        return
    
    if evento.type == pygame.MOUSEBUTTONDOWN:
        acierto, puntos, terminado = gestor_apunte.procesar_clic(evento.pos)
        
        if terminado:
            resumen = gestor_apunte.obtener_resumen()
            actualizar_puntuacion_apunte(usuario, resumen['puntuacion'])
            estado = EstadoJuego.MENU
    
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
        pygame.quit()
        exit()

def dibujar_apunte():
    """
    Dibuja pantalla de entrenamiento de puntería con estadísticas y contador.
    : SAMU - Ahora incluye visualización del tiempo restante
    """
    dibujar_degradado((0,0,0),(40,40,40))
    
    # Barra de progreso
    progreso = gestor_apunte.obtener_progreso()
    barra_ancho = ANCHO - 200
    barra_x = 100
    barra_y = 50
    pygame.draw.rect(pantalla, (50,50,50), (barra_x, barra_y, barra_ancho, 30), border_radius=15)
    pygame.draw.rect(pantalla, (0,255,0), (barra_x, barra_y, int(barra_ancho * progreso), 30), border_radius=15)
    
    # Información superior
    texto_centrado(f"Círculos: {gestor_apunte.circulos_clicados}/{gestor_apunte.total_circulos}", 120, 64)
    texto_centrado(f"Puntuación: {round(gestor_apunte.puntuacion, 2)}", 200, 48)
    
    # NUEVO : SAMU - Contador de tiempo restante
    tiempo_restante = gestor_apunte.obtener_tiempo_restante()
    porcentaje_tiempo = tiempo_restante / gestor_apunte.tiempo_limite_circulo
    
    # Color del contador: verde -> amarillo -> rojo según tiempo restante
    if porcentaje_tiempo > 0.6:
        color_tiempo = (0, 255, 0)
    elif porcentaje_tiempo > 0.3:
        color_tiempo = (255, 255, 0)
    else:
        color_tiempo = (255, 0, 0)
    
    # Dibujar contador grande en el centro superior
    fuente_contador = FUENTES[80]
    texto_tiempo = f"{tiempo_restante:.2f}s"
    render_tiempo = fuente_contador.render(texto_tiempo, True, color_tiempo)
    rect_tiempo = render_tiempo.get_rect(center=(ANCHO//2, 280))
    pantalla.blit(render_tiempo, rect_tiempo)
    
    # Barra visual de tiempo restante
    barra_tiempo_ancho = 400
    barra_tiempo_x = ANCHO//2 - barra_tiempo_ancho//2
    barra_tiempo_y = 340
    pygame.draw.rect(pantalla, (50,50,50), (barra_tiempo_x, barra_tiempo_y, barra_tiempo_ancho, 20), border_radius=10)
    pygame.draw.rect(pantalla, color_tiempo, 
                     (barra_tiempo_x, barra_tiempo_y, int(barra_tiempo_ancho * porcentaje_tiempo), 20), 
                     border_radius=10)
    
    # Estadísticas en tiempo real
    stats = gestor_apunte.estadisticas
    precision = stats.obtener_precision()
    tiempo_prom = stats.obtener_tiempo_promedio() * 1000  # a milisegundos
    
    # Panel de estadísticas (esquina superior derecha)
    panel_x = ANCHO - 350
    panel_y = 150
    
    fuente_stats = FUENTES[28]
    texto_stats = [
        f"Precisión: {precision:.1f}%",
        f"Aciertos: {stats.aciertos}",
        f"Fallos: {stats.fallos}",
        f"Tiempo Prom: {tiempo_prom:.0f}ms" if stats.aciertos > 0 else "Tiempo Prom: --"
    ]
    
    for i, texto in enumerate(texto_stats):
        render = fuente_stats.render(texto, True, (255, 255, 255))
        pantalla.blit(render, (panel_x, panel_y + i * 40))
    
    # Dibujar el círculo
    if gestor_apunte.circulo:
        pantalla.blit(imagen_circulo, gestor_apunte.circulo.topleft)
    
    # Instrucciones
    texto_centrado("¡Haz click rápido antes de que se acabe el tiempo!", ALTO - 100, 36)

# -------------------------------
# Bucle principal    : SAMU
# -------------------------------
ejecutando = True
while ejecutando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
            break
        if estado == EstadoJuego.USUARIO:
            actualizar_usuario(evento)
        elif estado == EstadoJuego.MENU:
            actualizar_menu(evento)
        elif estado == EstadoJuego.ESPERANDO:
            actualizar_esperando(evento)
        elif estado == EstadoJuego.CLIC:
            actualizar_click(evento)
        elif estado == EstadoJuego.RESULTADO:
            actualizar_resultado(evento)
        elif estado == EstadoJuego.PUNTUACIONES:
            actualizar_puntajes(evento)
        elif estado == EstadoJuego.SELECCION_DIFICULTAD:
            manejar_dificultad(evento)
        elif estado == EstadoJuego.ENTRENAMIENTO_APUNTE:
            actualizar_apunte(evento)

    # Verifica si terminó el tiempo de espera para iniciar clic
    if estado == EstadoJuego.ESPERANDO:
        if inicio_retraso and time.time()-inicio_retraso >= retraso_espera:
            tiempo_inicio = time.time()
            estado = EstadoJuego.CLIC
    
    # NUEVO : SAMU - Verificar timeout del círculo en modo Aim Training
    if estado == EstadoJuego.ENTRENAMIENTO_APUNTE and gestor_apunte.activo:
        if gestor_apunte.verificar_timeout():
            terminado = gestor_apunte.procesar_timeout()
            if terminado:
                resumen = gestor_apunte.obtener_resumen()
                actualizar_puntuacion_apunte(usuario, resumen['puntuacion'])
                estado = EstadoJuego.MENU

    # Dibujar según estado
    if estado == EstadoJuego.USUARIO:
        dibujar_usuario()
    elif estado == EstadoJuego.MENU:
        dibujar_menu()
    elif estado == EstadoJuego.ESPERANDO:
        dibujar_espera()
    elif estado == EstadoJuego.CLIC:
        dibujar_click()
    elif estado == EstadoJuego.RESULTADO:
        dibujar_resultado()
    elif estado == EstadoJuego.PUNTUACIONES:
        dibujar_puntajes()
    elif estado == EstadoJuego.SELECCION_DIFICULTAD:
        dibujar_dificultad()
    elif estado == EstadoJuego.ENTRENAMIENTO_APUNTE:
        dibujar_apunte()

    pygame.display.update()
    reloj.tick(60)