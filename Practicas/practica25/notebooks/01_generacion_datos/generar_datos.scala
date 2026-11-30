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

