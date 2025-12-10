
# -------------------------------
# Rutas de imágenes : SAMU
# -------------------------------
RUTA_S10 = "./S10"
fondo_menu = pygame.image.load(os.path.join(RUTA_S10,"Foto2.jpg")).convert()
fondo_menu = pygame.transform.scale(fondo_menu, (ANCHO, ALTO))
fondo_usuario = pygame.image.load(os.path.join(RUTA_S10,"Foto1.jpg")).convert()
fondo_usuario = pygame.transform.scale(fondo_usuario, (ANCHO, ALTO))
imagen_circulo = pygame.image.load(os.path.join(RUTA_S10,"foto3.jpg")).convert_alpha()
imagen_circulo = pygame.transform.scale(imagen_circulo, (140, 140))  # tamaño del círculo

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
# Entrenamiento de puntería : SAMU
# -------------------------------
circulo_apunte = None
puntuacion_apunte = 0
inicio_circulo = None
activo_apunte = False
circulos_clicados = 0
TOTAL_CIRCULOS = 30

def iniciar_entrenamiento_apunte():
    """Inicia el entrenamiento de Aim Training."""
    global circulo_apunte, puntuacion_apunte, inicio_circulo, activo_apunte, circulos_clicados
    puntuacion_apunte = 0
    circulos_clicados = 0
    circulo_apunte = generar_circulo()
    inicio_circulo = time.time()
    activo_apunte = True

def generar_circulo():
    """Genera un círculo aleatorio dentro de la pantalla."""
    radio = 70
    x = random.randint(radio, ANCHO-radio)
    y = random.randint(200+radio, ALTO-100-radio)
    return pygame.Rect(x-radio, y-radio, radio*2, radio*2)

def actualizar_apunte(evento):
    """
    Maneja el entrenamiento de puntería:
    - Clic sobre círculo suma puntos
    - Clic fuera resta puntos
    """
    global circulo_apunte, puntuacion_apunte, inicio_circulo, activo_apunte, circulos_clicados, estado
    if not activo_apunte: return
    if evento.type == pygame.MOUSEBUTTONDOWN:
        mx,my = evento.pos
        if circulo_apunte.collidepoint(mx,my):
            tiempo_reaccion = time.time()-inicio_circulo
            puntos = max(0, round(10-tiempo_reaccion,2))
            puntuacion_apunte += puntos
            circulos_clicados += 1
            if circulos_clicados>=TOTAL_CIRCULOS:
                activo_apunte = False
                actualizar_puntuacion_apunte(usuario,int(puntuacion_apunte))
                estado = EstadoJuego.MENU
            else:
                circulo_apunte = generar_circulo()
                inicio_circulo = time.time()
        else:
            puntuacion_apunte -= 5
            if puntuacion_apunte<0:
                puntuacion_apunte = 0
    if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
        pygame.quit()
        exit()

def dibujar_apunte():
    """Dibuja pantalla de entrenamiento de puntería."""
    dibujar_degradado((0,0,0),(40,40,40))
    texto_centrado(f"Círculos restantes: {TOTAL_CIRCULOS-circulos_clicados}",100,64)
    texto_centrado(f"Puntuación: {round(puntuacion_apunte,2)}",200,48)
    if circulo_apunte:
        pantalla.blit(imagen_circulo, circulo_apunte.topleft)
    texto_centrado("Haz click en el círculo lo más rápido posible",300,48)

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
