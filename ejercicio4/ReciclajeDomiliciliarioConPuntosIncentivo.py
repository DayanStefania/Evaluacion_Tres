# materiales_y_suscriptores.py
import datetime
from abc import ABC, abstractmethod
import math

# --- Constantes y Utilidades ---

ESTRATEGIA_PESO = "RECHAZO"

class DominioError(Exception):
    """Excepción para errores de validación de dominio."""
    pass

class TransicionEstadoInvalida(Exception):
    """Excepción para transiciones de estado no permitidas."""
    pass

def get_semana_calendario(dt: datetime.datetime) -> int:
    """Devuelve el número de semana calendario (ISO week)."""
    return dt.isocalendar()[1]

def registrar_evento(historial, tipo, detalle, monto=None):
    """Función auxiliar para registrar eventos de trazabilidad."""
    evento = {
        "timestamp": datetime.datetime.now(),
        "tipo": tipo,
        "detalle": detalle
    }
    if monto is not None:
        evento["monto"] = round(monto, 2)
    historial.append(evento)


# --- Modelo 3 ---

class Material(ABC):
    """Clase abstracta para definir puntaje y límite por bolsa."""

    def __init__(self, puntos_por_kg, max_kg):
        self._puntos_por_kg = puntos_por_kg
        self._max_kg_por_bolsa = max_kg

    @abstractmethod
    def puntos(self, kg: float) -> float:
        """Calcula los puntos basados en el peso (kg)."""
        pass

    @property
    def max_kg_por_bolsa(self) -> float:
        """Límite de peso por bolsa para este material."""
        return self._max_kg_por_bolsa

class Plastico(Material):
    PUNTOS_KG = 2.5
    MAX_KG = 8.0

    def __init__(self):
        super().__init__(self.PUNTOS_KG, self.MAX_KG)

    def puntos(self, kg: float) -> float:
        return kg * self._puntos_por_kg

class Vidrio(Material):
    PUNTOS_KG = 1.0
    MAX_KG = 5.0 

    def __init__(self):
        super().__init__(self.PUNTOS_KG, self.MAX_KG)

    def puntos(self, kg: float) -> float:
        return kg * self._puntos_por_kg

class PapelCarton(Material):
    PUNTOS_KG = 1.5
    MAX_KG = 15.0

    def __init__(self):
        super().__init__(self.PUNTOS_KG, self.MAX_KG)

    def puntos(self, kg: float) -> float:
        # Se puede aplicar una merma o fórmula diferente si se necesitara,
        # pero aquí se usa la fórmula lineal simple.
        return kg * self._puntos_por_kg

# Para usar como referencia estática
MATERIALES_DISPONIBLES = {
    "Plastico": Plastico(),
    "Vidrio": Vidrio(),
    "PapelCarton": PapelCarton()
}


# --- Suscriptor ---

class Suscriptor:
    """Titular del servicio y acumulador de puntos."""
    _next_id = 1
    ESTADOS_VALIDOS = {'habilitado', 'inhabilitado'}

    def __init__(self, direccion: str):
        self.id_suscriptor = Suscriptor._next_id
        Suscriptor._next_id += 1
        if not direccion:
            raise ValueError("La dirección no puede estar vacía.")

        self.direccion = direccion
        self._saldo_puntos = 0.0
        self._estado = 'habilitado'
        self._historial_eventos = [] 
        self._retiros = [] 
        # Almacena el número de semana del último bono aplicado 
        self._ultima_semana_bono = None

        registrar_evento(self._historial_eventos, "creacion", f"Suscriptor creado en {direccion}.")

    @property
    def saldo_puntos(self):
        return round(self._saldo_puntos, 2)

    @property
    def historial_eventos(self):
        return self._historial_eventos

    @property
    def estado(self):
        return self._estado

    @property
    def retiros_validados_semana(self):
        """Conteo de retiros validados en la semana calendario vigente."""
        hoy = datetime.datetime.now()
        semana_actual = get_semana_calendario(hoy)
        count = 0
        for retiro in self._retiros:
            if retiro.estado == 'validado':
                # Solo contamos retiros validados en la semana actual
                if get_semana_calendario(retiro.fecha) == semana_actual:
                    count += 1
        return count

    def _acreditar_puntos(self, puntos: float, tipo: str, detalle: str):
        """Operación interna para sumar puntos (única forma de mutar saldo_puntos)."""
        if puntos <= 0: return

        self._saldo_puntos += puntos
        registrar_evento(self._historial_eventos, tipo, detalle, puntos)

    # --- Modelo 4: BonoSemanal---
    def verificar_y_aplicar_bono_semanal(self):
        """Aplica +10 puntos si hay >= 3 retiros validados en la semana y no se ha dado bono."""
        hoy = datetime.datetime.now()
        semana_actual = get_semana_calendario(hoy)

        if self.retiros_validados_semana >= 3:
            if self._ultima_semana_bono != semana_actual:
                BONO = 10.0
                self._acreditar_puntos(
                    BONO,
                    "bono_aplicado",
                    f"Bonificación semanal de {BONO} puntos por acumular {self.retiros_validados_semana} retiros validados en la semana {semana_actual}."
                )
                self._ultima_semana_bono = semana_actual
                return True
        return False


# --- Modelo 2: Retiro ---

class Retiro:
    """Registro de material entregado para reciclaje."""
    _next_id = 1
    ESTADOS_VALIDOS = {'registrado', 'validado', 'rechazado'}

    def __init__(self, suscriptor: Suscriptor, material_tipo: str, kg: float, fecha: datetime.datetime):
        if kg <= 0:
            raise ValueError("El peso (kg) debe ser mayor que cero.")
        if material_tipo not in MATERIALES_DISPONIBLES:
            raise ValueError(f"Material '{material_tipo}' no es un tipo válido.")

        self.id_retiro = Retiro._next_id
        Retiro._next_id += 1
        self._suscriptor = suscriptor
        self.fecha = fecha
        self._material = MATERIALES_DISPONIBLES[material_tipo]
        self.kg = kg
        self._estado = 'registrado'
        self._historial_eventos = []
        self._puntos_calculados = None

        self._suscriptor._retiros.append(self)

        registrar_evento(self._historial_eventos, "registrado", f"Retiro registrado: {material_tipo}, {kg} kg.")

    @property
    def suscriptor(self):
        return self._suscriptor

    @property
    def material(self):
        return self._material

    @property
    def estado(self):
        return self._estado

    @property
    def puntos_calculados(self):
        return self._puntos_calculados

    @property
    def historial_eventos(self):
        return self._historial_eventos

    @property
    def fecha_ultimo_cambio(self):
        """Último timestamp del historial."""
        if self._historial_eventos:
            return self._historial_eventos[-1]['timestamp']
        return None

    def _cambiar_estado(self, nuevo_estado: str):
        """Valida y cambia el estado de la reserva."""
        transiciones = {
            'registrado': ['validado', 'rechazado'],
            'validado': [],
            'rechazado': []
        }
        if nuevo_estado not in transiciones.get(self._estado, []):
            raise TransicionEstadoInvalida(f"Transición de '{self._estado}' a '{nuevo_estado}' no permitida.")

        self._estado = nuevo_estado

    def validar_retiro(self):
        """Procede si está 'registrado', cumple el límite de peso y suscriptor habilitado."""
        if self.estado != 'registrado':
            raise TransicionEstadoInvalida("Solo se puede validar un retiro en estado 'registrado'.")
        if self.suscriptor.estado != 'habilitado':
            raise DominioError(f"Suscriptor {self.suscriptor.id_suscriptor} no está habilitado.")

        # Aplicar Estrategia de Límite por Bolsa
        if self.kg > self.material.max_kg_por_bolsa:
            self.rechazar_retiro(f"Excede peso máximo por bolsa ({self.material.max_kg_por_bolsa} kg) - Estrategia: {ESTRATEGIA_PESO}.")
            return False 

        # Calcular Puntos
        puntos_obtenidos = self.material.puntos(self.kg)
        if puntos_obtenidos < 0:
            raise DominioError("El cálculo de puntos resultó negativo.")

        # Acreditar Puntos y Fijar Campos de Solo Lectura
        self.suscriptor._acreditar_puntos(
            puntos_obtenidos,
            "puntos_acreditados",
            f"Puntos por Retiro {self.id_retiro} de {self.material.__class__.__name__} ({self.kg} kg)."
        )
        self._puntos_calculados = round(puntos_obtenidos, 2)

        # Cambiar Estado y Registrar Evento
        self._cambiar_estado('validado')
        registrar_evento(self._historial_eventos, "validado", f"Retiro validado. Puntos obtenidos: {self.puntos_calculados}.", self.puntos_calculados)

        # Verificar Bono Semanal (si aplica)
        self.suscriptor.verificar_y_aplicar_bono_semanal()

        return True

    def rechazar_retiro(self, motivo: str):
        """Rechaza el retiro y registra evento."""
        if self.estado != 'registrado':
            raise TransicionEstadoInvalida("Solo se puede rechazar un retiro en estado 'registrado'.")

        self._cambiar_estado('rechazado')
        registrar_evento(self._historial_eventos, "rechazado", f"Retiro rechazado. Motivo: {motivo}")


# --- Modelo 5: Aviso ---
class Aviso(ABC):
    """Clase abstracta para comunicación."""
    @abstractmethod
    def enviar(self, suscriptor: Suscriptor, mensaje: str):
        pass

class AvisoApp(Aviso):
    def enviar(self, suscriptor: Suscriptor, mensaje: str):
        registrar_evento(suscriptor.historial_eventos, "aviso_enviado", f"Aviso App enviado: {mensaje}")
        return True
    