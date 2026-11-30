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
actualizarGold()
