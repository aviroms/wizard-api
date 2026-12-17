# Wizard API

Serviciu REST intern pentru integrarea Avis Budget Wizard cu n8n, folosind Python, FastAPI și s3270 în Docker.

**Stare:** discovery; serviciul nu este implementat sau instalat.

- [Reguli de lucru](AGENTS.md)
- [Discovery și comenzi de inventariere](docs/discovery.md)
- [Specificație preliminară](docs/specification.md)
- [Backlog](https://github.com/aviroms/wizard-api/issues)

Reutilizăm wizard-net, fără porturi publicate și fără modificarea workflow-urilor existente. TLS verificat obligatoriu. Exclusiv conectivitate și citire până la aprobare explicită pentru scriere.

Primul pas: executarea inventarului din issue #1 și analiza rezultatelor. Nu porni containerul vechi înainte de analiză.
