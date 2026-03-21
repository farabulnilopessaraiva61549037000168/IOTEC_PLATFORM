from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
import uuid


# ============================================================
# UTILITÁRIOS
# ============================================================

def agora_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def novo_id(prefixo: str) -> str:
    return f"{prefixo}_{uuid.uuid4().hex[:8]}"


# ============================================================
# ESTRUTURAS CENTRAIS
# ============================================================

@dataclass
class Evento:
    timestamp: str
    origem: str
    tipo: str
    conteudo: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Especialista:
    id: str
    nome: str
    dominio: str
    modulo_id: str
    descricao: str
    linguagem_tecnica: str
    objetivos: List[str] = field(default_factory=list)
    memoria: List[Evento] = field(default_factory=list)
    conexoes: List[str] = field(default_factory=list)

    def registrar_evento(self, tipo: str, conteudo: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        self.memoria.append(
            Evento(
                timestamp=agora_iso(),
                origem=self.id,
                tipo=tipo,
                conteudo=conteudo,
                metadata=metadata or {}
            )
        )

    def responder(self, pergunta: str, contexto_extra: Optional[Dict[str, Any]] = None) -> str:
        contexto_extra = contexto_extra or {}

        base = [
            f"[{self.nome}]",
            f"Domínio: {self.dominio}",
            f"Linguagem técnica: {self.linguagem_tecnica}",
            "",
            "Leitura técnica inicial:",
            f"- Pergunta recebida: {pergunta}",
        ]

        if self.objetivos:
            base.append(f"- Objetivos ativos: {', '.join(self.objetivos)}")

        if contexto_extra:
            base.append(f"- Contexto complementar: {contexto_extra}")

        base.extend([
            "",
            "Posicionamento do especialista:",
            f"Estou operando dentro do módulo '{self.modulo_id}' e vou responder sob a ótica de {self.dominio}.",
            "A orientação deve ser refinada com os dados reais do módulo e com os cruzamentos entre especialistas conectados."
        ])

        resposta = "\n".join(base)
        self.registrar_evento(
            tipo="resposta_tecnica",
            conteudo=resposta,
            metadata={"pergunta": pergunta, "contexto_extra": contexto_extra}
        )
        return resposta


@dataclass
class Modulo:
    id: str
    nome: str
    categoria: str
    descricao: str
    tags: List[str] = field(default_factory=list)
    especialistas: Dict[str, Especialista] = field(default_factory=dict)
    eventos: List[Evento] = field(default_factory=list)

    def registrar_evento(self, origem: str, tipo: str, conteudo: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        self.eventos.append(
            Evento(
                timestamp=agora_iso(),
                origem=origem,
                tipo=tipo,
                conteudo=conteudo,
                metadata=metadata or {}
            )
        )


# ============================================================
# FÁBRICA DE ESPECIALISTAS
# ============================================================

class FabricaEspecialistas:
    """
    Cria especialistas a partir do contexto do módulo.
    A ideia aqui não é limitar a plataforma a uma lista fixa,
    mas permitir especialização emergente baseada no domínio.
    """

    MAPA_LINGUAGEM = {
        "gestao_publica": "administrativa, institucional e normativa",
        "juridico": "jurídica, normativa e processual",
        "licitacao": "licitatória, contratual e procedimental",
        "contabilidade": "contábil, fiscal e financeira",
        "arrecadacao": "tributária, arrecadatória e conciliatória",
        "rh": "pessoal, vínculos e folha",
        "engenharia": "técnica, projetual e operacional",
        "arquitetura": "projetual, espacial e normativa",
        "agroindustria": "produtiva, logística e setorial",
        "bioindustria": "laboratorial, regulatória e industrial",
        "enterprise": "corporativa, estratégica e operacional",
        "hub": "integradora, conectiva e multissetorial",
    }

    @classmethod
    def criar_especialista_base(
        cls,
        modulo: Modulo,
        dominio: str,
        nome_customizado: Optional[str] = None,
        objetivos: Optional[List[str]] = None
    ) -> Especialista:
        dominio_normalizado = dominio.strip().lower()
        linguagem = cls.MAPA_LINGUAGEM.get(dominio_normalizado, "técnica, especializada e contextual")
        nome = nome_customizado or f"Especialista {modulo.nome}"

        esp = Especialista(
            id=novo_id("esp"),
            nome=nome,
            dominio=dominio_normalizado,
            modulo_id=modulo.id,
            descricao=f"Especialista gerado dinamicamente para o módulo {modulo.nome}.",
            linguagem_tecnica=linguagem,
            objetivos=objetivos or [
                "interpretar o contexto do módulo",
                "fornecer apoio técnico especializado",
                "dialogar com outros especialistas quando necessário"
            ],
        )

        esp.registrar_evento(
            tipo="criacao",
            conteudo=f"Especialista criado para o domínio '{dominio_normalizado}'.",
            metadata={"modulo": modulo.nome}
        )

        return esp


# ============================================================
# MOTOR G ESPECIALISTAS
# ============================================================

class MotorGEspecialistas:
    def __init__(self, nome_ecossistema: str = "ECOSSISTEMA_POLIMORFICO"):
        self.nome_ecossistema = nome_ecossistema
        self.modulos: Dict[str, Modulo] = {}
        self.historico_global: List[Evento] = []

    # --------------------------------------------------------
    # REGISTRO DE MÓDULOS
    # --------------------------------------------------------
    def registrar_modulo(
        self,
        nome: str,
        categoria: str,
        descricao: str,
        tags: Optional[List[str]] = None
    ) -> str:
        modulo = Modulo(
            id=novo_id("mod"),
            nome=nome,
            categoria=categoria.strip().lower(),
            descricao=descricao,
            tags=tags or []
        )

        self.modulos[modulo.id] = modulo
        self._registrar_global(
            origem=modulo.id,
            tipo="registro_modulo",
            conteudo=f"Módulo '{nome}' registrado.",
            metadata={"categoria": categoria, "tags": tags or []}
        )
        return modulo.id

    # --------------------------------------------------------
    # ESPECIALIZAÇÃO DINÂMICA
    # --------------------------------------------------------
    def criar_especialista(
        self,
        modulo_id: str,
        dominio: Optional[str] = None,
        nome_customizado: Optional[str] = None,
        objetivos: Optional[List[str]] = None
    ) -> str:
        modulo = self._obter_modulo(modulo_id)

        dominio_final = (dominio or modulo.categoria).strip().lower()

        especialista = FabricaEspecialistas.criar_especialista_base(
            modulo=modulo,
            dominio=dominio_final,
            nome_customizado=nome_customizado,
            objetivos=objetivos
        )

        modulo.especialistas[especialista.id] = especialista
        modulo.registrar_evento(
            origem=especialista.id,
            tipo="especialista_criado",
            conteudo=f"Especialista '{especialista.nome}' criado no módulo.",
            metadata={"dominio": dominio_final}
        )
        self._registrar_global(
            origem=especialista.id,
            tipo="especialista_criado",
            conteudo=f"Especialista '{especialista.nome}' criado.",
            metadata={"modulo_id": modulo_id, "dominio": dominio_final}
        )
        return especialista.id

    # --------------------------------------------------------
    # COMUNICAÇÃO ENTRE ESPECIALISTAS
    # --------------------------------------------------------
    def conectar_especialistas(self, especialista_a_id: str, especialista_b_id: str) -> None:
        esp_a = self._obter_especialista_global(especialista_a_id)
        esp_b = self._obter_especialista_global(especialista_b_id)

        if especialista_b_id not in esp_a.conexoes:
            esp_a.conexoes.append(especialista_b_id)

        if especialista_a_id not in esp_b.conexoes:
            esp_b.conexoes.append(especialista_a_id)

        esp_a.registrar_evento(
            tipo="conexao_estabelecida",
            conteudo=f"Conectado a {esp_b.nome}",
            metadata={"especialista_conectado": esp_b.id}
        )
        esp_b.registrar_evento(
            tipo="conexao_estabelecida",
            conteudo=f"Conectado a {esp_a.nome}",
            metadata={"especialista_conectado": esp_a.id}
        )

        self._registrar_global(
            origem="motor",
            tipo="conexao_especialistas",
            conteudo=f"Conexão criada entre {esp_a.nome} e {esp_b.nome}.",
            metadata={"a": especialista_a_id, "b": especialista_b_id}
        )

    def consultar_especialista(
        self,
        especialista_id: str,
        pergunta: str,
        contexto_extra: Optional[Dict[str, Any]] = None
    ) -> str:
        esp = self._obter_especialista_global(especialista_id)
        resposta = esp.responder(pergunta, contexto_extra=contexto_extra)
        self._registrar_global(
            origem=esp.id,
            tipo="consulta_especialista",
            conteudo=f"Consulta realizada ao especialista {esp.nome}.",
            metadata={"pergunta": pergunta}
        )
        return resposta

    def dialogo_entre_especialistas(
        self,
        origem_id: str,
        destino_id: str,
        pergunta: str
    ) -> str:
        origem = self._obter_especialista_global(origem_id)
        destino = self._obter_especialista_global(destino_id)

        if destino_id not in origem.conexoes:
            self.conectar_especialistas(origem_id, destino_id)

        conteudo = (
            f"{origem.nome} solicita apoio técnico a {destino.nome}.\n"
            f"Questão: {pergunta}\n\n"
            f"{destino.nome} responde sob o domínio {destino.dominio} "
            f"com linguagem {destino.linguagem_tecnica}."
        )

        origem.registrar_evento(
            tipo="consulta_interespecialista",
            conteudo=conteudo,
            metadata={"destino": destino.id, "pergunta": pergunta}
        )
        destino.registrar_evento(
            tipo="apoio_a_outro_especialista",
            conteudo=conteudo,
            metadata={"origem": origem.id, "pergunta": pergunta}
        )

        self._registrar_global(
            origem="motor",
            tipo="dialogo_interespecialista",
            conteudo=conteudo,
            metadata={"origem": origem.id, "destino": destino.id}
        )
        return conteudo

    # --------------------------------------------------------
    # SÍNTESES E GOVERNANÇA
    # --------------------------------------------------------
    def resumo_modulo(self, modulo_id: str) -> str:
        modulo = self._obter_modulo(modulo_id)

        linhas = [
            f"=== RESUMO DO MÓDULO: {modulo.nome} ===",
            f"ID: {modulo.id}",
            f"Categoria: {modulo.categoria}",
            f"Descrição: {modulo.descricao}",
            f"Tags: {', '.join(modulo.tags) if modulo.tags else 'sem tags'}",
            f"Especialistas ativos: {len(modulo.especialistas)}",
        ]

        if modulo.especialistas:
            linhas.append("")
            linhas.append("Especialistas:")
            for esp in modulo.especialistas.values():
                linhas.append(
                    f"- {esp.nome} | domínio={esp.dominio} | conexões={len(esp.conexoes)}"
                )

        return "\n".join(linhas)

    def resumo_ecossistema(self) -> str:
        linhas = [
            f"=== RESUMO DO ECOSSISTEMA: {self.nome_ecossistema} ===",
            f"Módulos registrados: {len(self.modulos)}",
            f"Eventos globais: {len(self.historico_global)}",
            ""
        ]

        for modulo in self.modulos.values():
            linhas.append(
                f"- {modulo.nome} | categoria={modulo.categoria} | especialistas={len(modulo.especialistas)}"
            )

        return "\n".join(linhas)

    def trilha_global(self, limite: int = 20) -> List[Evento]:
        return self.historico_global[-limite:]

    # --------------------------------------------------------
    # INTERNOS
    # --------------------------------------------------------
    def _registrar_global(
        self,
        origem: str,
        tipo: str,
        conteudo: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        self.historico_global.append(
            Evento(
                timestamp=agora_iso(),
                origem=origem,
                tipo=tipo,
                conteudo=conteudo,
                metadata=metadata or {}
            )
        )

    def _obter_modulo(self, modulo_id: str) -> Modulo:
        if modulo_id not in self.modulos:
            raise ValueError(f"Módulo não encontrado: {modulo_id}")
        return self.modulos[modulo_id]

    def _obter_especialista_global(self, especialista_id: str) -> Especialista:
        for modulo in self.modulos.values():
            if especialista_id in modulo.especialistas:
                return modulo.especialistas[especialista_id]
        raise ValueError(f"Especialista não encontrado: {especialista_id}")


# ============================================================
# EXEMPLO DE USO
# ============================================================

if __name__ == "__main__":
    motor = MotorGEspecialistas(nome_ecossistema="IOTEC_CORE")

    modulo_publico = motor.registrar_modulo(
        nome="Gestão Pública",
        categoria="gestao_publica",
        descricao="Módulo voltado à governança municipal, fiscalização e comando executivo.",
        tags=["prefeitura", "fiscal", "juridico", "gabinete"]
    )

    modulo_fiscal = motor.registrar_modulo(
        nome="Eixo Fiscal Municipal",
        categoria="contabilidade",
        descricao="Módulo especializado em receitas, despesas, equilíbrio fiscal e pressão de caixa.",
        tags=["receita", "despesa", "arrecadacao"]
    )

    modulo_licitacao = motor.registrar_modulo(
        nome="Licitação e Contratos",
        categoria="licitacao",
        descricao="Módulo de acompanhamento de contratos, processos e vigências.",
        tags=["contratos", "compras_publicas"]
    )

    esp_publico = motor.criar_especialista(modulo_publico, nome_customizado="Especialista Governança Municipal")
    esp_fiscal = motor.criar_especialista(modulo_fiscal, nome_customizado="Especialista Fiscal Municipal")
    esp_licitacao = motor.criar_especialista(modulo_licitacao, nome_customizado="Especialista Licitação Pública")

    motor.conectar_especialistas(esp_publico, esp_fiscal)
    motor.conectar_especialistas(esp_publico, esp_licitacao)

    print(motor.resumo_ecossistema())
    print()
    print(motor.resumo_modulo(modulo_publico))
    print()
    print(motor.consultar_especialista(
        esp_publico,
        "Quais são os eixos mais sensíveis para o prefeito acompanhar?"
    ))
    print()
    print(motor.dialogo_entre_especialistas(
        esp_publico,
        esp_fiscal,
        "Preciso de apoio para leitura do impacto da dependência de transferências."
    ))