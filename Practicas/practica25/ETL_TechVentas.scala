// Databricks notebook source
// FASE 0 — Comprobación del entorno
println(s"Spark version: ${spark.version}")
println(s"Scala version: ${scala.util.Properties.versionString}")


// COMMAND ----------
// FASE 1 — Catálogo, volumen y rutas
import org.apache.spark.sql.functions._
import org.apache.spark.sql.types._
import org.apache.spark.sql.expressions.Window
import scala.util.Random
import spark.implicits._

val catalog = spark.sql("SELECT current_catalog()").first.getString(0)
require(catalog != "hive_metastore" && catalog != "spark_catalog",
  s"Unity Catalog no está activo. Catálogo detectado: $catalog")
val schema = "default"
val volume = "techventas"
spark.sql(s"CREATE SCHEMA IF NOT EXISTS `$catalog`.`$schema`")
spark.sql(s"CREATE VOLUME IF NOT EXISTS `$catalog`.`$schema`.`$volume`")
val rutaBase = s"/Volumes/$catalog/$schema/$volume"
Seq("raw/ventas", "raw/clientes", "raw/productos", "bronze", "silver", "gold")
  .foreach(p => dbutils.fs.mkdirs(s"$rutaBase/$p"))
println(s"Catálogo: $catalog")
println(s"Ruta base: $rutaBase")


// COMMAND ----------
// FASE 2 — Generación reproducible de clientes, productos y ventas con datos sucios
case class Producto(producto_id: Int, nombre: String, categoria: String,
                    precio_base: Double, stock: Int, proveedor: String)
case class VentaRaw(venta_id: String, fecha: String, cliente_id: String,
                    producto_id: String, cantidad: String, precio_unitario: String,
                    descuento: String, canal: String, estado: String)

// COMMAND ----------
val rnd = new Random(42)
def decimalCSV(valor: Double): String = String.format(java.util.Locale.US, "%.2f", Double.box(valor))
val nombres = List("Ana García", "Carlos López", "María Martínez", "José Rodríguez",
  "Laura Sánchez", "Miguel González", "Carmen Pérez", "Antonio Fernández",
  "Isabel Jiménez", "Francisco Álvarez", "Elena Díaz", "Manuel Moreno",
  "Pilar Ruiz", "David Herrera", "Rosa Romero", "Javier Navarro",
  "Lucía Torres", "Pablo Domínguez", "Marta Vázquez", "Sergio Ramos")
val ciudades = List("Madrid", "Barcelona", "Valencia", "Sevilla", "Bilbao",
  "Zaragoza", "Málaga", "Murcia", "Alicante", "Valladolid")
val segmentos = List("Premium", "Estándar", "Básico")
val clientes = (1 to 100).map { id =>
  val mes = 1 + rnd.nextInt(12); val dia = 1 + rnd.nextInt(28)
  (id, nombres(rnd.nextInt(nombres.size)), ciudades(rnd.nextInt(ciudades.size)),
    segmentos(rnd.nextInt(segmentos.size)), 20 + rnd.nextInt(50),
    f"2023-$mes%02d-$dia%02d", rnd.nextDouble() > 0.1)
}.toDF("cliente_id", "nombre", "ciudad", "segmento", "edad", "fecha_registro", "activo")

val catalogo = Map(
  "Electrónica" -> List(("Smartphone Samsung Galaxy A54", 349.99), ("Auriculares Sony WH-1000XM5", 279.99), ("Tablet iPad Air", 699.99), ("Smartwatch Garmin Venu 2", 299.99), ("Portátil Lenovo IdeaPad", 549.99)),
  "Hogar" -> List(("Robot aspirador iRobot Roomba", 299.99), ("Cafetera DeLonghi Magnifica", 449.99), ("Freidora de Aire Philips", 89.99), ("Purificador de Aire Dyson", 499.99), ("Robot de Cocina Thermomix TM6", 1299.99)),
  "Deportes" -> List(("Bicicleta Estática Domyos", 299.99), ("Mancuernas Ajustables 20kg", 79.99), ("Esterilla de Yoga Premium", 39.99), ("Zapatillas Running Nike", 119.99), ("Casco Ciclismo Scott Supra", 89.99)),
  "Moda" -> List(("Chaqueta The North Face", 179.99), ("Mochila Samsonite Guardit", 89.99), ("Gafas Ray-Ban Aviator", 149.99), ("Reloj Casio G-Shock", 109.99), ("Bolso Loewe Puzzle Mini", 1450.00))
)
var nextProductId = 1
val productos = for { (cat, items) <- catalogo.toSeq.sortBy(_._1); (nombre, precio) <- items } yield {
  val p = Producto(nextProductId, nombre, cat, precio, 10 + rnd.nextInt(490), s"Proveedor_${rnd.nextInt(10) + 1}")
  nextProductId += 1; p
}
val canales = List("Web", "App Móvil", "Tienda Física", "Teléfono")
val estados = List("Completado", "Completado", "Completado", "Devuelto", "Pendiente")
val ventas = (1 to 2000).map { i =>
  val mes = 1 + rnd.nextInt(12); val dia = 1 + rnd.nextInt(28)
  val fecha = if (rnd.nextDouble() < 0.05) f"$dia%02d/$mes%02d/2024" else f"2024-$mes%02d-$dia%02d"
  val clienteId = if (rnd.nextDouble() < 0.03) "NULL" else (1 + rnd.nextInt(100)).toString
  val cantidad = if (rnd.nextDouble() < 0.02) "-1" else (1 + rnd.nextInt(5)).toString
  val precio = if (rnd.nextDouble() < 0.02) "-99.99" else decimalCSV(10.0 + rnd.nextDouble() * 1290.0)
  val ventaId = if (rnd.nextDouble() < 0.02) s"V${i - 1}" else s"V$i"
  VentaRaw(ventaId, fecha, clienteId, (1 + rnd.nextInt(20)).toString, cantidad, precio,
    decimalCSV(rnd.nextInt(31).toDouble), canales(rnd.nextInt(canales.size)), estados(rnd.nextInt(estados.size)))
}
clientes.coalesce(1).write.mode("overwrite").option("header", "true").csv(s"$rutaBase/raw/clientes")
productos.toDF.coalesce(1).write.mode("overwrite").option("header", "true").csv(s"$rutaBase/raw/productos")
ventas.toDF.coalesce(1).write.mode("overwrite").option("header", "true").csv(s"$rutaBase/raw/ventas")
println(s"Generados: ${clientes.count()} clientes, ${productos.size} productos, ${ventas.size} ventas")


// COMMAND ----------
// FASE 3 — BRONZE: ingesta sin tipar y con metadatos de auditoría
val bronzeSchema = "bronze"
spark.sql(s"CREATE SCHEMA IF NOT EXISTS `$catalog`.`$bronzeSchema`")
val dfVentasBronze = spark.read.option("header", "true").option("inferSchema", "false")
  .csv(s"$rutaBase/raw/ventas")
  .withColumn("_ingesta_ts", current_timestamp()).withColumn("_ingesta_fecha", current_date())
  .withColumn("_fuente", lit("erp_ventas_v2")).withColumn("_pipeline", lit("batch_diario"))
val dfClientesBronze = spark.read.option("header", "true").option("inferSchema", "false")
  .csv(s"$rutaBase/raw/clientes").withColumn("_ingesta_ts", current_timestamp()).withColumn("_fuente", lit("crm_sistema"))
val dfProductosBronze = spark.read.option("header", "true").option("inferSchema", "false")
  .csv(s"$rutaBase/raw/productos").withColumn("_ingesta_ts", current_timestamp()).withColumn("_fuente", lit("erp_sistema"))
dfVentasBronze.write.format("delta").mode("overwrite").save(s"$rutaBase/bronze/ventas")
spark.read.format("delta").load(s"$rutaBase/bronze/ventas").write.format("delta").mode("overwrite").saveAsTable(s"$catalog.$bronzeSchema.ventas")
dfClientesBronze.write.format("delta").mode("overwrite").save(s"$rutaBase/bronze/clientes")
spark.read.format("delta").load(s"$rutaBase/bronze/clientes").write.format("delta").mode("overwrite").saveAsTable(s"$catalog.$bronzeSchema.clientes")
dfProductosBronze.write.format("delta").mode("overwrite").save(s"$rutaBase/bronze/productos")
spark.read.format("delta").load(s"$rutaBase/bronze/productos").write.format("delta").mode("overwrite").saveAsTable(s"$catalog.$bronzeSchema.productos")
println(s"Bronze ventas: ${dfVentasBronze.count()}")


require(dfVentasBronze.count() == 2000, "La ingesta debe conservar las 2000 ventas")
dfVentasBronze.printSchema()

// COMMAND ----------
// FASE 4 — SILVER: tipado, limpieza, normalización y cálculo de importes
val dfClientesSilver = dfClientesBronze.withColumn("cliente_id", col("cliente_id").cast(IntegerType))
  .withColumn("edad", col("edad").cast(IntegerType)).withColumn("activo", col("activo").cast(BooleanType))
  .withColumn("fecha_registro", to_date(col("fecha_registro"), "yyyy-MM-dd"))
  .withColumn("ciudad", trim(col("ciudad"))).withColumn("segmento", trim(col("segmento")))
  .drop("_ingesta_ts", "_fuente").filter(col("cliente_id").isNotNull && col("edad").between(18, 100))
val dfProductosSilver = dfProductosBronze.withColumn("producto_id", col("producto_id").cast(IntegerType))
  .withColumn("precio_base", col("precio_base").cast(DoubleType)).withColumn("stock", col("stock").cast(IntegerType))
  .withColumn("nombre", trim(col("nombre"))).withColumn("categoria", trim(col("categoria")))
  .drop("_ingesta_ts", "_fuente").filter(col("producto_id").isNotNull && col("precio_base") > 0)
val dfFiltradas = dfVentasBronze.filter(col("cliente_id") =!= "NULL")
  .filter(col("cantidad").cast(IntegerType) > 0).filter(col("precio_unitario").cast(DoubleType) > 0)
  .withColumn("_orden", row_number().over(Window.partitionBy("venta_id").orderBy(col("fecha"), col("cliente_id"), col("producto_id"), col("cantidad"), col("precio_unitario"), col("descuento"), col("canal"), col("estado"))))
  .filter(col("_orden") === 1).drop("_orden")
val dfVentasSilver = dfFiltradas.withColumn("fecha_ok", when(col("fecha").contains("/"), to_date(col("fecha"), "dd/MM/yyyy"))
  .otherwise(to_date(col("fecha"), "yyyy-MM-dd"))).filter(col("fecha_ok").isNotNull)
  .withColumn("cliente_id", col("cliente_id").cast(IntegerType)).withColumn("producto_id", col("producto_id").cast(IntegerType))
  .withColumn("cantidad", col("cantidad").cast(IntegerType)).withColumn("precio_unitario", col("precio_unitario").cast(DoubleType))
  .withColumn("descuento_pct", col("descuento").cast(DoubleType))
  .withColumn("importe_bruto", round(col("cantidad") * col("precio_unitario"), 2))
  .withColumn("importe_descuento", round(col("importe_bruto") * col("descuento_pct") / 100.0, 2))
  .withColumn("importe_neto", round(col("importe_bruto") - col("importe_descuento"), 2))
  .withColumn("anyo", year(col("fecha_ok"))).withColumn("mes", month(col("fecha_ok")))
  .withColumn("trimestre", quarter(col("fecha_ok"))).withColumn("dia_semana", dayofweek(col("fecha_ok")))
  .select(col("venta_id"), col("fecha_ok").alias("fecha"), col("anyo"), col("mes"), col("trimestre"), col("dia_semana"),
    col("cliente_id"), col("producto_id"), col("cantidad"), col("precio_unitario"), col("descuento_pct"),
    col("importe_bruto"), col("importe_descuento"), col("importe_neto"), col("canal"), col("estado"), col("_ingesta_fecha"))
val silverSchema = "silver"
spark.sql(s"CREATE SCHEMA IF NOT EXISTS `$catalog`.`$silverSchema`")
dfVentasSilver.write.format("delta").mode("overwrite").saveAsTable(s"$catalog.$silverSchema.ventas")
dfClientesSilver.write.format("delta").mode("overwrite").saveAsTable(s"$catalog.$silverSchema.clientes")
dfProductosSilver.write.format("delta").mode("overwrite").saveAsTable(s"$catalog.$silverSchema.productos")
println(s"Calidad: Bronze=${dfVentasBronze.count()}, Silver=${dfVentasSilver.count()}, eliminados=${dfVentasBronze.count() - dfVentasSilver.count()}")


require(dfVentasSilver.select("venta_id").distinct().count() == dfVentasSilver.count(), "IDs duplicados en Silver")
require(dfVentasSilver.filter(col("importe_neto") < 0 || col("fecha").isNull).count() == 0, "Importes o fechas inválidos")
require(dfVentasSilver.join(dfClientesSilver, Seq("cliente_id"), "left_anti").count() == 0, "Clientes huérfanos")
require(dfVentasSilver.join(dfProductosSilver, Seq("producto_id"), "left_anti").count() == 0, "Productos huérfanos")
display(dfVentasSilver.limit(10))

// COMMAND ----------
def actualizarGold(): Unit = {
// FASE 5 — GOLD: modelo analítico y cuatro tablas de negocio
val dfCompleto = spark.table(s"$catalog.$silverSchema.ventas").alias("v")
  .join(spark.table(s"$catalog.$silverSchema.clientes").alias("c"), Seq("cliente_id"))
  .join(spark.table(s"$catalog.$silverSchema.productos").alias("p"), Seq("producto_id"))
  .select(col("v.cliente_id"), col("v.producto_id"), col("v.venta_id"), col("v.fecha"), col("v.anyo"), col("v.mes"), col("v.trimestre"),
    col("c.nombre").alias("cliente"), col("c.ciudad"), col("c.segmento"), col("p.nombre").alias("producto"),
    col("p.categoria"), col("v.cantidad"), col("v.importe_bruto"), col("v.importe_neto"), col("v.canal"), col("v.estado"))
  .cache()
spark.sql(s"CREATE SCHEMA IF NOT EXISTS `$catalog`.`gold`")
val goldMensual = dfCompleto.filter(col("estado") === "Completado").groupBy("anyo", "mes", "trimestre", "categoria")
  .agg(count("venta_id").alias("num_ventas"), sum("cantidad").alias("unidades"), round(sum("importe_neto"), 2).alias("facturacion_neta"),
    round(avg("importe_neto"), 2).alias("ticket_medio"), round(sum("importe_bruto") - sum("importe_neto"), 2).alias("descuentos"))
  .orderBy("anyo", "mes", "categoria")
val goldSegmento = dfCompleto.filter(col("estado") === "Completado").groupBy("segmento", "ciudad")
  .agg(countDistinct("venta_id").alias("transacciones"), countDistinct("cliente_id").alias("clientes_activos"),
    round(sum("importe_neto"), 2).alias("revenue_total"), round(avg("importe_neto"), 2).alias("pedido_medio"),
    round(sum("importe_neto") / countDistinct("cliente_id"), 2).alias("clv_medio"))
  .orderBy(col("revenue_total").desc)
val goldRanking = dfCompleto.filter(col("estado") === "Completado").groupBy("producto", "categoria")
  .agg(sum("cantidad").alias("unidades_vendidas"), count("venta_id").alias("pedidos"), round(sum("importe_neto"), 2).alias("revenue"), round(avg("importe_neto"), 2).alias("precio_medio"))
  .withColumn("ranking", rank().over(Window.partitionBy("categoria").orderBy(col("revenue").desc))).orderBy("categoria", "ranking")
val goldCanal = dfCompleto.filter(col("estado") === "Completado").groupBy("canal", "mes")
  .agg(count("venta_id").alias("ventas"), round(sum("importe_neto"), 2).alias("facturacion"), round(avg("importe_neto"), 2).alias("ticket_medio"))
  .orderBy("canal", "mes")
goldMensual.write.format("delta").mode("overwrite").saveAsTable(s"$catalog.gold.ventas_mensual_categoria")
goldSegmento.write.format("delta").mode("overwrite").saveAsTable(s"$catalog.gold.kpi_segmento")
goldRanking.write.format("delta").mode("overwrite").saveAsTable(s"$catalog.gold.ranking_productos")
goldCanal.write.format("delta").mode("overwrite").saveAsTable(s"$catalog.gold.ventas_canal")
val totalFact = goldMensual.agg(sum("facturacion_neta")).first.getDouble(0)
println(f"Facturación total: EUR ${totalFact}%,.2f")
display(goldMensual)


display(goldSegmento)
display(goldRanking)
display(goldCanal)
val topCategoria = goldMensual.groupBy("categoria").agg(sum("facturacion_neta").alias("total")).orderBy(col("total").desc).first.getString(0)
val topCanal = goldCanal.groupBy("canal").agg(sum("facturacion").alias("total")).orderBy(col("total").desc).first.getString(0)
println(s"Categoría principal: $topCategoria; canal principal: $topCanal")
require(math.abs(totalFact - goldCanal.agg(sum("facturacion")).first.getDouble(0)) < 0.01, "Gold no cuadra entre canal y categoría")
dfCompleto.unpersist()

}
actualizarGold()

// COMMAND ----------
// FASE 6 — Delta Lake avanzado: historial, time travel, MERGE e inventario
spark.sql(s"DESCRIBE HISTORY `$catalog`.`$silverSchema`.`ventas`").select("version", "timestamp", "operation").show(10, false)
val dfV0 = spark.read.format("delta").option("versionAsOf", 0).table(s"$catalog.$silverSchema.ventas")
println(s"Versión 0: ${dfV0.count()} registros; actual: ${spark.table(s"$catalog.$silverSchema.ventas").count()} registros")
import io.delta.tables._
val actualizaciones = Seq(("V5", "Completado"), ("V12", "Completado"), ("V23", "Devuelto")).toDF("venta_id", "nuevo_estado")
DeltaTable.forName(spark, s"$catalog.$silverSchema.ventas").alias("origen")
  .merge(actualizaciones.alias("upd"), "origen.venta_id = upd.venta_id").whenMatched().updateExpr(Map("estado" -> "upd.nuevo_estado")).execute()
println("MERGE ejecutado correctamente")
Seq(("Bronze", "ventas", s"$catalog.bronze.ventas"), ("Bronze", "clientes", s"$catalog.bronze.clientes"), ("Bronze", "productos", s"$catalog.bronze.productos"),
  ("Silver", "ventas", s"$catalog.silver.ventas"), ("Silver", "clientes", s"$catalog.silver.clientes"), ("Silver", "productos", s"$catalog.silver.productos"),
  ("Gold", "ventas_mensual_categoria", s"$catalog.gold.ventas_mensual_categoria"), ("Gold", "kpi_segmento", s"$catalog.gold.kpi_segmento"),
  ("Gold", "ranking_productos", s"$catalog.gold.ranking_productos"), ("Gold", "ventas_canal", s"$catalog.gold.ventas_canal"))
  .foreach { case (capa, nombre, tabla) => println(f"[$capa%-6s] $nombre%-25s -> ${spark.table(tabla).count()}%6d registros") }

spark.table(s"$catalog.silver.ventas").filter(col("venta_id").isin("V5", "V12", "V23")).select("venta_id", "estado").show(false)
spark.sql(s"OPTIMIZE `$catalog`.`silver`.`ventas`")
spark.sql(s"DESCRIBE DETAIL `$catalog`.`silver`.`ventas`").select("format", "numFiles", "sizeInBytes").show(false)
// Refrescar Gold tras modificar Silver para que Power BI use el estado final.
actualizarGold()
spark.sql(s"DESCRIBE HISTORY `$catalog`.`silver`.`ventas`").select("version", "timestamp", "operation").show(10, false)

// COMMAND ----------
// Resultado estructurado para verificar la ejecución automatizada.
val salidaEjecucion = spark.sql(s"""
SELECT '$catalog' AS catalogo,
  (SELECT COUNT(*) FROM `$catalog`.bronze.ventas) AS ventas_bronze,
  (SELECT COUNT(*) FROM `$catalog`.silver.ventas) AS ventas_silver,
  (SELECT ROUND(SUM(facturacion_neta),2) FROM `$catalog`.gold.ventas_mensual_categoria) AS facturacion_neta,
  (SELECT COUNT(*) FROM `$catalog`.gold.ventas_mensual_categoria) AS filas_gold_mensual
""").toJSON.first()
println(salidaEjecucion)
dbutils.notebook.exit(salidaEjecucion)
