# --------------------------------------- Ejercicio 1 -------------------------------------

# from ejercicio1.AgendaPeluqueriayBarberia import CorteCabello, Coloracion, Cita, Agenda, IdDuplicadoError, SolapamientoError, TransicionInvalidaError, ServicioNoAsignadoError
# from datetime import datetime, timedelta
# import uuid

# # Función de ayuda para crear un datetime futuro de forma sencilla
# def _futuro(horas: int, minutos: int = 0) -> datetime:
#     """Crea una fecha y hora futura para pruebas."""
#     return datetime.now().replace(
#         hour=horas, minute=minutos, second=0, microsecond=0
#     ) + timedelta(days=1)

# # --- SIMULACIÓN DE AGENDA ---

# print("---  INICIO DE LA SIMULACIÓN DE AGENDA  ---")
# agenda = Agenda()

# # 1. Creación de citas
# print("\n--- 1. Creación y Asignación de Servicios ---")
# try:
#     inicio1 = _futuro(10, 0)
#     id1 = str(uuid.uuid4())[:8]
#     cita1 = Cita(id1, "Juan Perez", "María", inicio1)
    
#     # Asignar servicio
#     cita1.asignar_servicio(CorteCabello())
#     agenda.agregar(cita1)

#     inicio2_solapada = _futuro(10, 15)
#     id2 = str(uuid.uuid4())[:8]
#     cita2_solapada = Cita(id2, "Pedro Gómez", "María", inicio2_solapada)
#     cita2_solapada.asignar_servicio(Coloracion())

#     # La Cita 2 NO CHOCA AL AGREGAR, porque la agenda aún no la tiene.
#     # El choque se detectará al hacer la confirmación O si la Cita ya tiene duración y se agrega.
#     # Aquí vamos a forzar que la agenda detecte el solape al agregar
#     try:
#         agenda.agregar(cita2_solapada) 
#     except SolapamientoError as e:
#         print(f" Error esperado (Solapamiento al agregar): {e}")

#     # Cita 2 corregida
#     inicio2_ok = _futuro(12, 0)
#     id2_ok = str(uuid.uuid4())[:8]
#     cita2_ok = Cita(id2_ok, "Pedro Gómez", "María", inicio2_ok)
#     cita2_ok.asignar_servicio(Coloracion())
#     agenda.agregar(cita2_ok)

#     # Cita 3
#     inicio3 = _futuro(11, 0)
#     id3 = str(uuid.uuid4())[:8]
#     cita3 = Cita(id3, "Ana López", "Luis", inicio3)
#     cita3.asignar_servicio(CorteCabello())
#     agenda.agregar(cita3)

# except Exception as e:
#     print(f" Error durante la creación: {e}")

# print("\n--- 2. Pruebas de Confirmación ---")

# # Confirmación exitosa cita 1
# try:
#     print(f"Estado inicial de Cita 1: {cita1.estado}")
#     cita1.confirmar("Cliente pagó adelanto.", agenda)
#     print(f" Cita 1 confirmada. Nuevo estado: {cita1.estado}")
# except Exception as e:
#     print(f" Error al confirmar Cita 1: {e}")

# # Confirmación con solapamiento 
# try:
#     # Cita 4
#     # Choca con Cita 1 (10:00-10:30) en el inicio y con Cita 2 (12:00-13:30)
#     inicio4_solape = _futuro(10, 30)
#     inicio4_solape_real = _futuro(10, 15)
#     id4 = str(uuid.uuid4())[:8]
#     cita4_solape = Cita(id4, "Carlos Ruiz", "María", inicio4_solape_real)
#     cita4_solape.asignar_servicio(CorteCabello()) # 30 min. Termina 10:45.
    
#     # Se agrega al ser solo 'creada' (el solape se valida al agregar O al confirmar)
#     # Ya probamos el solape al agregar, ahora probemos con una que se agrega y luego choca al confirmar.
    
#     # Para probar el solape en CONFIRMAR, la cita debe ser AGREGADA primero.
#     # Usaremos una cita que no choca al AGREGAR (no solapamiento si es "creada" o sin duracion), 
#     # y luego veremos la validación al CONFIRMAR.
    
#     # Cita 4 
#     agenda.agregar(cita4_solape)
#     print(f"Estado inicial de Cita 4: {cita4_solape.estado}")
    
#     cita4_solape.confirmar("Solapamiento de prueba", agenda)

# except SolapamientoError as e:
#     print(f" Error esperado (Solapamiento al confirmar): {e}")
#     print(f" Cita 4 NO confirmada. Estado se mantiene: {cita4_solape.estado}")
# except Exception as e:
#     print(f" Error inesperado al confirmar Cita 4: {e}")

# # Intento de confirmar cita sin servicio
# try:
#     id5 = str(uuid.uuid4())[:8]
#     cita5_sin_servicio = Cita(id5, "David Test", "Luis", _futuro(14))
#     agenda.agregar(cita5_sin_servicio)
#     cita5_sin_servicio.confirmar("Debería fallar", agenda)
# except ServicioNoAsignadoError as e:
#     print(f" Error esperado (Sin Servicio): {e}")

# print("\n--- 3. Pruebas de Cancelación y Transiciones ---")

# #Cancelar cita 'confirmada'
# try:
#     print(f"Estado inicial de Cita 1: {cita1.estado}")
#     cita1.cancelar("Cliente llama para cancelar.")
#     print(f" Cita 1 cancelada exitosamente. Nuevo estado: {cita1.estado}")
# except Exception as e:
#     print(f" Error al cancelar Cita 1: {e}")

# # Cancelar cita 'creada' 
# try:
#     print(f"Estado inicial de Cita 3: {cita3.estado}")
#     cita3.cancelar("El profesional no puede a esa hora.")
#     print(f" Cita 3 cancelada exitosamente. Nuevo estado: {cita3.estado}")
# except Exception as e:
#     print(f" Error al cancelar Cita 3: {e}")

# # Intento de re-confirmar una cita cancelada
# try:
#     cita1.confirmar("Intento de re-confirmar.", agenda)
# except TransicionInvalidaError as e:
#     print(f" Error esperado (Transición Inválida): {e}")

# # Intento de asignar servicio a una cita confirmada/cancelada
# try:
#     cita2_ok.confirmar("Para probar inmutabilidad", agenda)
#     cita2_ok.asignar_servicio(CorteCabello())
# except TransicionInvalidaError as e:
#     print(f" Error esperado (Asignar a confirmada): {e}")

# print("\n--- 4. Trazabilidad y Fin (Solo Lectura) ---")
# print(f"Trazabilidad (Historial Eventos) de Cita 2 (Pedro):")
# for evento in cita2_ok.historial_eventos:
#     print(f"  [{evento['timestamp'][-12:-7]}] {evento['tipo']}: {evento['detalle']}")

# print(f"\nDatos de Cita 2:")
# print(f"  Duración (solo lectura): {cita2_ok.duracion_min} min")
# print(f"  Fin (derivado y solo lectura): {cita2_ok.fin.strftime('%H:%M')}")

# print("\n--- 5. Resumen de la Agenda ---")
# for cita in agenda.listar_citas():
#     print(cita)

#-------------------------------------- Ejercicio 2 ------------------------------------------------------

#from ejercicio2.TurnosCafeteriaEscolar import Franja, Colaborador, TurnoAsignado, PlanSemanal, PoliticaTurno, PoliticaTurno, PoliticaFija, PoliticaRotativa, PoliticaFlexible

# def demo_plan(politica_tipo: str):
#     print(f"\n=== DEMO POLÍTICA: {politica_tipo.upper()} ===")

#     emi = Colaborador("Emi", 8, "manana")
#     lucas = Colaborador("Lucas", 10, "tarde")
#     vale = Colaborador("Vale", 8, "indistinto")

#     emi.marcar_no_disponible("Martes", 9, 12)
#     lucas.marcar_no_disponible("Viernes", 9, 12)
#     colaboradores = [emi, lucas, vale]

#     franjas = [
#         Franja("Lunes", "09:00", "12:00"),
#         Franja("Lunes", "14:00", "17:00"),
#         Franja("Martes", "09:00", "12:00"),
#         Franja("Martes", "14:00", "17:00"),
#         Franja("Miércoles", "09:00", "12:00"),
#         Franja("Miércoles", "14:00", "17:00"),
#         Franja("Jueves", "09:00", "12:00"),
#         Franja("Jueves", "14:00", "17:00"),
#         Franja("Viernes", "09:00", "12:00"),
#         Franja("Viernes", "14:00", "17:00"),
#     ]

#     if politica_tipo.lower() == "fijo":
#         politica = PoliticaFija(emi)
#     elif politica_tipo.lower() == "rotativo":
#         politica = PoliticaRotativa()
#     else:
#         politica = PoliticaFlexible()

#     turnos = politica.generar_turnos(colaboradores, franjas)
#     plan = PlanSemanal(("2025-10-20", "2025-10-26"), franjas, turnos)

#     print(plan)
#     print(f"Cobertura inicial: {plan.cobertura_pct}%")
#     print(f"Plan válido: {plan.valido}")

#     try:
#         plan.reasignar_turno(franjas[0], lucas, "Cambio de disponibilidad temporal")
#         print("\nReasignación realizada correctamente.")
#     except ValueError as e:
#         print(f"\nReasignación rechazada: {e}")

#     plan.cerrar_plan()

#     print("\n=== HISTORIAL DE EVENTOS ===")
#     for e in plan.historial_eventos:
#         print(f"[{e['timestamp']}] {e['tipo']}: {e['detalle']}")

#     print("\n=== MÉTRICAS ===")
#     print(f"Cobertura final: {plan.cobertura_pct}%")
#     print(f"Plan válido final: {plan.valido}")
#     for c in colaboradores:
#         print(f"- {c.nombre}: {c.horas_asignadas_semana}h / máx {c.horas_semana_max}")


# if _name_ == "_main_":
#     demo_plan("rotativo")

#--------------------------------------- Ejercicio 3 ------------------------------------------------------
# import datetime
# from ejercicio3.CanchasVecinales import Cancha, Reserva, TarifaDiurna, TarifaNocturna, TarifaFinDeSemana,CancelacionFlexible, CancelacionEstricta, ConflictoReservaError, TransicionEstadoInvalida

# # --- Configuración Inicial ---
# def configurar_entorno():
#     """Crea canchas y define tarifas base."""
#     print("---  Configuración del Entorno ---")

#     # Definir valores de hora para las tarifas (ejemplo, ya fijados en modelos.py)
#     print(f"Tarifa Diurna: ${TarifaDiurna.VALOR_HORA}/hr | Tarifa Nocturna: ${TarifaNocturna.VALOR_HORA}/hr | Tarifa FDS: ${TarifaFinDeSemana.VALOR_HORA}/hr")

#     # Crear canchas
#     cancha_a = Cancha("Cancha A - Fútbol 5")
#     cancha_b = Cancha("Cancha B - Voleibol")
#     print(f"Canchas creadas: {cancha_a.nombre} (ID: {cancha_a.id_cancha}), {cancha_b.nombre} (ID: {cancha_b.id_cancha})")

#     return cancha_a, cancha_b

# # --- Funciones de Escenario ---

# def ejecutar_cotizar_confirmar(cancha, cliente, inicio, fin, tarifa):
#     """Escenario básico de Cotización y Confirmación."""
#     print(f"\n--- Escenario 1: Cotizar y Confirmar (Cancha: {cancha.nombre}) ---")
#     try:
#         reserva = Reserva(cancha, cliente, inicio, fin)
#         print(f"  Reserva {reserva.id_reserva} creada. Estado: {reserva.estado}")

#         importe = reserva.cotizar(tarifa)
#         print(f"  Reserva {reserva.id_reserva} cotizada con {tarifa.__class__.__name__}. Importe: ${importe:.2f}")

#         reserva.confirmar(motivo="Pago realizado con tarjeta.")
#         print(f"  Reserva {reserva.id_reserva} confirmada exitosamente. Estado: {reserva.estado}")
#         return reserva

#     except (ValueError, ConflictoReservaError, TransicionEstadoInvalida) as e:
#         print(f"  ERROR en Cotizar/Confirmar: {e}")
#         return None

# def ejecutar_cancelacion(reserva, politica, horas_adelantar=0):
#     """Escenario de Cancelación con diferentes políticas y tiempos."""
#     print(f"\n--- Escenario 2: Cancelación con Penalización ({politica.__class__.__name__}) ---")
#     try:
#         print(f"  Intentando cancelar Reserva {reserva.id_reserva} (Inicio: {reserva.inicio})")

#         # Crear una instancia nueva de la política para la cancelación
#         politica_instancia = politica()

#         penalizacion = reserva.cancelar(
#             motivo=f"Cambio de planes, simulando cancelación con política {politica_instancia.__class__.__name__}.",
#             politica=politica_instancia
#         )

#         ultimo_evento = reserva.historial_eventos[-1]
#         print(f"  Reserva {reserva.id_reserva} cancelada. Estado: {reserva.estado}")
#         print(f"  Penalización: ${penalizacion:.2f}. Detalle: {ultimo_evento.get('detalle', 'N/A')}")
#         return reserva

#     except (ValueError, ConflictoReservaError, TransicionEstadoInvalida) as e:
#         print(f"  ERROR en Cancelación: {e}")
#         return None

# def ejecutar_no_show(reserva):
#     """Escenario de No-Show."""
#     print(f"\n--- Escenario 3: Marcar No-Show ---")
#     try:
#         print(f"  Intentando marcar 'no_show' para Reserva {reserva.id_reserva}. Estado actual: {reserva.estado}")
#         reserva.marcar_no_show(motivo="El cliente no llegó a la hora.")
#         print(f"  Reserva {reserva.id_reserva} marcada como No-Show. Estado: {reserva.estado}")

#     except TransicionEstadoInvalida as e:
#         print(f"  ERROR en No-Show: {e}")

# def ejecutar_conflicto_mantencion(cancha, inicio_mantencion, fin_mantencion, inicio_reserva, fin_reserva):
#     """Escenario de Intento de Reserva en Bloque de Mantención."""
#     print(f"\n--- Escenario 4: Intento de Reserva en Mantención (Cancha: {cancha.nombre}) ---")
#     try:
#         # Bloquear la cancha
#         cancha.bloquear_mantencion(inicio_mantencion, fin_mantencion)
#         print(f"  -> Bloqueo de mantención agregado: {inicio_mantencion} a {fin_mantencion}.")

#         # Intentar reservar en el bloque
#         reserva = Reserva(cancha, "Cliente Mantencion", inicio_reserva, fin_reserva)
#         reserva.cotizar(TarifaDiurna.get_instance())
#         reserva.confirmar(motivo="Prueba de conflicto.")

#         print(f"  ¡Reserva {reserva.id_reserva} confirmada! (Esto no debería pasar si hay solape).")

#     except ConflictoReservaError as e:
#         print(f"  Bloqueo exitoso. Reserva rechazada por Conflicto: {e}")
#         # Desbloquear para que la cancha pueda usarse después

#     except Exception as e:
#         print(f"  -> ERROR inesperado: {e}")


# def ejecutar_solape(cancha, inicio, fin):
#     """Escenario de Intento de Solape (misma cancha)."""
#     print(f"\n---  Escenario 5: Intento de Solape de Reserva (Cancha: {cancha.nombre}) ---")
#     try:
#         # Confirmada
#         reserva_base = Reserva(cancha, "Cliente Base", inicio, fin)
#         reserva_base.cotizar(TarifaDiurna.get_instance())
#         reserva_base.confirmar("Reserva base ya confirmada.")
#         print(f"  -> Reserva Base {reserva_base.id_reserva} confirmada: {inicio} a {fin}.")

#         # Reserva 2: Intenta solapar
#         reserva_solape = Reserva(cancha, "Cliente Solape", inicio, fin)
#         reserva_solape.cotizar(TarifaDiurna.get_instance())
#         reserva_solape.confirmar("Intento de solape.")

#         print(f"  ¡Reserva {reserva_solape.id_reserva} confirmada! (Esto no debería pasar).")

#     except ConflictoReservaError as e:
#         print(f" Bloqueo exitoso. Reserva rechazada por Conflicto: {e}")

#     except Exception as e:
#         print(f"  ERROR inesperado: {e}")

# if __name__ == "__main__":
#     cancha_a, cancha_b = configurar_entorno()
#     ahora = datetime.datetime.now()

#     # Fechas de Prueba
#     #  Hoy en la tarde
#     inicio_diurna = ahora.replace(hour=14, minute=0, second=0, microsecond=0) + datetime.timedelta(days=2)
#     fin_diurna = inicio_diurna + datetime.timedelta(hours=1, minutes=30) # 1.5 horas

#     # 2. Sábado por la mañana 
#     # Busca el próximo Sábado
#     dias_hasta_sabado = (5 - ahora.weekday() + 7) % 7
#     if dias_hasta_sabado == 0: dias_hasta_sabado = 7
#     inicio_fds = (ahora + datetime.timedelta(days=dias_hasta_sabado)).replace(hour=10, minute=0, second=0, microsecond=0)
#     fin_fds = inicio_fds + datetime.timedelta(hours=2) # 2 horas

#     # --- EJECUCIÓN DE ESCENARIOS ---

#     # Escenario 1: Cotizar y Confirmar 
#     reserva_confirmada = ejecutar_cotizar_confirmar(
#         cancha=cancha_a,
#         cliente="Juan Pérez",
#         inicio=inicio_diurna,
#         fin=fin_diurna,
#         tarifa=TarifaDiurna.get_instance()
#     )

#     # Escenario de Demostración de Prioridad de Tarifa 
#     # La TarifaDiurna se le pasa, pero el cálculo usará TarifaFinDeSemana si cae en Sábado/Domingo.
#     reserva_fds = ejecutar_cotizar_confirmar(
#         cancha=cancha_b,
#         cliente="María García",
#         inicio=inicio_fds,
#         fin=fin_fds,
#         tarifa=TarifaDiurna.get_instance() 
#     )
#     if reserva_fds:
#         print(f"  VERIFICACIÓN FDS: Desglose muestra: {reserva_fds.desglose_tarifa[0]['tipo_tarifa']}")


#     # Escenario 1: Cancelación Flexible 
#     # Usamos una reserva que empieza muy pronto para forzar el 20%
#     inicio_cercano = ahora + datetime.timedelta(hours=5)
#     fin_cercano = inicio_cercano + datetime.timedelta(hours=1)
#     reserva_cercana = Reserva(cancha_a, "Cliente Cerca", inicio_cercano, fin_cercano)
#     reserva_cercana.cotizar(TarifaDiurna.get_instance())
#     reserva_cercana.confirmar("Confirmada para prueba de cancelación.")
#     ejecutar_cancelacion(reserva_cercana, CancelacionFlexible)


#     # Escenario 2: Cancelación Estricta (50%)
#     if reserva_confirmada:
#         ejecutar_cancelacion(reserva_confirmada, CancelacionEstricta)


#     # Escenario 3: No-Show
#     # Usamos la reserva FDS para marcar No-Show
#     if reserva_fds:
#         ejecutar_no_show(reserva_fds)


#     # Escenario 4: Intento en Mantención
#     mantencion_inicio = ahora + datetime.timedelta(days=7, hours=10)
#     mantencion_fin = mantencion_inicio + datetime.timedelta(hours=3)
#     reserva_conflicto_mantencion_inicio = mantencion_inicio
#     reserva_conflicto_mantencion_fin = mantencion_inicio + datetime.timedelta(hours=1)
#     ejecutar_conflicto_mantencion(
#         cancha=cancha_a,
#         inicio_mantencion=mantencion_inicio,
#         fin_mantencion=mantencion_fin,
#         inicio_reserva=reserva_conflicto_mantencion_inicio,
#         fin_reserva=reserva_conflicto_mantencion_fin
#     )

#     # Escenario 5: Solape
#     solape_inicio = ahora + datetime.timedelta(days=10, hours=15)
#     solape_fin = solape_inicio + datetime.timedelta(hours=1)
#     ejecutar_solape(cancha_b, solape_inicio, solape_fin)
    
#---------------------------------------------------- Ejercicio 4 ------------------------------------------------
# import datetime
# from ejercicio4.ReciclajeDomiliciliarioConPuntosIncentivo import Suscriptor, Retiro, MATERIALES_DISPONIBLES, ESTRATEGIA_PESO,DominioError, TransicionEstadoInvalida, AvisoApp, get_semana_calendario

# # --- Funciones de Escenario ---

# def simular_registro_y_validacion(suscriptor: Suscriptor, material_tipo: str, kg: float, fecha: datetime.datetime):
#     """Registra y luego intenta validar un retiro."""
#     print(f"\n--- Simulación de Retiro (ID Suscriptor: {suscriptor.id_suscriptor}) ---")
#     print(f"  -> Intento: {material_tipo}, {kg} kg. (Fecha: Semana {get_semana_calendario(fecha)})")

#     try:
#         # Registro del Retiro
#         retiro = Retiro(suscriptor, material_tipo, kg, fecha)
#         print(f"  -> Retiro {retiro.id_retiro} registrado. Estado: {retiro.estado}")

#         # Validación del Retiro
#         es_validado = retiro.validar_retiro()

#         if es_validado:
#             print(f"  Retiro {retiro.id_retiro} VALIDADO. Puntos: {retiro.puntos_calculados:.2f}")
#             print(f"  Nuevo Saldo Suscriptor: {suscriptor.saldo_puntos:.2f} puntos")
#             print(f"  Retiros validados en la semana: {suscriptor.retiros_validados_semana}")
#         else:
#             print(f"  Retiro {retiro.id_retiro} RECHAZADO.")
#             print(f"  Motivo: {retiro.historial_eventos[-1]['detalle']}")

#         return retiro

#     except (ValueError, DominioError, TransicionEstadoInvalida) as e:
#         print(f" ERROR de Dominio/Validación: {e}")
#         return None

# def ejecutar_escenario_peso_excedente(suscriptor: Suscriptor, material_tipo: str, kg_excedente: float, fecha: datetime.datetime):
#     """Demuestra la aplicación de la Estrategia de Rechazo."""
#     print(f"\n--- Escenario: Estrategia de Peso (Estrategia: {ESTRATEGIA_PESO}) ---")
#     material = MATERIALES_DISPONIBLES[material_tipo]
#     print(f" Intento de Retiro de {material_tipo} con {kg_excedente} kg.")
#     print(f" Límite Máx. por Bolsa: {material.max_kg_por_bolsa} kg.")

#     simular_registro_y_validacion(suscriptor, material_tipo, kg_excedente, fecha)


# def ejecutar_escenario_bono_semanal(suscriptor: Suscriptor):
#     """Demuestra la aplicación del Bono Semanal (+10 puntos)."""
#     print(f"\n---  Escenario: Bonificación Semanal (≥ 3 retiros) ---")

#     hoy = datetime.datetime.now()
#     # Asegurar que todos los retiros caigan en la misma semana calendario (misma fecha de simulación)
#     fecha_base = hoy.replace(hour=10, minute=0, second=0, microsecond=0)

#     # Contador: 1 
#     retiro1 = simular_registro_y_validacion(suscriptor, "PapelCarton", 5.0, fecha_base)

#     # Contador: 2
#     retiro2 = simular_registro_y_validacion(suscriptor, "Plastico", 3.0, fecha_base + datetime.timedelta(hours=1))

#     # Contador: 3 - Debería activar el bono
#     print("\n Tercer Retiro de la semana: ¡Espera el bono! <<<")
#     saldo_antes = suscriptor.saldo_puntos
#     retiro3 = simular_registro_y_validacion(suscriptor, "Vidrio", 4.5, fecha_base + datetime.timedelta(hours=2))

#     if retiro3 and retiro3.estado == 'validado':
#         bono_aplicado = suscriptor.saldo_puntos - saldo_antes - retiro3.puntos_calculados
#         print(f"  VERIFICACIÓN DE BONO: Se aplicó un bono de {bono_aplicado:.2f} puntos.")
#         print(f"  Historial de Suscriptor: El último evento es 'bono_aplicado': {suscriptor.historial_eventos[-1]['tipo']}")

#     # Cuarto Retiro (No debería activar otro bono)
#     print("\n Cuarto Retiro de la semana: El bono ya se aplicó. <<<")
#     saldo_antes_4 = suscriptor.saldo_puntos
#     simular_registro_y_validacion(suscriptor, "PapelCarton", 10.0, fecha_base + datetime.timedelta(hours=3))
#     bono_aplicado_4 = suscriptor.saldo_puntos - saldo_antes_4 - (retiro4.puntos_calculados if 'retiro4' in locals() and retiro4 else 0)
#     if abs(bono_aplicado_4) < 0.01:
#         print("  VERIFICACIÓN DE BONO: No se aplicó un bono duplicado. Correcto.")
#     else:
#         print(f"   ERROR: Se aplicó un bono duplicado de {bono_aplicado_4:.2f} puntos.")

# # --- Bloque Principal de Ejecución ---
# if __name__ == "__main__":
#     print("--- Sistema de Reciclaje Domiciliario ---")
#     print(f"Estrategia de Excedente de Peso: **{ESTRATEGIA_PESO}**")

#     # Creación de Suscriptor
#     suscriptor_principal = Suscriptor("Avenida Siempre Viva 742")
#     print(f"\n Suscriptor creado (ID: {suscriptor_principal.id_suscriptor}, Dirección: {suscriptor_principal.direccion})")
#     print("-" * 40)

#     # Escenario de Bonificación Semanal (Acumula 3 retiros para el bono)
#     ejecutar_escenario_bono_semanal(suscriptor_principal)
#     print("-" * 40)

#     # 3. Escenario de Exceso de Peso
#     fecha_exceso = datetime.datetime.now() + datetime.timedelta(days=1)
#     ejecutar_escenario_peso_excedente(suscriptor_principal, "Vidrio", 7.5, fecha_exceso)
#     print("-" * 40)

#     #  Límite de Peso (Plástico con kg válido)
#     ejecutar_escenario_peso_excedente(suscriptor_principal, "Plastico", 6.0, fecha_exceso + datetime.timedelta(days=1))
#     print("-" * 40)

#     # Demostración de Trazabilidad
#     print("\n--- Escenario: Trazabilidad y Aviso ---")
#     AvisoApp().enviar(suscriptor_principal, "Gracias por reciclar. ¡Tienes un nuevo bono!")
#     print(f"  -> Último evento del Suscriptor: {suscriptor_principal.historial_eventos[-1]['tipo']}")
#     if suscriptor_principal._retiros:
#         retiro_demo = suscriptor_principal._retiros[0]
#         print(f"  Trazabilidad del Retiro {retiro_demo.id_retiro}: {len(retiro_demo.historial_eventos)} eventos registrados.")
#         print(f"  Fecha Último Cambio del Retiro: {retiro_demo.fecha_ultimo_cambio.strftime('%Y-%m-%d %H:%M:%S')}")

#     print("\n--- Saldo final de puntos: " + f"{suscriptor_principal.saldo_puntos:.2f} ---")