from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Dict, Tuple, Union

# MODELO 1 — COLABORADOR

class Colaborador:
    _id_seq = 1

    def _init_(self, nombre: str, horas_semana_max: int, preferencia: str):
        if not nombre:
            raise ValueError("El nombre no puede estar vacío.")
        if horas_semana_max <= 0:
            raise ValueError("horas_semana_max debe ser > 0.")
        if preferencia not in {"manana", "tarde", "indistinto"}:
            raise ValueError("preferencia inválida.")

        self.id_colaborador = Colaborador._id_seq
        Colaborador._id_seq += 1
        self.nombre = nombre
        self.horas_semana_max = horas_semana_max
        self.preferencia = preferencia
        self.no_disponible: List[Dict] = []
        self._historial_eventos: List[Dict] = []
        self._turnos_asignados = []

        self._registrar_evento("crear", f"Colaborador {self.nombre} creado (pref={self.preferencia})")

    def marcar_no_disponible(self, dia: str, hora_inicio: int, hora_fin: int):
        if hora_inicio >= hora_fin:
            raise ValueError("Intervalo horario inválido.")
        self.no_disponible.append({"dia": dia, "hora_inicio": hora_inicio, "hora_fin": hora_fin})
        self._registrar_evento("bloquear", f"No disponible {dia} {hora_inicio}-{hora_fin}h")

    def disponible(self, dia: str, hora_inicio: int, hora_fin: int) -> bool:
        for bloque in self.no_disponible:
            if bloque["dia"] == dia:
                if not (hora_fin <= bloque["hora_inicio"] or hora_inicio >= bloque["hora_fin"]):
                    return False
        return True

    @property
    def horas_asignadas_semana(self) -> float:
        return round(sum(t.franja.duracion_horas for t in self._turnos_asignados), 2)

    @property
    def historial_eventos(self):
        return self._historial_eventos[:]

    def _registrar_evento(self, tipo: str, detalle: str):
        self._historial_eventos.append({
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "tipo": tipo,
            "detalle": detalle
        })

    def _repr_(self):
        return f"[{self.id_colaborador}] {self.nombre} ({self.horas_asignadas_semana}/{self.horas_semana_max}h, pref={self.preferencia})"

# MODELO 2 — FRANJA

class Franja:
    def _init_(self, dia: str, hora_inicio: str, hora_fin: str):
        if not dia:
            raise ValueError("El campo 'dia' es obligatorio.")
        h1 = datetime.strptime(hora_inicio, "%H:%M").time()
        h2 = datetime.strptime(hora_fin, "%H:%M").time()
        if h1 >= h2:
            raise ValueError("hora_fin debe ser mayor que hora_inicio.")
        self.dia = dia
        self.hora_inicio = h1
        self.hora_fin = h2

    @property
    def duracion_horas(self) -> float:
        return round((self.hora_fin.hour + self.hora_fin.minute / 60) -
                    (self.hora_inicio.hour + self.hora_inicio.minute / 60), 2)

    def _repr_(self):
        return f"Franja({self.dia} {self.hora_inicio.strftime('%H:%M')}-{self.hora_fin.strftime('%H:%M')}, {self.duracion_horas}h)"

# MODELO 3 — TURNO ASIGNADO

class TurnoAsignado:
    def _init_(self, franja: Franja, responsable: Colaborador, marcado_forzado=False):
        if not franja or not responsable:
            raise ValueError("Debe indicarse franja y responsable.")
        self.franja = franja
        self.responsable = responsable
        self.marcado_forzado = bool(marcado_forzado)
        self._historial_eventos: List[Dict] = []
        self._registrar_evento("crear", f"{responsable.nombre} → {franja.dia} {franja.hora_inicio.strftime('%H:%M')}-{franja.hora_fin.strftime('%H:%M')}")
        responsable._turnos_asignados.append(self)

    @property
    def duracion_horas(self) -> float:
        return self.franja.duracion_horas

    @property
    def historial_eventos(self):
        return self._historial_eventos[:]

    def reasignar(self, nuevo: Colaborador, motivo: str):
        anterior = self.responsable
        anterior._turnos_asignados.remove(self)
        self.responsable = nuevo
        nuevo._turnos_asignados.append(self)
        self._registrar_evento("reasignar", f"{anterior.nombre} → {nuevo.nombre} | motivo={motivo}")

    def _registrar_evento(self, tipo: str, detalle: str):
        self._historial_eventos.append({
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "tipo": tipo,
            "detalle": detalle
        })

    def _repr_(self):
        estado = "forzado" if self.marcado_forzado else "normal"
        return f"Turno({self.franja.dia} {self.franja.hora_inicio.strftime('%H:%M')}-{self.franja.hora_fin.strftime('%H:%M')} → {self.responsable.nombre}, {estado})"

# MODELO 4 — PLAN SEMANAL

class PlanSemanal:
    def _init_(self, semana: Tuple[str, str], franjas: List[Franja], turnos: List[TurnoAsignado]):
        if not semana or len(semana) != 2:
            raise ValueError("Semana inválida.")
        self.semana = semana
        self.franjas = franjas
        self.turnos_asignados = turnos
        self._historial_eventos: List[Dict] = []
        self._registrar_evento("crear", f"Plan semanal {semana[0]} → {semana[1]} creado.")

    @property
    def cobertura_pct(self) -> float:
        total = len(self.franjas)
        cubiertos = len({t.franja for t in self.turnos_asignados})
        return round((cubiertos / total) * 100, 2) if total else 100.0

    @property
    def valido(self) -> bool:
        total = len(self.franjas)
        cubiertos = len({t.franja for t in self.turnos_asignados})
        if total != cubiertos:
            return False
        colabs = {}
        for t in self.turnos_asignados:
            c = t.responsable
            colabs.setdefault(c, 0)
            colabs[c] += t.duracion_horas
            if colabs[c] > c.horas_semana_max:
                return False
        return True

    def reasignar_turno(self, franja: Franja, nuevo: Colaborador, motivo: str):
        turno = next((t for t in self.turnos_asignados if t.franja == franja), None)
        if not turno:
            raise ValueError("La franja no está en el plan.")
        if not nuevo.disponible(franja.dia, franja.hora_inicio.hour, franja.hora_fin.hour):
            raise ValueError("Colaborador no disponible.")
        if nuevo.horas_asignadas_semana + franja.duracion_horas > nuevo.horas_semana_max:
            raise ValueError("Supera tope semanal.")
        turno.reasignar(nuevo, motivo)
        self._registrar_evento("reasignar", f"{franja.dia}: reasignado a {nuevo.nombre}")

    def cerrar_plan(self):
        self._registrar_evento("cerrar", f"Plan cerrado. cobertura={self.cobertura_pct}% valido={self.valido}")

    @property
    def historial_eventos(self):
        return self._historial_eventos[:]

    def _registrar_evento(self, tipo: str, detalle: str):
        self._historial_eventos.append({
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "tipo": tipo,
            "detalle": detalle
        })

    def _repr_(self):
        return f"PlanSemanal({self.semana[0]}→{self.semana[1]}, cobertura={self.cobertura_pct}%, valido={self.valido})"

# POLÍTICAS DE TURNO

class PoliticaTurno(ABC):
    @abstractmethod
    def generar_turnos(self, colaboradores: List[Colaborador], franjas: List[Franja]) -> List[TurnoAsignado]:
        pass


class PoliticaFija(PoliticaTurno):
    def _init_(self, titular: Colaborador):
        self.titular = titular

    def generar_turnos(self, colaboradores, franjas):
        suplentes = [c for c in colaboradores if c != self.titular]
        turnos = []
        for f in franjas:
            elegido = self.titular
            if not elegido.disponible(f.dia, f.hora_inicio.hour, f.hora_fin.hour):
                elegido = suplentes[0]
            forzado = (elegido.preferencia != "indistinto" and
                    not self._coincide_preferencia(elegido, f))
            turnos.append(TurnoAsignado(f, elegido, marcado_forzado=forzado))
        return turnos

    def _coincide_preferencia(self, c, f):
        h = f.hora_inicio.hour
        return (c.preferencia == "indistinto" or
                (c.preferencia == "manana" and h < 12) or
                (c.preferencia == "tarde" and h >= 12))


class PoliticaRotativa(PoliticaTurno):
    def generar_turnos(self, colaboradores, franjas):
        turnos, idx, ult_abridor = [], 0, None
        for f in sorted(franjas, key=lambda x: (x.dia, x.hora_inicio)):
            candidato = colaboradores[idx % len(colaboradores)]
            if ult_abridor and f.hora_inicio.hour < 12 and candidato == ult_abridor:
                idx += 1
                candidato = colaboradores[idx % len(colaboradores)]
            turnos.append(TurnoAsignado(f, candidato))
            if f.hora_inicio.hour < 12:
                ult_abridor = candidato
            idx += 1
        return turnos


class PoliticaFlexible(PoliticaTurno):
    def generar_turnos(self, colaboradores, franjas):
        turnos = []
        for f in franjas:
            elegido = None
            for c in colaboradores:
                if not c.disponible(f.dia, f.hora_inicio.hour, f.hora_fin.hour):
                    continue
                forzado = not self._coincide_preferencia(c, f)
                elegido = TurnoAsignado(f, c, marcado_forzado=forzado)
                break
            if elegido:
                turnos.append(elegido)
        return turnos

    def _coincide_preferencia(self, c, f):
        h = f.hora_inicio.hour
        return (c.preferencia == "indistinto" or
                (c.preferencia == "manana" and h < 12) or
                (c.preferencia == "tarde" and h >= 12))
        