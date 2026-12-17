# Specificație preliminară v0.1
## Scop
n8n → HTTP/JSON → FastAPI → Python session manager → s3270 → Wizard prin TLS verificat. Reutilizăm wizard-net externă, fără publicare porturi pe gazdă. Nu așteptăm migrarea n8n.
## Cerințe
- Imagine reproductibilă, configurare externă, fără IP-uri fixe sau căi Windows în cod; secrete montate separat.
- Verificare certificat și hostname pentru fiecare gazdă, CA de încredere configurabilă; fail closed.
- API intern autentificat; API key este propunere, de validat. Rețeaua Docker singură nu constituie autentificare.
- Sesiuni cu timeout, logout, serializare operațiuni, verificare stare ecran și reconectare controlată. O singură sesiune inițial este propunere, de validat; fără retry automat al comenzilor ambigue.
- Endpoint-uri explicite de citire, fără execuție arbitrară. Health local fără acces Wizard implicit.
- Loguri redactate, fără ecrane brute sau credentiale.
- Teste sintetice înainte de conectare; apoi DNS/TCP/TLS, negociere TN3270E, citire ecran, login autorizat și operațiune de consultare aprobată. Nicio modificare de date.
- Workflow n8n nou, manual, numai după validarea API; cele existente rămân intacte.
## Decizii deschise
Lanț CA, versiune s3270, mecanism de autentificare, LU și cont autorizat, concurență, prima tranzacție read-only. Nu implementăm până la analiza discovery.
## Acceptare
TLS valid pentru gazdele utilizate, API fără port publicat, acces intern autorizat, citire comparată cu terminalul manual, teste de timeout și reconectare, documentație deployment/rollback.
