# Clase Padre 1: Héroe Volador
class HeroeVolador:
    def __init__(self):
        print("Poder: Capacidad de Volar!")

    def volar(self):
        return "Estoy volando por el cielo."

# Clase Padre 2: Héroe Lanzador de Telarañas
class HeroeTelarana:
    def __init__(self):
        print("Poder: Capacidad de Lanzar Telarañas!")

    def lanzar_telarana(self):
        return "¡Zas! Telaraña lanzada."

# Clase Hija: Nuestro Súper Héroe con doble poder
# Hereda de HeroeVolador Y HeroeTelarana
class SúperHeroeCombinado(HeroeVolador, HeroeTelarana):
    def __init__(self, nombre):
        # Llamar a los constructores de las clases padre
        # En herencia múltiple, se llama el constructor de la primera clase listada
        super().__init__() # Llama al __init__ de HeroeVolador en este caso
        HeroeTelarana.__init__(self) # Debemos llamar explícitamente al otro constructor si tiene uno.

        self.nombre = nombre
        print(f"¡{self.nombre} ha nacido con poderes combinados!")

    def presentarse(self):
        return f"Hola, soy {self.nombre} y tengo poderes de volar y lanzar telarañas."

# --- Demostración de la Herencia Múltiple ---

# Creamos una instancia de nuestro Súper Héroe Combinado
mi_super_heroe = SúperHeroeCombinado("Capitán Combinado")

print(f"\n{mi_super_heroe.presentarse()}")
print(f"¡Mira, puede! {mi_super_heroe.volar()}")
print(f"¡Y también puede! {mi_super_heroe.lanzar_telarana()}")

print("\n--- Salida Esperada ---")
print("Poder: Capacidad de Volar!")
print("Poder: Capacidad de Lanzar Telarañas!")
print("¡Capitán Combinado ha nacido con poderes combinados!")
print("Hola, soy Capitán Combinado y tengo poderes de volar y lanzar telarañas.")
print("¡Mira, puede! Estoy volando por el cielo.")
print("¡Y también puede! ¡Zas! Telaraña lanzada.")