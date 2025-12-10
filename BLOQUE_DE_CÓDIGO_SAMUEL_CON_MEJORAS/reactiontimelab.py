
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