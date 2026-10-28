# LABORATORIO 2

### Limitación en la creación de un clúster en Azure Databricks

Durante la práctica se intentó configurar un clúster de procesamiento en Azure Databricks utilizando Databricks Runtime 18 LTS, Apache Spark 4.1.0 y una máquina virtual de tipo `Standard_DC4as_v5`, con 4 vCPU y 16 GB de memoria RAM, mediante una configuración de nodo único (*Single Node*).

Sin embargo, durante el proceso de configuración, la plataforma mostró una advertencia indicando que la cuenta podría no disponer de suficientes núcleos de CPU para iniciar el clúster.

Esta situación está relacionada con las cuotas de recursos computacionales establecidas por Microsoft Azure para cada suscripción. Azure limita el número de CPU virtuales que pueden utilizarse simultáneamente, tanto por región como por familia de máquinas virtuales.

En este caso, la advertencia indica una posible insuficiencia de cuota para aprovisionar la máquina virtual seleccionada. Esta limitación depende de los recursos autorizados para la suscripción de Azure y no necesariamente de un error en la configuración del clúster o del entorno de desarrollo.

Para resolver esta situación sería necesario comprobar las cuotas disponibles, utilizar una máquina virtual de una familia permitida o solicitar un incremento de cuota, siempre que el tipo de suscripción lo permita.

Por tanto, la advertencia observada responde a una posible **restricción de infraestructura asociada a la suscripción de Azure**, que puede impedir el aprovisionamiento de los recursos necesarios para ejecutar el clúster.

![1](images/1.png)
