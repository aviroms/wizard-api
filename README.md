# Wizard API

Serviciu REST intern pentru integrarea Avis Budget Wizard cu n8n, folosind Python, FastAPI și s3270 în Docker.

**Stare:** fundația Docker și endpoint-ul local `/health` pregătite în #3. Build-ul și smoke test-ul Docker izolat au trecut validarea locală; PR-ul așteaptă aprobarea merge-ului. Serviciul nu este instalat. TLS și TN3270E rămân de validat.

- [Reguli de lucru](AGENTS.md)
- [Discovery și comenzi de inventariere](docs/discovery.md)
- [Specificație preliminară](docs/specification.md)
- [Docker și validare locală](docs/docker.md)
- [Backlog](https://github.com/aviroms/wizard-api/issues)

Reutilizăm wizard-net, fără porturi publicate și fără modificarea workflow-urilor existente. TLS verificat obligatoriu. Exclusiv conectivitate și citire până la aprobare explicită pentru scriere.

Issue #3: testele statice/Python și verificarea Docker izolată au trecut. Păstrăm containerul vechi oprit; nu modificăm workflow-urile n8n. Nu pornim serviciul pe `wizard-net` înainte de aprobarea explicită.
