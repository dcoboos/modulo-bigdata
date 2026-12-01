// Crear una consulta en blanco llamada CargarCSV y pegar esta función.
// Cambiar Ruta por la carpeta absoluta de esta práctica.
(Nombre as text) as table =>
let
    Ruta = "C:\Users\danny\OneDrive\Escritorio\Master Tajamar\Big Data\modulo-bigdata\Practicas\practica26\datos\nebulaplay\powerbi\",
    Origen = Csv.Document(File.Contents(Ruta & Nombre & ".csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabeceras = Table.PromoteHeaders(Origen, [PromoteAllScalars=true]),
    Fechas = {"mes", "cohorte", "fecha_estreno", "fecha_corte"},
    Numeros = {"activos_inicio", "activos_fin", "altas", "bajas", "mrr_eur", "clientes_pagadores", "pct_pagos_fallidos", "horas_vistas", "sesiones", "tasa_churn_pct", "arpu_eur", "horas_por_cliente", "pagos_fallidos", "horas", "espectadores", "pct_completado", "ranking_global", "ranking_en_tipo", "espectadores_unicos", "clientes_cohorte", "clientes_activos", "meses_desde_alta", "pct_retencion", "tickets", "satisfaccion_media", "horas_resolucion_media", "pct_valorados", "antiguedad_dias", "horas_30d", "tendencia_consumo", "dias_desde_ultima_sesion", "pagos_fallidos_90d", "tickets_90d", "importe_medio_eur_90d", "prob_baja", "percentil_riesgo"},
    Tipos = List.Transform(Table.ColumnNames(Cabeceras), each {_, if List.Contains(Fechas, _) then type date else if List.Contains(Numeros, _) then type number else type text}),
    Resultado = Table.TransformColumnTypes(Cabeceras, Tipos, "en-US")
in
    Resultado
