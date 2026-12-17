# Wizard API

Serviciu REST intern pentru integrarea Avis Budget Wizard cu n8n, folosind Python, FastAPI și s3270 în Docker.

**Stare:** inventar Docker analizat (17.12.2026); serviciul nu este încă implementat sau instalat. Validarea TLS și TN3270E rămâne deschisă.

- [Reguli de lucru](AGENTS.md)
- [Discovery și comenzi de inventariere](docs/discovery.md)
- [Specificație preliminară](docs/specification.md)
- [Backlog](https://github.com/aviroms/wizard-api/issues)

Reutilizăm wizard-net, fără porturi publicate și fără modificarea workflow-urilor existente. TLS verificat obligatoriu. Exclusiv conectivitate și citire până la aprobare explicită pentru scriere.

Următoarea etapă: issue #3 (Dockerfile și Compose), pe baza inventarului din #1. Păstrăm containerul vechi oprit; nu modificăm workflow-urile n8n.
