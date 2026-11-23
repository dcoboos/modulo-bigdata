# Apex · Resultados MotoGP

Web estática en HTML, CSS y JavaScript. Abre `index.html` en un navegador o utiliza Live Server de VS Code. No requiere instalar dependencias ni compilar.

Incluye selector de gran premio, carrera/Sprint, podio, tabla y búsqueda por piloto, dorsal o equipo (sin distinguir acentos). Diseño adaptable y navegación mediante teclado.

## Datos

Instantánea consultada el **21 de noviembre de 2026**. No se actualiza automáticamente.

- **Qatar, 8 de noviembre:** clasificación de carrera y Sprint tal como la publica [Race Results](https://raceresultsapp.com/motogp-results). La tabla puede no incluir todos los inscritos; se conserva la cobertura publicada.
- **Malasia, 1 de noviembre:** podio de carrera y Sprint desde [MotoRaceLab](https://motoracelab.com/en/events/2026-mal/). Los tiempos no recogidos se indican con `—`; no se inventan valores.
- [Resultados oficiales de MotoGP](https://www.motogp.com/es/gp-results) para contrastar futuras carreras.

Los datos están en `app.js`, dentro de `riders` y `races`. Para añadir carreras, incorpora un objeto con sus fechas, fuente y resultados. Cada resultado contiene `[idPiloto, tiempoODiferencia, puntos]`. El primer elemento de `races` es el más reciente.

La web funciona sin conexión con fuentes tipográficas de respaldo. Google Fonts requiere conexión para cargar Inter y Barlow Condensed. La ilustración del circuito es decorativa y no representa un trazado oficial.

Proyecto independiente sin afiliación a MotoGP, Dorna ni los equipos.
