# Nuestro plano general para cualquier animal
class Animal:
    def hacer_sonido(self):
        # Este es un sonido genérico, cada animal lo cambiará
        pass

# Nuestro plano para perros
class Perro(Animal): # Perro es un tipo de Animal
    def hacer_sonido(self):
        return "¡Guau! ¡Guau!"

# Nuestro plano para gatos
class Gato(Animal): # Gato es un tipo de Animal
    def hacer_sonido(self):
        return "¡Miau! ¡Miau!"

# Nuestro plano para patos
class Pato(Animal): # Pato es un tipo de Animal
    def hacer_sonido(self):
        return "¡Cuac! ¡Cuac!"

# --- Demostración del Polimorfismo ---

# Creamos algunos animales (instancias)
mi_perro = Perro()
mi_gato = Gato()
mi_pato = Pato()

# Los ponemos todos en una lista, ¡sin importar el tipo exacto!
animales_en_el_zoo = [mi_perro, mi_gato, mi_pato]

print("--- El botón mágico para hacer sonidos ---")

# Ahora, recorremos la lista y le decimos a cada animal: "¡Haz tu sonido!"
# No necesitamos saber si es un perro, gato o pato.
# Cada uno sabe cómo responder a 'hacer_sonido'.
for animal in animales_en_el_zoo:
    print(f"El animal hace: {animal.hacer_sonido()}")

print("\n--- Salida Esperada ---")
print("El animal hace: ¡Guau! ¡Guau!")
print("El animal hace: ¡Miau! ¡Miau!")
print("El animal hace: ¡Cuac! ¡Cuac!")