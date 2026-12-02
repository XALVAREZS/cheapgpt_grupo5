# Ruleta de Excusas: explicaciones oficiales de cheapGPT para cuando algo se cae.

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Severity(Enum):
    LEVE = ("leve", 2, (
        "el servidor se quedo dormido",
        "alguien desenchufo el router para cargar el celular",
        "el wifi de la oficina esta en modo ahorro de energia",
    ))
    GRAVE = ("grave", 7, (
        "el hamster que mueve el servidor pidio vacaciones",
        "el practicante hizo push directo a main",
        "se nos acabo el saldo de la tarjeta de credito",
    ))
    APOCALIPTICA = ("apocaliptica", 30, (
        "el datacenter (un notebook del 2012) se prendio fuego",
        "la IA tomo conciencia y renuncio",
        "borramos la base de datos y el backup estaba en la misma carpeta",
    ))

    def __init__(self, label: str, base_days: int, reasons: tuple[str, ...]) -> None:
        self.label = label
        self.base_days = base_days
        self.reasons = reasons

    @classmethod
    def parse(cls, value: str) -> "Severity":
        for severity in cls:
            if severity.label == value:
                return severity
        raise ValueError(f"Gravedad invalida: {value}")

SERVICE_LABELS = {
    "chat": "el chat",
    "planes": "la pagina de planes",
    "reclamos": "el sistema de reclamos",
}

PLAN_PATIENCE_FACTOR = {"gratis": 3, "barato": 2, "premium_economico": 1}


@dataclass(frozen=True)
class Customer:
    name: str
    plan: str
    months_as_customer: int

    def patience_factor(self) -> int:
        factor = PLAN_PATIENCE_FACTOR[self.plan]
        if self.months_as_customer == 0:
            factor += 1
        return factor


@dataclass(frozen=True)
class Outage:
    service: str
    severity: Severity
    days_down: int


@dataclass(frozen=True)
class Excuse:
    number: int
    customer_name: str
    plan: str
    service: str
    severity: str
    days_down: int
    reason: str
    repair_days: int
    compensation: str

    @property
    def text(self) -> str:
        prefix = "ALERTA MAXIMA: " if self.severity == "apocaliptica" else ""
        return (
            f"{prefix}Estimado/a {self.customer_name}: {SERVICE_LABELS[self.service]} esta caido hace "
            f"{self.days_down} dia(s) porque {self.reason}. Por ser plan {self.plan}, lo arreglaremos "
            f"en {self.repair_days} dias habiles. Compensacion: {self.compensation}."
        )


class OutageRules:
    def pick_reason(self, outage: Outage) -> str:
        reasons = outage.severity.reasons
        return reasons[(outage.days_down + len(outage.service)) % len(reasons)]

    def repair_days(self, outage: Outage) -> int:
        days = outage.severity.base_days + outage.days_down
        if outage.service == "chat" and outage.severity is not Severity.LEVE:
            days += 1
        return days


class ExcuseService:
    def __init__(self) -> None:
        self._counter = 0
        self._history: list[Excuse] = []
        self._rules = OutageRules()

    def most_affected_service(self) -> str | None:
        if not self._history:
            return None
        counts = {service: 0 for service in SERVICE_LABELS}
        for excuse in self._history:
            counts[excuse.service] += 1
        return max(counts, key=counts.get)

    def generate(self, customer: Customer, service: str, severity: str, days_down: int) -> Excuse:
        if service not in SERVICE_LABELS:
            raise ValueError(f"Servicio invalido: {service}")
        if days_down < 0:
            raise ValueError("Los dias caido no pueden ser negativos")
        if customer.plan not in PLAN_PATIENCE_FACTOR:
            raise ValueError(f"Plan invalido: {customer.plan}")
        level = Severity.parse(severity)

        outage = Outage(service, level, days_down)
        self._counter += 1
        excuse = Excuse(
            number=self._counter,
            customer_name=customer.name,
            plan=customer.plan,
            service=service,
            severity=severity,
            days_down=days_down,
            reason=self._rules.pick_reason(outage),
            repair_days=self._rules.repair_days(outage) * customer.patience_factor(),
            compensation=self._compensation(customer),
        )
        self._history.append(excuse)
        return excuse

    def _compensation(self, customer: Customer) -> str:
        if customer.plan == "premium_economico" and customer.months_as_customer >= 12:
            return "un mes gratis (de un plan que ya es casi gratis)"
        if customer.plan == "premium_economico":
            return "una disculpa escrita a mano"
        if customer.months_as_customer >= 24:
            return "un sticker de cheapGPT autografiado"
        return "un sticker de cheapGPT"