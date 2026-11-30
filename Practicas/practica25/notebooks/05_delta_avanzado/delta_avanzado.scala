// Databricks notebook source
import org.apache.spark.sql.functions._
import org.apache.spark.sql.types._
import org.apache.spark.sql.expressions.Window
import spark.implicits._
val catalog = spark.sql("SELECT current_catalog()").first.getString(0)
val rutaBase = s"/Volumes/$catalog/default/techventas"
val silverSchema = "silver"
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
