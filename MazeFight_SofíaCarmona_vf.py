import os
import json
import random
import pygame
from colorama import init # Se utiliza para colorear el laberinto
init() # activa soporte ANSI en Windows automáticamente
pygame.init()

RESET = "\033[0m"
CMURO = "\033[90m"
CJUGADOR = "\033[92m"
CENEMIGO = "\033[91m"
CSALIDA = "\033[93m"
CHUECO = "\033[97m"

movs = {  #mocimientos con las teclas
    "w": (-1, 0),
    "s": (1, 0),
    "a": (0, -1),
    "d": (0, 1)
}
carpeta = "partidas"

# Clases para las criaturas 
class Criatura:
    """
    Representa una criatura con nombre, energía y ataque, y operaciones básicas. Sirve como clase base para las subclases (Druida, Bárbaro, Guerrero, Clérigo)          
    """
    def __init__(self, nombre, energia, ataque):
        """
        Parámetros:
            nombre (str): nombre de la criatura
            energia (float): puntos de energía iniciales
            ataque (float): valor de ataque        
        """
        self.nombre = nombre
        self.energia = energia
        self.ataque = ataque
        self.huido = False

    def __str__(self):
        """
        Muestra el estado de la criatura durante el juego
        Retorno: str: texto con nombre, energía y ataque.
        """
        return f"{self.nombre} (E:{self.energia}, A:{self.ataque})"

    def atacar(self, otro):
        """
        Realiza un ataque sobre otra criatura, modificando la energía del que recibe el ataque
        Parámetros:otro (Criatura): la criatura que recibe el daño        
        """
        otro.energia -= self.ataque
        print(f"{self.nombre} ataca a {otro.nombre} por {self.ataque}. {otro.nombre}: {otro.energia} E")

    def curar(self, cantidad):
        """
        Permite curarse durante el juego, aumentando la energía
        Parámetros: cantidad (float): puntos de energía a recuperar        
        """
        self.energia += cantidad
        print(f"{self.nombre} recupera {cantidad} E. Ahora: {self.energia} E")

    def entrenar(self, multiplicador):
        """
        Incrementa la fuerza de ataque de la criatura, multiplicándola por un factor
        Parámetros: multiplicador (float): factor multiplicador del ataque        
        """
        self.ataque *= multiplicador
        print(f"{self.nombre} entrena x{multiplicador}. Ataque ahora: {self.ataque}")

    def esta_viva(self):
        """
        Control de fin de vida durante el juego (vivo mientras energía > 0)
        Retorno: bool: True si energia > 0, False en caso contrario
        """
        return self.energia > 0.0

    def guardar_estado(self):
        """
        Usa los atributos básicos (keys) para guardar el estado         
        Retorno: diccionario con keys: clase, nombre, energia, ataque.
        """
        return {"clase": self.__class__.__name__, "nombre": self.nombre, "energia": self.energia, "ataque": self.ataque}

class Druida(Criatura):
    """
    Subclase Druida con bonus de curación, incorporando bonus al curarse
    """
    def __init__(self, nombre, energia, ataque, bonus):
        super().__init__(nombre, energia, ataque)
        self.bonus = bonus

    def __str__(self):
        return f"{self.nombre} (Druida) (E:{self.energia}, A:{self.ataque}, bonus:{self.bonus})"

    def curar(self, cantidad):
        """
        Druida aplica bonus al curarse
        """
        self.energia += cantidad * self.bonus
        print(f"{self.nombre} (Druida) se cura con bonus x{self.bonus}. Ahora: {self.energia} E")

    def guardar_estado(self):
        d = super().guardar_estado()
        d["bonus"] = self.bonus
        return d

class Barbaro(Criatura):
    """
    Subclase Bárbaro: ataca consumiendo energía (necesita >10 para atacar)
    """
    def __init__(self, nombre, energia, ataque):
        super().__init__(nombre, energia, ataque)

    def __str__(self):
        return f"{self.nombre} (Bárbaro) (E:{self.energia}, A:{self.ataque})"

    def atacar(self, otro):
        if self.energia > 10:
            self.energia -= 10
            otro.energia -= self.ataque
            print(f"{self.nombre} (Bárbaro) ataca por {self.ataque}. {otro.nombre}: {otro.energia} E")
        else:
            print(f"{self.nombre} está demasiado débil para atacar!")

class Guerrero(Criatura):
    """
    Subclase Guerrero con weapon como atributo. La fuerz de ataque y la energía consumida dependen del tipo de arma elegida
    """
    def __init__(self, nombre, energia, ataque, weapon):
        super().__init__(nombre, energia, ataque)
        self.weapon = weapon
        self.bonusataque = 0 #inicializa el bonus por atacar con arma

    def __str__(self):
        return f"{self.nombre} (Guerrero:{self.weapon}) (E:{self.energia}, A:{self.ataque})"

    def usar_arma(self): # Ajusta la fuerza de ataque y la energía consumida en función del arma
        if self.weapon == "espada":
            self.bonusataque += 15
            self.energia -= 10
        elif self.weapon == "lanza":
            self.bonusataque += 10
            self.energia -= 5
        elif self.weapon == "arco":
            self.bonusataque += 5
            self.energia -= 2
        print(f"{self.nombre} usa {self.weapon}. (E:{self.energia}, A:{self.ataque + self.bonusataque})")

    def atacar(self, otro):  # Aplica daño = ataque base + bonus_arma en personaje (otro)
        daño = self.ataque + self.bonusataque
        otro.energia -= daño
        print(f"{self.nombre} ataca por {daño}. {otro.nombre}: {otro.energia} E")
        if self.bonusataque:
            self.bonusataque = 0

    def guardar_estado(self):
        d = super().guardar_estado()
        d["weapon"] = self.weapon
        return d

class Clerigo(Criatura):
    """
    Subclase Clérigo: ataca causando daño en función de 'espiritu'
    """
    def __init__(self, nombre, energia, ataque, espiritu):
        super().__init__(nombre, energia, ataque)
        self.espiritu = espiritu

    def __str__(self):
        return f"{self.nombre} (Clérigo) (E:{self.energia}, A:{self.ataque}, espiritu:{self.espiritu})"

    def atacar(self, otro):
        if self.espiritu == 1:
            self.ataque += 5
        elif self.espiritu == 2:
            self.ataque += 10
        otro.energia -= self.ataque
        print(f"{self.nombre} (Clérigo) ataca por {self.ataque}. {otro.nombre}: {otro.energia} E")

    def guardar_estado(self):
        d = super().guardar_estado()
        d["espiritu"] = self.espiritu
        return d

def cargar_criatura(datos):
    """
    Carga las criaturas desde datos y la genera en función del tipo de criatura
    Parámetro: datos (dict): diccionario con la información serializada        
    Retorno: instancia de la criatura correspondiente
    """
    clase = datos.get("clase")
    if clase == "Druida":
        return Druida(datos["nombre"], datos["energia"], datos["ataque"], datos.get("bonus", 1.0))
    if clase == "Barbaro":
        return Barbaro(datos["nombre"], datos["energia"], datos["ataque"])
    if clase == "Guerrero":
        return Guerrero(datos["nombre"], datos["energia"], datos["ataque"], datos.get("weapon", "espada"))
    if clase == "Clerigo":
        return Clerigo(datos["nombre"], datos["energia"], datos["ataque"], datos.get("espiritu", 1))
    return Criatura(datos["nombre"], datos["energia"], datos["ataque"])

# Laberinto
class Laberinto:

    """
    Representa el laberinto. Mantiene el tablero, la posición del jugador, la de la salida y la de los enemigos
    """

    def __init__(self, tablero, pos_jugador, salida):
        """
        Parámetros:
        tablero (lista[lista]): matriz que representa el laberinto
        pos_jugador (lista): posición inicial del jugador (i, j)
        salida (lista): posición de la salida (i, j)
        """
        self.tablero = tablero
        self.pos_jugador = pos_jugador
        self.salida = salida
        self.enemigos = {}

    def dimension(self):
        """
        Retorno: int: número de dimension del tablero o dimension del tablero (siempre es cuadrado)
        """
        return len(self.tablero)
    
    def es_pared(self, pos):
        """
        Comprueba si una posición es pared (1)
        Parámetros:pos: (i, j)
        Retorno: bool: True si es pared y False en caso contrario
        """
        i, j = pos
        return self.tablero[i][j] == 1

    def es_salida(self, pos):
        """
        Comprueba si una posición es la salida (S)
        Parámetros: pos: (i, j)
        Retorno: bool: True si es la salida y False en caso contrario
        """
        i, j = pos
        return self.tablero[i][j] == "S"

    def hay_enemigo(self, pos):
        """
        Indica si hay un enemigo en una posición que recibe como parámetro
        Parámetros: pos: (i, j)
        Retorno: bool True si hay un enemigo y está vivo, False en caso contrario
        """
        return pos in self.enemigos and self.enemigos[pos].esta_viva()

    def mover_jugador(self, nueva_pos):
        """
        Actualiza la posición del jugador en el tablero y en pos_jugador
        Parámetros:nueva_pos: (i, j) destino       
        """
        pi, pj = self.pos_jugador
        ni, nj = nueva_pos
        self.tablero[pi][pj] = 0
        self.tablero[ni][nj] = "P"
        self.pos_jugador = (ni, nj)

    def posiciones_vacias(self):
        """
        Devuelve lista de casillas interiores con 0 (libres) aptas para colocar enemigos
        Retorno: list[]: lista de posiciones vacías (i,j)
        """
        vacias = []
        for i in range(self.dimension()):
            for j in range(self.dimension()):
                if self.tablero[i][j] == 0:
                    vacias.append((i, j)) 
        return vacias

    def guardar_estado(self):
        """
        Prepara el laberinto para guardarlo JSON        
        Retorno: diccionario con tablero, pos_jugador, salida y lista de enemigos
        """
        enemigos_list = []
        for (i, j), cri in self.enemigos.items():
            enemigos_list.append({"pos": [i, j], "cri": cri.guardar_estado()})
        return {"tablero": self.tablero, "pos_jugador": self.pos_jugador, "salida": self.salida, "enemigos": enemigos_list}
    
    def imprimir_pygame(self):
        
        dim = self.dimension()
        tam_celda = 30
        tam_ventana = dim * tam_celda        
        pantalla = pygame.display.set_mode ((tam_ventana, tam_ventana))                                      
        pygame.display.set_caption("Maze Fight")        
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                   pygame.display.quit()   # Cerrar la ventana Pygame                             
        colores = {
            1: (80, 80, 80),      # muro: gris oscuro
            0: (220, 220, 220),   # hueco: gris claro
            "P": (0, 200, 0),     # jugador: verde
            "S": (255, 215, 0),   # salida: amarillo
            "E": (200, 0, 0)      # enemigo: rojo
        }
         
        pantalla.fill((30, 30, 30)) # Dibujar fondo
        for i in range(dim):
            for j in range(dim):
                cel = self.tablero[i][j]  
                color = colores.get(cel, (255, 255, 255)) #selecciono el color correspondiente al contenido de la celda i,j                
                rect = pygame.Rect(j*tam_celda, i*tam_celda, tam_celda, tam_celda)
                pygame.draw.rect(pantalla, color, rect)                
                pygame.draw.rect(pantalla, (40, 40, 40), rect, 1)

        pygame.display.flip()
         
    
    def imprimir(self):
        """
        Imprime el laberinto en pantalla con colores ANSI 
        """
        for fila in self.tablero:
            linea = []
            for cel in fila:
                if cel == 1:
                    linea.append(CMURO + "#" + RESET)
                elif cel == 0:
                    linea.append(CHUECO + "." + RESET)
                elif cel == "P":
                    linea.append(CJUGADOR + "P" + RESET)
                elif cel == "S":
                    linea.append(CSALIDA + "S" + RESET)
                elif cel == "E":
                    linea.append(CENEMIGO + "E" + RESET)
                else:
                    linea.append(str(cel))
            print(" ".join(linea))            
        print()
        self.imprimir_pygame()
   
# Genera el laberinto 
def generar_laberinto(n):
    """
    Genera una tablero NxN
    Parámetros: n (int): tamaño del laberinto (debe estar entre 7 y 15)
    Retorno: Laberinto: tablero, posición inicial del personaje y posición de salida
    """
    if n < 7 or n > 15: 
        n = 7  # Si supera los límites, establece 7 por defecto 
    tablero = []
    for i in range(n):
        fila = []
        for j in range(n):
            if i == 0 or j == 0 or i == n - 1 or j == n - 1:
                fila.append(1)   # bordes: paredes
            else:
                fila.append(0)   # interior: pasillos
        tablero.append(fila) #se queda un tablero de 0 rodeado por paredes de 1
    
    # Añadimos paredes interiores en las posicoones pares.
    pares = []
    for i in range(2, n-2, 2):
    	for j in range(2, n-2, 2):
        	pares.append((i,j))

    for (i,j) in pares:
        tablero[i][j] = 1
    inicio = (1, 1)
    salida = (n - 2, n - 2)
    tablero[inicio[0]][inicio[1]] = "P" #guardamos la posición incial del personaje
    tablero[salida[0]][salida[1]] = "S" #yla posición de la salida
    return Laberinto(tablero, inicio, salida)    

def cargar_laberinto(datos):  
    """
    Carga un Laberinto desde el diccionario datos (JSON)
    Parámetros: datos (dict): estructura con los datos del laberinto
    Retorno: Laberinto
    """
    tablero = datos["tablero"]
    pos_jugador = (datos["pos_jugador"])
    salida = (datos["salida"])
    lab = Laberinto(tablero, pos_jugador, salida)
    for enemigo in datos.get("enemigos", []): #guarda los enemigos recuperados
        i, j = enemigo["pos"]
        cri = cargar_criatura(enemigo["cri"])	
        lab.enemigos[(i, j)] = cri  
    return lab

# Creamos los personajes por defecto 
def personajes_disponibles():
    """
    Crea una lista de personajes disponibles    
    Retorno: list[ Criatura ]: lista de instancias base para jugador o enemigos
    """
    return [
        Druida("Druid", 60, 30, 1.5),
        Barbaro("Barbarian", 40, 45),
        Guerrero("Fighter", 60, 30, "espada"),
        Clerigo("Cleric", 70, 30, 1),
    ]

# Colocamos los enemigos aleatoriamente
def colocar_enemigos(lab, personajes):
    """
    Define la ubicación inicial de enemigos en la partida colocandonos en posiciones libres del laberinto
    Parámetros: 
        lab (Laberinto): laberinto en el que se va a colocar a los enemigos
        personajes (list[ Criatura ]): lista de criaturas a colocar   
    """ 
    huecos = lab.posiciones_vacias() 
    random.shuffle(huecos)  #Para asegurar que los enemigos se colocan en posiciones distintas cada partida, reordenamos la lista
    numenemigos = len(personajes) #un enemigo por cada clase. 
    lab.enemigos = {} 

    #generamos un diccionario con todos los enemigos
    for k in range(numenemigos): 
        pos = huecos[k] # Elige una de las posiciones vacías definidas
        enemigo = cargar_criatura(personajes[k].guardar_estado()) #guarda los datos de cada enemigo
        lab.enemigos[pos] = enemigo  # Agrega al enemigo en el diccionario
        i, j = pos
        lab.tablero[i][j] = "E" # Marcamos la casilla para identificar que hay un enemigo

# Movimiento de enemigos (cada N turnos)
def mover_enemigos(lab, jugador):
    """
    Intenta mover a cada enemigo a una posición adyacente válida identificando si coincide con la posición del jugador
    Parámetros:
        lab (Laberinto): laberinto con su estado actual
        jugador (Criatura): para conocer la posición del jugador y poder detectar encuentros
    Retorno:list[ (pos, Criatura) ]: lista de encuentros (posiciones donde el enemigo coincide con el jugador)
    """
    direcciones = (movs.values())
    nuevos = {}
    encuentros = []
    ocupadas = (lab.enemigos.keys())
    lista_enemigos = (lab.enemigos.items()) 
    tam=len(lab.tablero)

    for item in lista_enemigos: # Recorre todos los enemigos obteniendo su posición (i,j) y su criatura cri
        pos = item[0]      # pos = (i,j)
        cri = item[1]      # enemigo
        i = pos[0]
        j = pos[1]
        posibles = []     
        for d in direcciones:
            ni, nj = i + d[0], j + d[1]  # Calcula la nueva posición candidata (adyacente)          
            cel = lab.tablero[ni][nj]                
            if cel != 1 and ((ni, nj) == lab.pos_jugador or cel == 0): # Si no es pared, y es jugador o vacío, entonces lo guarda como posible movimiento
                posibles.append((ni, nj))

        if posibles: # Si hay opciones válidas se elige una aleatoria y se aplica la lógica de movimiento/encuentro
            elegido = random.choice(posibles) #selecciona un elemento aleatorio de la lista de posiciones posibles
            ni, nj = elegido
            if elegido == lab.pos_jugador:  # Si el elegido es la posición del jugador, se inicia un cambate
                encuentros.append((elegido, cri))
                lab.tablero[i][j] = 0
                lab.tablero[ni][nj] = "E" # La marcamos con posición Enemigo
                nuevos[(ni, nj)] = cri
            else:
                # Si la casilla objetivo no está ya ocupada por un movimiento nuevo ni por un enemigo inicial, movemos al enemigo; en caso contrario lo dejamos en su sitio
                if (ni, nj) not in nuevos and (ni, nj) not in ocupadas:
                    lab.tablero[i][j] = 0
                    lab.tablero[ni][nj] = "E"
                    nuevos[(ni, nj)] = cri
                else:
                    nuevos[(i, j)] = cri
        else:  # Si no hay movimientos válidos, el enemigo permanece en su posición original
            nuevos[(i, j)] = cri

    lab.enemigos = nuevos
    return encuentros

# Guardar y carga las partidas
def listar_guardados():
    """
   Lista, en orden, los archivos guardados existentes en la carpeta
   Retorno:
        list[str]: nombres de los ficheros con las partidas guardadas 
    """    
    return sorted(os.listdir(carpeta))

def guardar_partida(lab, jugador, fichero):
    """
    Guarda el estado actual del laberinto y jugador en JSON para poder recuperar la partida después
    Parámetros:
        lab (Laberinto): estado del laberinto
        jugador (Criatura): estado del jugador
        fichero (str): nombre del fichero donde guardar (dentro de carpeta)
    """
    ruta = os.path.join(carpeta, fichero)
    datos = {"laberinto": lab.guardar_estado(), "jugador": jugador.guardar_estado()}
    with open(ruta, "w") as fh:
        json.dump(datos, fh, indent=2)
    print(f"Partida guardada en {ruta}")

def recuperar_partida(fichero):
    """
    Carga una partida desde JSON para restaurar el estado de una partida anterior
    Parámetros: fichero (str): nombre del fichero de guardado dentro de carpeta
    Retorno: (Laberinto, Criatura): laberinto y jugador recuperados
    """
    ruta = os.path.join(carpeta, fichero)
    if not os.path.exists(ruta):
        raise FileNotFoundError(f"No existe el fichero de guardado: {ruta}")
    with open(ruta, "r") as fh:
        datos = json.load(fh)
    lab = cargar_laberinto(datos["laberinto"])
    jugador = cargar_criatura(datos["jugador"])
    return lab, jugador

# Combate por turnos
def combate_turnos(jugador, enemigo):
    """
    Desarrolla un encuentro entre jugador y enemigo con acciones por turno, permitiendo pelear, entrenar, curarse o intentar huir
    La función termina cuando el encuentro finaliza: jugador huye, o cuando el enemigo o jugador mueren
    Parámetros:
        jugador (Criatura): el personaje controlado por el usuario
        enemigo (Criatura): el enemigo encontrado
    """
    print(f"Tu estado actual es: {jugador}")
    
    encuentro_terminado = False
    while not encuentro_terminado and jugador.esta_viva() and enemigo.esta_viva():
        print("\nOpciones: 1) Pelear   2) Entrenar   3) Curarse   4) Huir")
        opc = int(input("Elige (número): "))
        if opc == 1:
            if isinstance(jugador,Guerrero): #comprueba si es Guerrero para usar usar_arma
                jugador.usar_arma()
            jugador.atacar(enemigo)
            if not enemigo.esta_viva():
                print(f"¡Has derrotado a {enemigo.nombre}!")
                encuentro_terminado = True
            else:
                if isinstance(enemigo,Guerrero):
                    enemigo.usar_arma()
                if enemigo.energia < 15:  # Si tiene la energía baja, < 15, se cura para incrementarla en + 20 
                    enemigo.energia +=  20
                    print(f"{enemigo.nombre} se cura y recupera 20 de energía. Ahora tiene {enemigo.energia}E.")  
                else: # El ordenador decide en base a un número aleatorio si entrena (40% probabilidad) o ataca (60% probabilidad)
                    prob = random.randint(1, 10)
                    print("prob", prob)
                    if random.random () < 0.5:
                        enemigo.ataque *= 1.5
                        print(f"{enemigo.nombre} se entreba. Ahora su fuerza de ataque es {enemigo.ataque}.")  
                    else:
                        enemigo.atacar(jugador)

            if not jugador.esta_viva():
                    print("Oh no! Has perdido el combate y no has podido salir del laberinto.")
                    encuentro_terminado = True
        elif opc== 2:
            mult = float(input("Multiplicador de entrenamiento (ej. 1.2): "))
            try:
                jugador.entrenar((mult))
            except Exception:
                print("Entrada inválida.")
            if enemigo.esta_viva():
                enemigo.atacar(jugador)
                if not jugador.esta_viva():
                    encuentro_terminado = True
        elif opc== 3:
            cant = float(input("Cantidad a curar (ej. 10): "))
            try:
                jugador.curar((cant))
            except Exception:
                print("Entrada inválida.")            
            if enemigo.esta_viva():
                enemigo.atacar(jugador)
                if not jugador.esta_viva():
                    encuentro_terminado = True
        elif opc== 4:
            if random.random() < 0.5: # 50% de posiblidades de poder huir
                print("Has huido con éxito.")                
                encuentro_terminado = True                
            else:
                print("Huir falló. El enemigo ataca.")
                enemigo.atacar(jugador)
                if not jugador.esta_viva():
                    encuentro_terminado = True
        else:
            print("Opción inválida. Elige 1, 2, 3 o 4")
    print("Fin del encuentro.")

# Menús y flujo principal
def solicitar_entero(prompt, defecto):
    """
    Solicita un entero al usuario con valor por defecto
    Parámetros:
        prompt (str): texto a mostrar al usuario
        defecto (int): valor por defecto si entrada vacía o inválida
    Retorno: int: valor introducido o defecto
    """
    val = int(input(f"{prompt} [{defecto}]: "))
    if val == "":
        return defecto
    try:
        return (val)
    except Exception:
        print("Entrada inválida. Se toma el valor por defecto.")
        return defecto #cuando se escoje una opción no válida se toman los valores por defecto (Ej:N=7)

def elegir_personaje_disponible(personajes):
    """
    Presenta lista de personajes y permite elegir uno de ellos
    Parámetros: personajes (list[ Criatura ]): lista de opciones disponibles
    Retorno: Criatura: pers	onaje elegido (o primer personaje por defecto)
    """
    print("Personajes disponibles:")
    p = 0
    for personaje in personajes: # mostramos el personaje y su número asociado
        p += 1
        print(f"{p}) {personaje}")        
    sel = int(input(f"Elija personaje (número): "))
    if sel == "":
        return personajes[0]
    try:
        i = (sel) - 1
        if 0 <= i < len(personajes):
            return personajes[i]
    except Exception:
        print("Debes introducir un número válido.")
    print("Selección inválida. Seleccionado el primer personaje.")
    return personajes[0]

def menu_principal():
    """
    Menú principal, con las opciones disponibles: nueva partida, cargar partidas guardadas y salir
    """
    salir = False    
    while not salir:
        print("\n=== MAZE FIGHT ===")
        print("1) Nueva partida")
        print("2) Cargar partida guardada")        
        print("3) Salir")
        opc = int(input("Elige opcion: "))
        if opc== 1:
            nueva_partida()
        elif opc== 2:
            cargar_partidas()        
        elif opc== 3:
            print("Saliendo. ¡Hasta la próxima!")
            salir = True
        else:
            print("Opción no válida. Elige 1, 2 o 3")

def nueva_partida():
    """
   Configura e inicia una nueva partida: tamaño laberinto, intervalo enemigos, elección de personaje y fichero
    """
    n = solicitar_entero("Tamaño del laberinto (N x N, Mínimo N = 7, Máximo N = 15", 7)
    intervalo_enemigo = solicitar_entero("Cada cuántos turnos se moverán los enemigos", 2)
    lab = generar_laberinto(n)
    personajes = personajes_disponibles()
    lista_enemigos = []
    for p in personajes:#Creamos una lista de enemigos a partir de la clase Criatura
        estado=p.guardar_estado()  
        enemigo = cargar_criatura(estado) #prepara enemigo para poder guardarlo
        lista_enemigos.append(enemigo)    
    colocar_enemigos(lab, lista_enemigos)
    jugador = elegir_personaje_disponible(personajes)
    nomjug = str(input("Elige un nombre para tu personaje: ")) #Elegir nombre del personaje 
    jugador.nombre= nomjug
    if isinstance(jugador,Guerrero):
        print("Puedes elegir arma para ", nomjug, ":") 
        arma = int(input("1)Espada(+15 de daño y -10 de energía). 2)Lanza(+10 de daño y -5 de energía) 3)Arco(+5 de daño y -2 de energía) :"))
        if arma == 1: 
            jugador.weapon = "espada"
        elif arma == 2:
            jugador.weapon = "lanza"
        elif arma == 3:
            jugador.weapon = "arco"
    fichero = str(input("Nombre del fichero para guardar (ej. partida1.json). Dejar vacío: partida_auto.json: "))
    if fichero == "":
        fichero = "partida_auto.json"
    loop_juego(lab, jugador, fichero, intervalo_enemigo)

def cargar_partidas():
    """
    Muestra las partidas guardadas y permite cargar una
    """
    archivos = listar_guardados()
    continuar = True
    elegido = None

    if not archivos:
        print("No hay partidas guardadas")
        continuar = False
    else:    
        print("Partidas guardadas disponibles:")
        for p in range(len(archivos)):
            print(f"{p+1}) {archivos[p]}")        
        sel = int(input("Elige partida guardada: "))
       
        try:
            i = (sel) - 1
            if 0 <= i < len(archivos):
                elegido = archivos[i]
            else:
                print("Selección inválida. Operación cancelada.")
                continuar = False
        except Exception:
            print("Selección inválida. Operación cancelada.")
            continuar = False     

    lab = None
    jugador = None
    if continuar and elegido is not None:
        try:
            lab, jugador = recuperar_partida(elegido)
        except Exception as e:
            print("Error al cargar:", e)
            continuar = False

    if continuar and lab is not None and jugador is not None:
        intervalo_enemigo = solicitar_entero("Cada cuántos turnos se moverán los enemigos al cargar", 2)
        loop_juego(lab, jugador, elegido, intervalo_enemigo)

# Movimiento del jugador y ciclo principal
def mover_usuario(lab, jugador):
    """
    Realiza el movimiento del jugador según entrada y teniendo en cuenta las paredes, salida y encuentros con enemigos
    Parámetros:
        lab (Laberinto): laberinto actual
        jugador (Criatura): jugador    
    Retorno: int: 0 si cancela, 1 si la acción de mover no es válida y no consume turno, 2 si el personaje muere, 3 si realiza el movimiento y continúa la partida, 4 si llega a la posición de salida
    """
    lab.imprimir()
    print("Mover: w(arriba)/a(izda.)/s(abajo)/d(drcha.) o x para cancelar")
    mov = str(input("Movimiento (letra): ").lower())
    if mov == "x": #para cancelar la acción
        return 0
    if mov not in movs:        
        return 1 #si la opción no es valida
    di, dj = movs[mov]
    pi, pj = lab.pos_jugador
    ni, nj = pi + di, pj + dj #nuevas coordenadas de jugador
    if lab.es_pared((ni, nj)):
        print("Has chocado contra una pared. Pierdes 1 punto de energía")
        jugador.energia -= 1.0        
        if not jugador.esta_viva():
            print("Tu energía ha llegado a 0")
            return 2 #si el jugador muere    
        return 3 #si el jugador se meueve (pared)
    if lab.es_salida((ni, nj)):
        lab.mover_jugador((ni, nj))
        print("¡Has llegado a la salida! Victoria.")
        lab.imprimir()
        return 4 #si la nueva posición es salida
    destino = (ni, nj)
    if lab.hay_enemigo(destino):
        enemigo = lab.enemigos[destino]
        print(f"Te has cruzado con {enemigo.nombre} en la posición {destino}. Estado: {enemigo}.")        
        combate_turnos(jugador, enemigo)
        if not enemigo.esta_viva():
            lab.mover_jugador(destino)
            print(f"{enemigo.nombre} ha muerto y la posición queda libre.")
            lab.enemigos.pop(destino) #para quitar al enemigo de la lista de enemigos
            lab.mover_jugador((ni, nj))            
            return 3 #si el jugador se mueve (enemigo)
        else:
            if not jugador.esta_viva():                
                lab.tablero[pi][pj] = 0  # Dejamos vacía la posición del jugador
                return 2
            else:
                if jugador.huido:
                    lab.tablero[pi][pj] = "P"
                    jugador.huido=False
                    return 3
    else:
        lab.mover_jugador(destino)
        print(f"Te has movido a {destino}.")
        return 3 #si el jugador se mueve (posición libre)

def menu_opciones(lab, jugador, fichero): 
    """
    Menú de acciones para el personaje y el estado de la partida (entrenar, curar, ver estado, guardar, volver)
    Parámetros:lab (Laberinto), jugador (Criatura), fichero (str) nombre de fichero actual para guardar
    """
    volver = False
    while not volver:
        print("\nOpciones fuera de combate:")
        print("1) Entrenar")
        print("2) Curarse")
        print("3) Ver estado")
        print("4) Guardar")
        print("5) Volver")
        cmd = int(input("Elige opción: "))
        if cmd == 1:       
            mult = float(input("Multiplicador de entrenamiento (ej. 1.2): "))
            try:
                jugador.entrenar((mult))
            except Exception:
                print("Entrada inválida.")
        elif cmd== 2:
            cant = float(input("Cantidad a curar (ej. 10): "))
            try:
                jugador.curar((cant))
            except Exception:
                print("Entrada inválida.")
        elif cmd== 3:
            print("=== Estado del jugador ===")
            print(jugador)
        elif cmd== 4:
            guardar_partida(lab, jugador, fichero)
        elif cmd== 5:
            volver = True
        else:
            print("Opción no reconocida. Usa 1, 2, 3, 4, o 5 ")

def loop_juego(lab, jugador, fichero, intervalo_enemigo):
    """
    Bucle principal de la partida: gestiona turnos, entrada del jugador, movimiento de enemigos y auto guardado. Termina cuando el jugador sale, muere o el usuario decide volver al menú principal
    Parámetros:
        lab (Laberinto): laberinto en juego
        jugador (Criatura): jugador
        fichero (str): nombre del fichero para guardar la partida
        intervalo_enemigo (int): cada cuántos turnos se moverán los enemigos
    """
    jugando = True
    turno = 1    
    guardar_partida(lab, jugador, fichero)  # autoguardado inicial

    while jugando and jugador.esta_viva():        
        print(f"\n-- Turno {turno} --")
        print(f"Jugador: {jugador} | Posición: {lab.pos_jugador}")
        lab.imprimir()        
        op = int(input("Opción: \n1) Opciones fuera  de combate  \n2) Mover  \n3) Guardar \n4) Salir: "))
        if op == 1:
            menu_opciones(lab, jugador, fichero)
        elif op == 2:
            movimiento = mover_usuario(lab, jugador) 
            if movimiento==1:
                print("Movimiento inválido.")            
            elif movimiento== 2:                             
                jugando = False
            elif movimiento == 4:    
                print("Has salido del laberinto. ¡Enhorabuena!")                
                jugando = False
            else: # Si el movimiento es 3, sigue jugando e incrementa el turno
                turno += 1 
        elif op ==3:
            guardar_partida(lab, jugador, fichero)
        elif op == 4:            
            guardar_partida(lab, jugador, fichero) # Sale, guardando la partida y vuelve al menú principal            
            jugando = False
        else:
            print("Comando no reconocido. Usa 1/menu, 2/mover, 3/guardar, 4/salir.")

        # Mover enemigos según intervalo (si la partida sigue)
        if jugando and intervalo_enemigo > 0 and (turno % intervalo_enemigo) == 0: #para ver cuando le toca al mounstruo moverse
            print(f"\nMoviendo enemigos (turno {turno}).")
            encuentros = mover_enemigos(lab, jugador)
            turno += 1
            for pos, enemigo in encuentros:
                print(f"¡Un enemigo se ha encontrado contigo en {pos}: {enemigo}!")
                combate_turnos(jugador, enemigo)
                if not enemigo.esta_viva() and pos in lab.enemigos :
                        lab.enemigos.pop(pos) #Eliminamos el enemigo de la lista
                        lab.tablero[pos[0]][pos[1]] = "P" # Recuperamos la casilla para la posición del personaje

                elif not jugador.esta_viva():
                        print("Fin de la partida: ", jugador.nombre, "has muerto por un encuentro con un enemigo y no has podido salir del laberinto.")
                        jugando = False
                        
    if not jugador.esta_viva():        
        lab.imprimir()
    print("Volviendo al menú principal.")    

# Inicio del programa
os.makedirs(carpeta, exist_ok=True) #si no existe, crea la carpeta en la que guardar las partidas 
print("Bienvenido a Maze Fight")
menu_principal()