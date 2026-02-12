# modelos.py
import datetime
from abc import ABC, abstractmethod
import math

# --- Clases de Utilidad y Auxiliares ---

def redondear_monto(monto):
    """Redondea un monto a 2 decimales, mitad arriba."""
    return round(monto * 100) / 100

class ConflictoReservaError(Exception):
    """Excepción para errores de solape o mantención."""
    pass

class TransicionEstadoInvalida(Exception):
    """Excepción para transiciones de estado no permitidas."""
    pass

class CalendarioCancha:
    """Modelo 2: Encapsula la indisponibilidad por mantención."""
    def __init__(self):
        # Lista de tuplas: [(inicio_datetime, fin_datetime), ...]
        self.mantencion = []

    def agregar(self, inicio, fin):
        """Agrega un bloque de mantención validando solape interno."""
        if inicio >= fin:
            raise ValueError("Inicio debe ser anterior a fin.")

        # Validar no solape con bloques existentes
        for blk_inicio, blk_fin in self.mantencion:
            # Revisa si el nuevo intervalo solapa con un bloque existente
            if max(inicio, blk_inicio) < min(fin, blk_fin):
                raise ConflictoReservaError("El bloque de mantención solapa con uno existente.")

        self.mantencion.append((inicio, fin))
        self.mantencion.sort(key=lambda x: x[0]) # Mantener ordenado
        return True

    def intersecta(self, inicio, fin):
        """Verifica si el intervalo propuesto intersecta un bloque de mantención."""
        if inicio >= fin: return False

        for blk_inicio, blk_fin in self.mantencion:
            # max(inicio, blk_inicio) < min(fin, blk_fin) es la condición de solape
            if max(inicio, blk_inicio) < min(fin, blk_fin):
                return True
        return False

# --- Modelo 1: Cancha ---

class Cancha:
    """Modelo 1: Recurso reservable."""
    _next_id = 1
    _reservas = {} # Almacén global para todas las reservas (para evitar solapes)

    def __init__(self, nombre):
        self.id_cancha = Cancha._next_id
        Cancha._next_id += 1
        if not nombre:
            raise ValueError("El nombre de la cancha no puede estar vacío.")
        self.nombre = nombre
        self._calendario_mantencion = CalendarioCancha() # Solo lectura
        self._historial_eventos = [] # Solo lectura
        self._reservas_cancha = [] # Reservas asociadas a esta cancha

        self._registrar_evento("creacion", f"Cancha {nombre} creada.")

    # Propiedades de solo lectura
    @property
    def calendario_mantencion(self):
        return self._calendario_mantencion

    @property
    def historial_eventos(self):
        return self._historial_eventos

    def _registrar_evento(self, tipo, detalle, monto=None):
        """Registra un evento con trazabilidad mínima."""
        evento = {
            "timestamp": datetime.datetime.now(),
            "tipo": tipo,
            "detalle": detalle
        }
        if monto is not None:
            evento["monto"] = redondear_monto(monto)

        self._historial_eventos.append(evento)

    def bloquear_mantencion(self, inicio, fin):
        """Agrega un intervalo al calendario de mantención."""
        self._calendario_mantencion.agregar(inicio, fin)
        self._registrar_evento("mantencion_bloqueada", f"Bloqueo de mantención: {inicio} a {fin}")

    def get_reservas_activas(self):
        """Devuelve las reservas no canceladas para validación de solape."""
        return [r for r in self._reservas_cancha if r.estado in ['creada', 'cotizada', 'confirmada']]

# --- Modelo 4: Tarifa (Abstracta) y Subtipos ---

class Tarifa(ABC):
    """Modelo 4: Clase abstracta para cálculo de importe."""
    def __init__(self, valor_hora):
        self.valor_hora = valor_hora

    @abstractmethod
    def calcular_importe(self, inicio, fin):
        """Calcula el importe total y desglose. Debe ser implementado por subtipos."""
        pass

    def _segmentar_por_minutos(self, inicio, fin, es_fin_de_semana_prioritario):
        """Segmenta el intervalo total por minuto para aplicar la tarifa correcta."""
        total_minutos = int((fin - inicio).total_seconds() / 60)
        desglose = []
        total_a_cobrar = 0

        for i in range(total_minutos):
            minuto_actual = inicio + datetime.timedelta(minutes=i)
            minuto_siguiente = minuto_actual + datetime.timedelta(minutes=1)

            # Determinar el tipo de tarifa para este minuto
            tarifa_aplicable = self._determinar_tarifa_minuto(minuto_actual, es_fin_de_semana_prioritario)

            if tarifa_aplicable:
                # La Tarifa FinDeSemana tiene prioridad y es un subtipo de Tarifa.
                # Para simplificar, asumiremos un valor_hora base para todos los subtipos,
                # pero el cálculo se realiza usando la Tarifa más prioritaria.

                valor_minuto = tarifa_aplicable.valor_hora / 60
                subtotal = valor_minuto
                total_a_cobrar += subtotal

                # Agregar al desglose (simplificado por minuto)
                if desglose and desglose[-1]['tipo_tarifa'] == tarifa_aplicable.__class__.__name__:
                    # Agrupar minutos consecutivos con la misma tarifa
                    desglose[-1]['hasta'] = minuto_siguiente
                    desglose[-1]['minutos'] += 1
                    desglose[-1]['subtotal'] += subtotal
                else:
                    desglose.append({
                        'desde': minuto_actual,
                        'hasta': minuto_siguiente,
                        'tipo_tarifa': tarifa_aplicable.__class__.__name__,
                        'minutos': 1,
                        'valor_hora': tarifa_aplicable.valor_hora,
                        'subtotal': subtotal
                    })

        # Redondear subtotales en el desglose
        for tramo in desglose:
            tramo['subtotal'] = redondear_monto(tramo['subtotal'])

        return redondear_monto(total_a_cobrar), desglose

    def _determinar_tarifa_minuto(self, dt_minuto, es_fin_de_semana_prioritario):
        """Determina la Tarifa más prioritaria para un minuto dado."""
        # 1. Prioridad: TarifaFinDeSemana (sábado/domingo)
        if es_fin_de_semana_prioritario(dt_minuto):
            return TarifaFinDeSemana.get_instance() # Debe tener el valor_hora correcto

        # 2. Prioridad: Diurna (08:00–19:59)
        hora = dt_minuto.hour
        minuto = dt_minuto.minute
        if (8 * 60) <= (hora * 60 + minuto) <= (19 * 60 + 59):
            return TarifaDiurna.get_instance()

        # 3. Prioridad: Nocturna (20:00–07:59)
        # Esto cubre de 20:00:00 a 23:59:59 y de 00:00:00 a 07:59:59
        return TarifaNocturna.get_instance()


class TarifaDiurna(Tarifa):
    _instance = None
    VALOR_HORA = 50.00 # Ejemplo

    @staticmethod
    def get_instance():
        if TarifaDiurna._instance is None:
            TarifaDiurna._instance = TarifaDiurna(TarifaDiurna.VALOR_HORA)
        return TarifaDiurna._instance

    def es_fin_de_semana_prioritario(self, dt):
        """Sábado (5) o Domingo (6) en weekday()"""
        return dt.weekday() >= 5

    def calcular_importe(self, inicio, fin):
        if inicio >= fin:
            raise ValueError("Inicio debe ser anterior a fin.")
        return self._segmentar_por_minutos(inicio, fin, self.es_fin_de_semana_prioritario)

class TarifaNocturna(Tarifa):
    _instance = None
    VALOR_HORA = 65.00 # Ejemplo

    @staticmethod
    def get_instance():
        if TarifaNocturna._instance is None:
            TarifaNocturna._instance = TarifaNocturna(TarifaNocturna.VALOR_HORA)
        return TarifaNocturna._instance

    def es_fin_de_semana_prioritario(self, dt):
        """Sábado (5) o Domingo (6) en weekday()"""
        return dt.weekday() >= 5

    def calcular_importe(self, inicio, fin):
        if inicio >= fin:
            raise ValueError("Inicio debe ser anterior a fin.")
        return self._segmentar_por_minutos(inicio, fin, self.es_fin_de_semana_prioritario)

class TarifaFinDeSemana(Tarifa):
    _instance = None
    VALOR_HORA = 80.00 # Ejemplo, es el más caro por su prioridad

    @staticmethod
    def get_instance():
        if TarifaFinDeSemana._instance is None:
            TarifaFinDeSemana._instance = TarifaFinDeSemana(TarifaFinDeSemana.VALOR_HORA)
        return TarifaFinDeSemana._instance

    def es_fin_de_semana_prioritario(self, dt):
        """Sábado (5) o Domingo (6) en weekday()"""
        return dt.weekday() >= 5

    def calcular_importe(self, inicio, fin):
        # La TarifaFinDeSemana es un subtipo, pero su cálculo se realiza realmente
        # dentro de la lógica de segmentación general (_segmentar_por_minutos)
        # para aplicar la prioridad.
        # Aquí, simplemente llama a la segmentación con la lógica de prioridad.
        if inicio >= fin:
            raise ValueError("Inicio debe ser anterior a fin.")
        return self._segmentar_por_minutos(inicio, fin, self.es_fin_de_semana_prioritario)


# --- Modelo 5: PoliticaCancelacion (Abstracta) y Subtipos ---

class PoliticaCancelacion(ABC):
    """Modelo 5: Clase abstracta para determinar penalización."""
    @abstractmethod
    def penalizacion(self, horas_previas, importe):
        """Calcula el monto de penalización y el motivo."""
        pass

class CancelacionFlexible(PoliticaCancelacion):
    def penalizacion(self, horas_previas, importe):
        if horas_previas < 0 or importe < 0:
            raise ValueError("Valores inválidos para penalización.")

        if horas_previas >= 24:
            monto = 0.0
            motivo = "Cancelación con 24+ horas de anticipación (0% penalización)."
        else:
            monto = importe * 0.20 # 20%
            motivo = "Cancelación con menos de 24 horas (20% penalización)."

        return redondear_monto(monto), motivo

class CancelacionEstricta(PoliticaCancelacion):
    def penalizacion(self, horas_previas, importe):
        if horas_previas < 0 or importe < 0:
            raise ValueError("Valores inválidos para penalización.")

        monto = importe * 0.50 # 50%
        motivo = "Política estricta (50% penalización)."

        return redondear_monto(monto), motivo

# --- Modelo 3: Reserva ---

class Reserva:
    """Modelo 3: Solicitud/ocupación de una cancha."""
    _next_id = 1
    ESTADOS_VALIDOS = {'creada', 'cotizada', 'confirmada', 'cancelada', 'no_show'}

    def __init__(self, cancha, cliente, inicio, fin):
        if inicio >= fin:
            raise ValueError("Inicio debe ser anterior a fin.")

        self.id_reserva = Reserva._next_id
        Reserva._next_id += 1
        self._cancha = cancha # Referencia a Cancha (solo lectura)
        self.cliente = cliente
        self.inicio = inicio
        self.fin = fin
        self._estado = 'creada'
        self._importe = None # Solo lectura (fijado por cotización/confirmación)
        self._desglose_tarifa = [] # Solo lectura
        self._historial_eventos = [] # Solo lectura

        # Añadir la reserva a la lista de reservas de la cancha
        self._cancha._reservas_cancha.append(self)
        self._registrar_evento("creacion", f"Reserva creada por {cliente} para {cancha.nombre}")

    # Propiedades de solo lectura
    @property
    def cancha(self):
        return self._cancha

    @property
    def estado(self):
        return self._estado

    @property
    def importe(self):
        return self._importe

    @property
    def desglose_tarifa(self):
        return self._desglose_tarifa

    @property
    def historial_eventos(self):
        return self._historial_eventos

    def _cambiar_estado(self, nuevo_estado):
        """Valida y cambia el estado de la reserva."""
        transiciones = {
            'creada': ['cotizada', 'confirmada', 'cancelada'],
            'cotizada': ['confirmada', 'cancelada'],
            'confirmada': ['cancelada', 'no_show'],
            'cancelada': [],
            'no_show': []
        }
        if nuevo_estado not in transiciones.get(self._estado, []):
            raise TransicionEstadoInvalida(f"Transición de '{self._estado}' a '{nuevo_estado}' no permitida.")

        self._estado = nuevo_estado

    def _registrar_evento(self, tipo, detalle, monto=None):
        """Registra un evento con trazabilidad mínima."""
        evento = {
            "timestamp": datetime.datetime.now(),
            "tipo": tipo,
            "detalle": detalle
        }
        if monto is not None:
            evento["monto"] = redondear_monto(monto)

        self._historial_eventos.append(evento)
        self.cancha._registrar_evento(f"reserva_{tipo}", f"Reserva {self.id_reserva}: {detalle}", monto)

    def cotizar(self, tarifa: Tarifa):
        """Calcula y fija el importe (solo lectura) y desglose_tarifa."""
        if self._estado not in ['creada']:
            raise TransicionEstadoInvalida("Solo se puede cotizar una reserva 'creada'.")

        total, desglose = tarifa.calcular_importe(self.inicio, self.fin)

        # Fija los campos de solo lectura
        self._importe = total
        self._desglose_tarifa = desglose

        self._cambiar_estado('cotizada')
        self._registrar_evento("cotizada", f"Reserva cotizada. Importe: {total}", total)
        return total

    def confirmar(self, motivo=""):
        """Valida solape y mantención; cambia a 'confirmada'."""
        if self._estado not in ['creada', 'cotizada']:
            raise TransicionEstadoInvalida("Solo se puede confirmar una reserva 'creada' o 'cotizada'.")

        # 1. Validación de Mantención
        if self.cancha.calendario_mantencion.intersecta(self.inicio, self.fin):
            raise ConflictoReservaError(f"Conflicto: La reserva intersecta un bloque de mantención de la cancha {self.cancha.nombre}.")

        # 2. Validación de Solape con otras reservas activas (no canceladas)
        reservas_activas = self.cancha.get_reservas_activas()
        for otra_reserva in reservas_activas:
            if otra_reserva.id_reserva != self.id_reserva:
                # Condición de solape: max(inicio, otro_inicio) < min(fin, otro_fin)
                if max(self.inicio, otra_reserva.inicio) < min(self.fin, otra_reserva.fin):
                    raise ConflictoReservaError(f"Conflicto: Solape con la Reserva {otra_reserva.id_reserva} (Estado: {otra_reserva.estado}).")

        if self._importe is None:
            raise ValueError("La reserva debe ser cotizada antes de confirmarse.")

        self._cambiar_estado('confirmada')
        self._registrar_evento("confirmada", f"Reserva confirmada. {motivo}", self.importe)
        return True

    def cancelar(self, motivo, politica: PoliticaCancelacion):
        """Calcula penalización, cambia a 'cancelada'."""
        if self._estado not in ['creada', 'cotizada', 'confirmada']:
            raise TransicionEstadoInvalida("Solo se puede cancelar una reserva 'creada', 'cotizada' o 'confirmada'.")
        if self._importe is None:
            raise ValueError("El importe debe estar fijado para calcular la penalización.")

        # Calcular horas previas a la reserva
        ahora = datetime.datetime.now()
        delta = self.inicio - ahora
        horas_previas = delta.total_seconds() / 3600

        # Calcular penalización
        monto_penalizacion, detalle_penalizacion = politica.penalizacion(horas_previas, self.importe)

        self._cambiar_estado('cancelada')
        self._registrar_evento("cancelada", f"Reserva cancelada: {motivo}. Penalización: {detalle_penalizacion}", monto_penalizacion)
        return monto_penalizacion

    def marcar_no_show(self, motivo=""):
        """Marca como 'no_show'."""
        if self._estado != 'confirmada':
            raise TransicionEstadoInvalida("Solo se puede marcar 'no_show' si está 'confirmada'.")

        # Nota: La penalización por no-show no fue detallada como polimórfica,
        # se asume que solo se cambia el estado. Si se requiere penalización,
        # se debe implementar la lógica aquí (e.g., usar una política por defecto).

        self._cambiar_estado('no_show')
        self._registrar_evento("no_show", f"El cliente no se presentó. {motivo}")
        