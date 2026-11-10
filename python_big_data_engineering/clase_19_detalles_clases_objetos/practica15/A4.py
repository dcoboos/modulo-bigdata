import math


class Documento:
    STOPWORDS = {
        "el", "la", "los", "las", "de", "del", "en", "y", "a",
        "un", "una", "por", "para", "con", "que", "se", "al",
        "es", "lo", "mi", "tengo", "hay", "cuántos", "cuántas",
        "cuál", "cómo"
    }

    def __init__(self, id_doc, titulo, texto):
        self.id_doc = id_doc
        self.titulo = titulo
        self.texto = texto

    def terminos(self):
        texto_limpio = self.texto.lower()

        for signo in ".,;:¿?¡!()":
            texto_limpio = texto_limpio.replace(signo, " ")

        frecuencias = {}

        for palabra in texto_limpio.split():
            if palabra not in self.STOPWORDS:
                frecuencias[palabra] = frecuencias.get(palabra, 0) + 1

        return frecuencias

    def __repr__(self):
        return f"Documento({self.id_doc}: {self.titulo})"


class IndiceDocumental:
    def __init__(self):
        self.__documentos = {}

    def __iadd__(self, documento):
        self.__documentos[documento.id_doc] = documento
        return self

    def __len__(self):
        return len(self.__documentos)

    def __contains__(self, id_doc):
        return id_doc in self.__documentos

    @staticmethod
    def similitud(v1, v2):
        if not v1 or not v2:
            return 0.0

        producto = sum(
            frecuencia * v2.get(termino, 0)
            for termino, frecuencia in v1.items()
        )

        norma1 = math.sqrt(sum(valor ** 2 for valor in v1.values()))
        norma2 = math.sqrt(sum(valor ** 2 for valor in v2.values()))

        if norma1 == 0 or norma2 == 0:
            return 0.0

        return producto / (norma1 * norma2)

    def buscar(self, consulta, k=2, umbral=0.1):
        terminos_consulta = Documento("TEMP", "", consulta).terminos()
        resultados = []

        for documento in self.__documentos.values():
            puntuacion = self.similitud(
                terminos_consulta,
                documento.terminos()
            )

            if puntuacion > umbral:
                resultados.append((documento, puntuacion))

        resultados.sort(key=lambda resultado: resultado[1], reverse=True)

        return [
            (documento, round(puntuacion, 3))
            for documento, puntuacion in resultados[:k]
        ]


class AsistenteRAG:
    def __init__(self, indice, instrucciones):
        self.indice = indice
        self.instrucciones = instrucciones

    def construir_prompt(self, pregunta, k=2):
        resultados = self.indice.buscar(pregunta, k=k)

        if resultados:
            contexto = "\n".join(
                f"[{documento.id_doc}] {documento.texto}"
                for documento, puntuacion in resultados
            )
        else:
            contexto = "(sin documentos relevantes)"

        return (
            f"SISTEMA: {self.instrucciones}\n"
            f"CONTEXTO: {contexto}\n"
            f"PREGUNTA: {pregunta}"
        )

    def fuentes(self, pregunta, k=2):
        return [
            documento.id_doc
            for documento, puntuacion in self.indice.buscar(pregunta, k=k)
        ]