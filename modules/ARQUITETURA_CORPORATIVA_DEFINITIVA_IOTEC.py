IOTEC_PLATFORM/
│
├── core/                    ← Núcleo absoluto (imutável)
│   ├── kernel.py
│   ├── engine_manager.py
│   ├── security.py
│   ├── logger.py
│   └── health.py
│
├── intelligence/            ← Camada de IA central
│   ├── ai_router.py
│   ├── decision_engine.py
│   └── learning_core.py
│
├── engines/                 ← Motores plugáveis
│   ├── banking/
│   ├── comercial/
│   ├── voice/
│   └── analytics/
│
├── adapters/                ← Conectores externos
│   ├── rest_adapter.py
│   ├── database_adapter.py
│   ├── erp_adapter.py
│   └── custom_client_adapter.py
│
├── middleware/              ← Camada universal de integração
│   ├── api_gateway.py
│   ├── message_broker.py
│   └── event_dispatcher.py
│
├── licenses/
│   └── manager.py
│
├── config/
│   └── settings.yaml
│
├── cli/                     ← Console administrativa
│   └── admin_console.py
│
└── main.py                  ← Bootstrap oficial