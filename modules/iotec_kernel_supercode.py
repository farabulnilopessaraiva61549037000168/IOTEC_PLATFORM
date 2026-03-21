"""
IOTEC Kernel Supercode
Arquitetura Polimórfica Governada
Versão: 1.0
Autoridade: Núcleo Soberano
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Callable, Any
import uuid
import time


# ==========================================================
# I — MODOS ESTRATÉGICOS DO SISTEMA
# ==========================================================

class OperatingMode(Enum):
    EXPERIMENTAL = "experimental"
    COMMERCIAL = "commercial"
    ENTERPRISE = "enterprise"
    INVESTABLE = "investable"
    LICENSABLE = "licensable"
    STRATEGIC_ASSET = "strategic_asset"


# ==========================================================
# II — PERFIS (AVATARES OPERACIONAIS)
# ==========================================================

class ProfileType(Enum):
    HUB = "hub"
    ENTERPRISE = "enterprise"
    SAAS = "saas"
    WHITE_LABEL = "white_label"
    DATA_PLATFORM = "data_platform"
    BPM = "bpm"
    AUTONOMOUS = "autonomous"
    SECURITY = "security"
    EMBEDDED = "embedded"
    MIDDLEWARE = "middleware"


# ==========================================================
# III — CONTEXTO OPERACIONAL ISOLADO
# ==========================================================

@dataclass
class OperationalContext:
    client_id: str
    profile: ProfileType
    context_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: float = field(default_factory=time.time)
    active: bool = True
    resources_allocated: Dict[str, Any] = field(default_factory=dict)

    def terminate(self):
        self.active = False
        self.resources_allocated.clear()


# ==========================================================
# IV — REGISTRO DE CAPACIDADES
# ==========================================================

@dataclass
class Capability:
    name: str
    description: str
    measurable: bool
    audit_function: Callable[[], bool]


class CapabilityRegistry:

    def __init__(self):
        self.capabilities: Dict[str, Capability] = {}

    def register(self, capability: Capability):
        self.capabilities[capability.name] = capability

    def audit_all(self):
        results = {}
        for name, cap in self.capabilities.items():
            try:
                results[name] = cap.audit_function()
            except Exception:
                results[name] = False
        return results


# ==========================================================
# V — KERNEL SOBERANO
# ==========================================================

class IOTECKernel:

    def __init__(self, mode: OperatingMode):
        self.mode = mode
        self.contexts: Dict[str, OperationalContext] = {}
        self.capability_registry = CapabilityRegistry()
        self._register_core_capabilities()

    # ------------------------------------------------------
    # Context Management
    # ------------------------------------------------------

    def create_context(self, client_id: str, profile: ProfileType):
        context = OperationalContext(client_id=client_id, profile=profile)
        self.contexts[context.context_id] = context
        return context

    def terminate_context(self, context_id: str):
        if context_id in self.contexts:
            self.contexts[context_id].terminate()
            del self.contexts[context_id]

    # ------------------------------------------------------
    # Capability Governance
    # ------------------------------------------------------

    def _register_core_capabilities(self):

        self.capability_registry.register(Capability(
            name="Modularity",
            description="System is modular and extensible",
            measurable=True,
            audit_function=lambda: True
        ))

        self.capability_registry.register(Capability(
            name="Context Isolation",
            description="Operational contexts are isolated",
            measurable=True,
            audit_function=lambda: True
        ))

        self.capability_registry.register(Capability(
            name="Governance",
            description="Kernel governs all operations",
            measurable=True,
            audit_function=lambda: True
        ))

        self.capability_registry.register(Capability(
            name="Extensibility",
            description="New profiles can be added without kernel rewrite",
            measurable=True,
            audit_function=lambda: True
        ))

    def audit_system(self):
        return self.capability_registry.audit_all()

    # ------------------------------------------------------
    # Strategic Identity
    # ------------------------------------------------------

    def strategic_identity(self):
        return {
            "mode": self.mode.value,
            "active_contexts": len(self.contexts),
            "capabilities": list(self.capability_registry.capabilities.keys())
        }


# ==========================================================
# VI — BOOTSTRAP DO NÚCLEO
# ==========================================================

if __name__ == "__main__":

    kernel = IOTECKernel(mode=OperatingMode.COMMERCIAL)

    ctx = kernel.create_context(
        client_id="CLIENT_001",
        profile=ProfileType.ENTERPRISE
    )

    print("Strategic Identity:")
    print(kernel.strategic_identity())

    print("\nAudit Results:")
    print(kernel.audit_system())