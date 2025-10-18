# domain.py

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from abc import ABC, abstractmethod
import uuid

# --- Excepciones Personalizadas ---
class AgendaError(Exception):
    """Excepción base para errores de la Agenda."""
    pass

class IdDuplicadoError(AgendaError):
    """Se lanza al intentar agregar una Cita con un ID ya existente."""
    pass

class SolapamientoError(AgendaError):
    """Se lanza al intentar agregar/confirmar una Cita que se solapa con otra."""
    pass

class TransicionInvalidaError(AgendaError):
    """Se lanza al intentar un cambio de estado no permitido."""
    pass

class ServicioNoAsignadoError(AgendaError):
    """Se lanza al intentar confirmar una Cita sin un Servicio asignado."""
    pass

# --- Modelo: Servicio (Abstracto) y Subtipos ---

class Servicio(ABC):
    """
    Contrato abstracto para definir la duración mínima de una atención.
    Toda Cita obtiene su duración exclusivamente llamando a este contrato.
    """
    @abstractmethod
    def duracion_min(self) -> int:
        """Retorna la duración mínima del servicio en minutos (> 0)."""
        pass

class CorteCabello(Servicio):
    """Subtipo de Servicio: Corte de Cabello (30 minutos)."""
    def duracion_min(self) -> int:
        return 30

class Coloracion(Servicio):
    """Subtipo de Servicio: Coloración (90 minutos)."""
    def duracion_min(self) -> int:
        return 90

# --- Modelo: Cita ---

class Cita:
    """Propósito: reserva entre un cliente y un profesional."""
    
    ESTADOS_VALIDOS = {'creada', 'confirmada', 'cancelada'}
    TRANSICIONES_VALIDAS = {
        'creada': ['confirmada', 'cancelada'],
        'confirmada': ['cancelada'],
        'cancelada': [] 
    }

    def __init__(self, id_cita: str, cliente: str, profesional: str, inicio: datetime):
        if not id_cita or not isinstance(id_cita, str):
            raise ValueError("id_cita debe ser un string no vacío.")
        if not cliente or not isinstance(cliente, str):
            raise ValueError("cliente debe ser un string no vacío.")
        if not profesional or not isinstance(profesional, str):
            raise ValueError("profesional debe ser un string no vacío.")
        if not isinstance(inicio, datetime) or inicio <= datetime.now():
            raise ValueError("inicio debe ser un datetime futuro.")

        # 2. Asignación de datos mínimos (Datos de solo escritura en __init__)
        self.__id_cita = id_cita
        self.__cliente = cliente
        self.__profesional = profesional
        self.__inicio = inicio
        
        self.__duracion_min = 0 
        self.__historial_eventos: List[Dict] = []
        self.__fin: Optional[datetime] = None 

        self._registrar_evento('creacion', 'Cita inicial creada.')

    # --- Propiedades (Solo Lectura) ---

    @property
    def id_cita(self) -> str:
        return self.__id_cita

    @property
    def cliente(self) -> str:
        return self.__cliente

    @property
    def profesional(self) -> str:
        return self.__profesional

    @property
    def inicio(self) -> datetime:
        return self.__inicio
    
    @property
    def duracion_min(self) -> int:
        """Duración mínima del servicio (solo lectura)."""
        return self.__duracion_min

    @property
    def estado(self) -> str:
        return self.__estado

    @property
    def historial_eventos(self) -> List[Dict]:
        """Devuelve una copia del historial (inmutable)."""
        return list(self.__historial_eventos)

    @property
    def fin(self) -> Optional[datetime]:
        """Fin = inicio + duracion_min (derivado y solo lectura)."""
        return self.__fin

    # --- Método Interno de Trazabilidad ---

    def _registrar_evento(self, tipo: str, detalle: str):
        """Mantiene trazabilidad mínima: evento {timestamp, tipo, detalle}."""
        evento = {
            'timestamp': datetime.now().isoformat(),
            'tipo': tipo,
            'detalle': detalle
        }
        self.__historial_eventos.append(evento)

    # --- Operaciones (Métodos Mutadores) ---

    def asignar_servicio(self, servicio: Servicio):
        """
        Fija duracion_min desde el servicio; registra evento.
        Regla: No se puede cambiar la duración si la cita ya está confirmada.
        """
        if self.estado == 'confirmada':
            raise TransicionInvalidaError(f"No se puede asignar un servicio a una cita '{self.estado}'.")

        duracion = servicio.duracion_min()
        if duracion <= 0:
            raise ValueError("La duración del servicio debe ser mayor a cero.")
            
        self.__duracion_min = duracion
        self.__fin = self.inicio + timedelta(minutes=self.__duracion_min)
        
        self._registrar_evento('servicio_asignado', f'Servicio asignado. Duración fijada a {self.__duracion_min} min.')

    def confirmar(self, motivo: str, agenda: 'Agenda'):
        """
        Valida estado, servicio asignado y franja libre; cambia a confirmada; registra evento.
        """
        if self.estado != 'creada':
            raise TransicionInvalidaError(f"Solo se puede confirmar una cita en estado 'creada'. Estado actual: '{self.estado}'.")
        
        if self.__duracion_min <= 0 or self.__fin is None:
            raise ServicioNoAsignadoError("No se puede confirmar: la Cita no tiene un Servicio asignado (duracion_min no definida).")

        if agenda._existe_solape_excluyendo_propia(self):
            raise SolapamientoError(f"No se puede confirmar: Solapamiento con otra cita no cancelada para el profesional {self.profesional}.")

        self.__estado = 'confirmada'
        self._registrar_evento('cita_confirmada', f'Cita confirmada. Motivo: {motivo}')

    def cancelar(self, motivo: str):
        """
        Valida estado (creada/confirmada); cambia a cancelada; registra evento.
        """
        if self.estado not in self.TRANSICIONES_VALIDAS:
            raise TransicionInvalidaError(f"Transición de '{self.estado}' a 'cancelada' no permitida.")
        
        if 'cancelada' not in self.TRANSICIONES_VALIDAS.get(self.estado, []):
            raise TransicionInvalidaError(f"Transición de '{self.estado}' a 'cancelada' no permitida.")

        self.__estado = 'cancelada'
        self._registrar_evento('cita_cancelada', f'Cita cancelada. Motivo: {motivo}')

    # --- Representación para debugging ---

    def __repr__(self):
        return f"Cita(ID={self.id_cita}, Prof='{self.profesional}', Ini={self.inicio.strftime('%H:%M')}, Fin={self.fin.strftime('%H:%M') if self.fin else 'N/A'}, Est='{self.estado}')"

# --- Modelo: Agenda ---

class Agenda:
    """Propósito: contenedor en memoria y árbitro de choques."""

    def __init__(self):
        self.__citas: Dict[str, Cita] = {}

    # --- Operaciones de Búsqueda y Validación ---

    def get_cita(self, id_cita: str) -> Optional[Cita]:
        """Busca una cita por ID."""
        return self.__citas.get(id_cita)

    def _existe_solape(self, profesional: str, inicio: datetime, fin: datetime) -> bool:
        """
        Detecta solapamientos entre citas NO CANCELADAS del mismo profesional.
        Regla: [A_inicio, A_fin) y [B_inicio, B_fin) se solapan si A_inicio < B_fin y B_inicio < A_fin.
        """
        if inicio >= fin:
            raise ValueError("El tiempo de inicio debe ser menor al tiempo de fin.")

        for cita in self.__citas.values():
            if cita.profesional == profesional and cita.estado != 'cancelada':
                # Las citas sin servicio asignado (duracion_min=0) no tienen un 'fin' definido
                if cita.fin is None: 
                    continue # No tiene fin, no puede solapar

                # A_inicio = cita.inicio, A_fin = cita.fin
                # B_inicio = inicio, B_fin = fin
                
                # Regla de intersección temporal
                solapa = (cita.inicio < fin) and (inicio < cita.fin)
                
                if solapa:
                    return True
        return False

    def _existe_solape_excluyendo_propia(self, cita_a_validar: Cita) -> bool:
        """
        Revisa si la cita dada solapa con OTRA cita en la Agenda (usado para confirmar).
        Excluye la propia cita de la validación.
        """
        if cita_a_validar.fin is None:
            return False

        for id_existente, cita_existente in self.__citas.items():
            if id_existente == cita_a_validar.id_cita:
                continue

            if cita_existente.profesional == cita_a_validar.profesional and cita_existente.estado != 'cancelada':
                if cita_existente.fin is None:
                    continue

                solapa = (cita_existente.inicio < cita_a_validar.fin) and \
                    (cita_a_validar.inicio < cita_existente.fin)
                
                if solapa:
                    return True
        return False
        
    # --- Operaciones de Agenda ---

    def agregar(self, cita: Cita):
        """
        Valida id único y ausencia de solape; incorpora la cita.
        """
        if cita.id_cita in self.__citas:
            raise IdDuplicadoError(f"ID de Cita duplicado: {cita.id_cita}.")

        if cita.duracion_min > 0:
            if self._existe_solape(cita.profesional, cita.inicio, cita.fin):
                raise SolapamientoError(f"Solapamiento al agregar: Cita de {cita.profesional} choca con otra cita no cancelada.")

        self.__citas[cita.id_cita] = cita
        print(f"✅ Agendada: {cita.id_cita} ({cita.profesional}) en estado '{cita.estado}'.")

    # --- Representación para debugging ---

    def __repr__(self):
        return f"Agenda con {len(self.__citas)} citas."

    def listar_citas(self):
        """Devuelve una lista ordenada de las citas."""
        return sorted(self.__citas.values(), key=lambda c: (c.profesional, c.inicio))
    