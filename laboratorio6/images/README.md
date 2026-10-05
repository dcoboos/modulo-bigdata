## LABORATORIO 6

### PASO 1. Aprovisionar una base de datos Azure SQL

1. Ve al centro de Azure SQL e inicia sesión con tu cuenta de Azure si se te solicita. En el panel de Azure SQL Database , selecciona Mostrar opciones y, a continuación, selecciona Crear base de datos SQL .
2. En la pestaña "Conceptos básicos" de la página "Crear base de datos SQL" , complete la información requerida:
3. Deje la opción " Desea utilizar el grupo elástico de SQL" configurada en No.
4. Entorno de carga de trabajo , seleccione Desarrollo . Esto configura la computación como servidor sin servidor de propósito general con pausa automática habilitada, que es la opción de pago más económica.
5. En Computación + almacenamiento , seleccione Configurar base de datos . Cambie el nivel de servicio a Hiperescala y el nivel de computación a Sin servidor . Seleccione Aplicar para confirmar.
6. En Redundancia de almacenamiento de respaldo , seleccione Almacenamiento de respaldo con redundancia local .
7. Seleccione Siguiente: Redes .
8. En la pestaña Redes , en Método de conectividad , seleccione Punto final público .
9. En las reglas del firewall , configure Permitir que los servicios y recursos de Azure accedan a este servidor en Sí y Agregar la dirección IP del cliente actual en Sí .
10. Seleccione Siguiente: Seguridad y, a continuación, seleccione Siguiente: Configuración adicional .
En la pestaña Configuración adicional , en Origen de datos , seleccione Usar datos existentes como Muestra para crear la base de datos de muestra AdventureWorksLT. Seleccione Aceptar cuando se le solicite confirmación.
11. Seleccione Revisar + crear , revise la configuración y, a continuación, seleccione Crear .
Espere a que finalice la implementación y, a continuación, acceda al nuevo recurso de Azure SQL Database.

![Paso1]()