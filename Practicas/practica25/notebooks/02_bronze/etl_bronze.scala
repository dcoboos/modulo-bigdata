// Databricks notebook source
import org.apache.spark.sql.functions._
import org.apache.spark.sql.types._
import org.apache.spark.sql.expressions.Window
import spark.implicits._
val catalog = spark.sql("SELECT current_catalog()").first.getString(0)
val rutaBase = s"/Volumes/$catalog/default/techventas"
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
