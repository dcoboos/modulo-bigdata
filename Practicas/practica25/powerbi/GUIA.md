# Dashboard TechVentas

## Conexión

En Power BI Desktop: Obtener datos → Azure Databricks. Copiar Server Hostname y HTTP Path desde los detalles JDBC/ODBC del cluster. Elegir Import y autenticarse en el diálogo de Power BI. No guardar credenciales en el repositorio.

En el navegador seleccionar el catálogo impreso por el notebook y las cuatro tablas del esquema gold: ventas_mensual_categoria, kpi_segmento, ranking_productos y ventas_canal.

Referencia oficial: [Conectar Power BI Desktop a Azure Databricks](https://learn.microsoft.com/azure/databricks/partners/bi/power-bi/desktop).

## Diseño

Página 16:9, fondo claro; título «TechVentas · Análisis comercial 2024». Importar TechVentas-tema.json desde Ver → Temas. Colocar tres tarjetas arriba; debajo, dos filas con dos gráficos; segmentadores a la izquierda o junto al título. Formatear ingresos y ticket en euros con dos decimales y transacciones como entero.

| Visual | Tabla | Campos |
| --- | --- | --- |
| Tarjeta Facturación Total | ventas_mensual_categoria | SUM(facturacion_neta) |
| Tarjeta Num. Transacciones | kpi_segmento | SUM(transacciones) |
| Tarjeta Ticket Medio | ventas_mensual_categoria | AVERAGE(ticket_medio), como pide el enunciado |
| Líneas: evolución mensual | ventas_mensual_categoria | X: mes; Y: facturacion_neta; leyenda: categoria |
| Barras apiladas: segmentos | kpi_segmento | Y: segmento; X: revenue_total; leyenda: ciudad |
| Treemap: productos | ranking_productos | Grupo: categoria; detalles: producto; valores: revenue |
| Área: canales | ventas_canal | X: mes; Y: facturacion; leyenda: canal |
| Segmentador Trimestre | ventas_mensual_categoria | trimestre |
| Segmentador Categoría | ventas_mensual_categoria | categoria |

Ordenar mes ascendente como número entero. Crear las medidas de medidas.dax una por una. El ticket medio ponderado se proporciona como medida adicional: la media simple de los tickets de grupos, exigida por el enunciado, no equivale al ticket global por transacción.

## Alcance real de los filtros

Las cuatro tablas Gold tienen granularidades distintas. Los segmentadores de ventas_mensual_categoria filtran sus tarjetas y gráfico de líneas; no filtran automáticamente los otros tres agregados. kpi_segmento no contiene mes ni categoría y ranking_productos no contiene mes; esos filtros no se pueden recuperar a partir de los agregados. No crear relaciones muchos-a-muchos entre las tablas para simularlo. Para un informe en el que todos los visuales respondan a ambos segmentadores se necesitaría una tabla de hechos detallada y dimensiones comunes, ampliación que no forma parte de las cuatro tablas del enunciado.

## Guardar y verificar

Guardar como Dashboard_TechVentas.pbix en la raíz de practica25. Abrir de nuevo el archivo y comprobar que conserva los datos y los nueve visuales. Comprobar, sin filtros, que la facturación de la tarjeta coincide con el resumen ejecutivo final del notebook. Capturar el lienzo completo y guardarlo en evidencias/02_dashboard_powerbi.png.
