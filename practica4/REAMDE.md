## PRÁCTICA 4
### PASO 1. 
#### Primero abrimos la calculadora de azure y calculamos que coste mensual tendrá mi maquina virtual creada con las especificaciones asignadas en la práctica
![VM](images/vm72.png)
![MD](images/md72.png)
![IP](images/ip72.png)
#### A continuación exportamos tabla de coste de estimaciones.
![Estimacion](images/exportedestimate.png)
### PASO 2.
#### Ahora creamos el grupo de recursos con su nombre y tag correspondientes
![Resource Group](images/creacionResourceGroupTags.png)
### PASO 3. 
#### Creamos un budget seleccionando el scope de nuestro grupo de recurso. Poniendo de budget 2 euros y luego las alertas 50%,80%,100% para Actual y el 100% en Forecasted
![Creación Budget](images/creacionBudget.png)
### PASO 4. 
#### Creamos la VM con las caracteristicas especificadas en la práctica.
![Creación VM_foto1](images/creacionVMAzure.png)
![Creación VM_foto2](images/creacionVMAzure2.png)
### En la práctica me he encontrado un problema, no he podido crear la VM exacta que pedía el ejericio debido a que la subscripión asociada a mi cuenta de Azure no tiene permisos para la región West Europe que es la región que pide la práctica que usemos. Por lo cual, he elegido la región de Austria y el tamaño de la VM más barato que he podido para que la estimación de costes no varie tanto. El autoshutdown no dejaba habilitarlo por lo que la VM no se apaga automaticamente
![Nueva VM1](images/creacionVM1.png)
![Nueva VM2](images/creacionVM2.png)
![Nueva VM3](images/creacionVM3.png)
![Nueva VM4](images/creacionVM4.png)
## PASO 5.
#### Pasado 1 día revisamos los costes que hemos generado.
![Costesdia1](images/costesdia1.png)
### Costes group by resource
![Group by resource](images/costesgroupbyresource.png)
### Costes group by meter
![Group by meter](images/costegroupbymeter.png)
### Costes dially y column(group)
![Group by dially](images/costesdially.png)
### Costes tag
![Group by tag](images/costestag.png)
## PASO 6. Sección 9 — Experimento: apagar no es lo mismo que desasignar
### Apagamos la máquina virtual
![Apagamos VM](images/stopVM.png)
### PREGUNTA DE LA PRÁCTICA SECCIÓN 9: ¿Se cumplió la predicción que hiciste en la Sección 5?
#### No puedo responder de forma certera a la pregunta ya que he tenido que hacer la práctica con otra VM distinta a la elegida por la práctica. Pero viendo los datos del primer día que me ha dado el cost analysis puedo decir que los datos están bien ya que como podemos observar los gastos se dividen por VM,Disk,IP y aunque la VM sea distinta lo que mas consume es la VM, luego el disco y luego la IP.
### Tras 3 días volvemos a revisar los costes
## Responde:

1. ¿Qué medidor baja cuando la VM está desasignada?

Baja el medidor del coste de la VM ya que la apagué y como podemos observar en la imagen que dejo debajo de las respuestas, en el último día la VM no generó coste

2. ¿Qué medidores siguen generando coste?

Siguen teniendo coste los medidores de IP  y de Disk

3. Si un compañero deja 20 VMs apagadas desde el sistema operativo durante un fin de semana, ¿qué está pagando DataNova?

Los servicios 

4. ¿Qué acción garantizaría que **ningún** medidor siga cobrando?

Eliminar el recurso (o el Grupo de Recursos)
![Diagrama de costes 3 dia](images/costes3dia.png)

### PREGUNTA DE LA PRÁCTICA SECCIÓN 10:
Responde:

1. ¿Qué escenario de la Sección 3 se parece más a lo que realmente ocurrió?

Se aproxima al escenario en el que la máquina virtual se mantuvo encendida durante la mayor parte del tiempo activo del ejercicio (especialmente los días 21 y 22 de septiembre), concentrando la mayor parte del gasto en la potencia de cómputo (Compute Hours), complementado por la reserva contínua de la IP pública y el disco.

2. ¿Qué componente se desvió más de lo estimado? ¿Por qué?

En importe absoluto: El Cómputo de la VM (~€0.25 de €0.50), debido a que la VM permaneció encendida durante más horas continuadas de las previstas inicialmente en el laboratorio.

En importe relativo / insospechado: La IP Pública (~€0.14), ya que suele considerarse de coste insignificante o gratuito en estimaciones iniciales, pero Azure la tarifica por horas de reserva independientemente del tráfico consumido.

3. ¿Algún coste no estaba en tu estimación?

El coste de la IP pública ha generado algo más de gasto de lo esperado.

4. Si DataNova tuviera que mantener este servidor para 10 analistas durante un mes, 8 horas al día y 22 días, ¿qué coste estimarías con los datos reales que has obtenido?

Cómputo (176 horas de uso):$$176 \text{ h} \times €0.018/\text{h} \approx €3.17$$Disco Managed SSD (30 días completos / 720 h):$$\text{Cuota fija mensual} \approx €6.00$$IP Pública (30 días completos / 720 h):$$720 \text{ h} \times €0.004/\text{h} \approx €2.88$$

## Último paso.

#### Para que los recursos ya no generen ningún tipo de costo, tenemos que hacer limpieza por lo que borramos el grupo de recurso
![Borramos group resource](images/borrargroupservice.png)

#### Comprobamos mediante el portal All Resources que el grupo de recurso está correctamente borrado observando que en el apartado Tags no salga mi Tag Project = Practica04
![All resources](images/allresourcestag.png)

#### Borramos el budget de la practica
[Borrar Budget](images/borradobudget.png)

## SECCIÓN 13. EJERCICIO FINAL  
Respuestas

1. ¿Qué alertas se habrán activado con umbrales Actual 50 %, 80 %, 100 % y Forecasted 100 %?

Actual 50 % (25 €): NO (Actual Cost es 22 €).

Actual 80 % (40 €): NO.

Actual 100 % (50 €): NO.

Forecasted 100 % (50 €): SÍ (Forecasted Cost proyecta 68 €, superando el 100 % del presupuesto de 50 €).

2. ¿Por qué el Forecasted Cost es tan superior al Actual Cost?

El Forecasted Cost (68 €) proyecta el gasto mensual tomando como referencia el gasto acumulado en los primeros 10 días (22 €) y asumiendo un consumo lineal constante para los 20 días restantes.

Dado que 3 máquinas están en estado Stopped (no deallocated), Azure continúa cobrando la tarifa completa de cómputo. El algoritmo de estimación asume que los recursos seguirán acumulando horas de cómputo al mismo ritmo durante todo el mes.

3. ¿Qué parte del gasto de las 3 VMs detenidas se podría eliminar sin borrarlas?

Se elimina el coste de Cómputo (CPU y RAM).

Para lograrlo, las máquinas deben pasar al estado Stopped (Deallocated) ejecutando la detención desde el portal de Azure, CLI o PowerShell. Esto libera los recursos de cómputo asignados sin eliminar los discos de almacenamiento ni las IP públicas asociadas.

4. Ordena estas acciones de mayor a menor impacto en el ahorro inmediato:

[ 1 ] Desasignar las 3 VMs detenidas. (Detiene inmediatamente el cobro de cómputo de 3 máquinas inactivas).

[ 2 ] Configurar apagado automático en las 5 VMs. (Evita que las VMs activas acumulen coste en horarios no laborales).

[ 3 ] Cambiar los discos de Premium SSD a Standard SSD. (Reduce el coste fijo recurrente del almacenamiento persistente).

[ 4 ] Eliminar las IP públicas que no se usan. (Elimina el coste recurrente por hora de reserva de direcciones IP).

[ 5 ] Añadir Tags a todos los recursos. (Sin impacto directo en la reducción de coste).

5. ¿Cuál de las acciones anteriores no ahorra dinero pero es imprescindible para analizarlo?

Añadir Tags a todos los recursos.

Los Tags (etiquetas) no modifican el importe facturado, pero son la herramienta fundamental de gobernanza para imputar costes por departamento, proyecto o entorno dentro de Cost Analysis.