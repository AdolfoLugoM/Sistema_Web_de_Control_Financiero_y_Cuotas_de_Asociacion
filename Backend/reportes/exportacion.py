import csv


def _tabla(escritor, titulo, encabezados, filas):
    escritor.writerow([])
    escritor.writerow([titulo])
    escritor.writerow(encabezados)
    for fila in filas:
        escritor.writerow(fila)


def escribir_csv(corte: dict, destino) -> None:
    """Escribe el corte de caja como CSV (valores separados por comas)."""
    w = csv.writer(destino)
    w.writerow(["CORTE DE CAJA"])
    w.writerow(["Desde", corte["fecha_inicio"]])
    w.writerow(["Hasta", corte["fecha_fin"]])
    w.writerow([])
    w.writerow(["Resumen"])
    for etiqueta, clave in [("Saldo inicial", "saldo_inicial"),
                            ("Total ingresos", "total_ingresos"),
                            ("Total egresos", "total_egresos"),
                            ("Flujo neto", "flujo_neto"),
                            ("Saldo final", "saldo_final")]:
        w.writerow([etiqueta, corte[clave]])

    _tabla(w, "Ingresos por método de pago", ["Método", "Total"],
           [[f["metodo_pago"], f["total"]] for f in corte["ingresos_por_metodo"]])
    _tabla(w, "Ingresos por miembro", ["Número de socio", "Nombre", "Total"],
           [[f["usuario__numero_socio"], f["usuario__nombre_completo"], f["total"]]
            for f in corte["ingresos_por_miembro"]])
    _tabla(w, "Ingresos por concepto", ["Tipo de cargo", "Concepto", "Total"],
           [[f["cargo__tipo_cargo"], f["cargo__concepto"], f["total"]]
            for f in corte["ingresos_por_concepto"]])
    _tabla(w, "Egresos por categoría", ["Categoría", "Total"],
           [[f["categoria"], f["total"]] for f in corte["egresos_por_categoria"]])