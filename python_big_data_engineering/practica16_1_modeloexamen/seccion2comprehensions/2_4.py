butacas_libres = {"Sala 1": 0, "Sala 2": 34, "Sala 3": 6, "Sala 4": 0, "Sala 5": 120}

sala_llena= {sala: butacas for (sala,butacas) in butacas_libres.items() if butacas==0}
print(sala_llena)

tipo_salas = {sala: ("COMPLETA" if butacas == 0 else "ULTIMAS" if butacas < 10 else "DISPONIBLE") for (sala, butacas) in butacas_libres.items()}

print(tipo_salas)

salas_no_completas={sala:round((butacas/150)*100,1) for sala,butacas in butacas_libres.items() if butacas!=0}
print(salas_no_completas)