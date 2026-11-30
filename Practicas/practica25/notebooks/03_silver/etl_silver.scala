// Databricks notebook source
import org.apache.spark.sql.functions._
import org.apache.spark.sql.types._
import org.apache.spark.sql.expressions.Window
import spark.implicits._
val catalog = spark.sql("SELECT current_catalog()").first.getString(0)
val rutaBase = s"/Volumes/$catalog/default/techventas"
val bronzeSchema = "bronze"
val dfVentasBronze = spark.table(s"$catalog.bronze.ventas")
val dfClientesBronze = spark.table(s"$catalog.bronze.clientes")
val dfProductosBronze = spark.table(s"$catalog.bronze.productos")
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
