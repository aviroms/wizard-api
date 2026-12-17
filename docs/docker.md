# Docker – implementare și validare Issue #3

## Configurație

Imagine nouă, independentă de containerul istoric. Python 3.12.16 slim-trixie cu digest de index fixat; s3270 și 3270-common 4.3ga10-5. APT folosește un snapshot Debian semnat (16.12.2026), inclusiv pentru OpenSSL, CA și dependențele sistemului. Excepția Valid-Until este numai pentru metadatele arhivei istorice, nu pentru validarea TLS sau semnăturile pachetelor. Pachetele Python directe și tranzitive sunt fixate în requirements.txt; instalarea folosește wheels și verifică dependențele. Înainte de deployment trebuie verificată imaginea construită pentru vulnerabilități; revizuim periodic versiunile/digestul/snapshot-ul pentru actualizări de securitate; build-ul local a trecut, dar reproducerea binară identică nu a fost verificată.

Surse pentru selecția versiunilor: [imagine Python oficială](https://hub.docker.com/layers/library/python/3.12.16-slim-trixie/images/sha256-0f83099f3138aad8ba379660c184dfca9b0952f2f9ce77403afc73478650d28a?tab=layers), [s3270 Debian](https://packages.debian.org/trixie/s3270), [arhiva Debian Snapshot](https://snapshot.debian.org/). Lock-ul Python a fost verificat în mediul de dezvoltare, iar versiunile runtime principale și consistența dependențelor au trecut smoke test-ul din imagine.

- Container non-root UID/GID 10001, root filesystem read-only, tmpfs pentru /tmp, fără capabilități Linux, fără escaladarea privilegiilor; un worker.
- Serviciu `wizard-api`, port intern TCP 8000, rețeaua externă existentă `wizard-net`, fără `ports`, fără IP fix. După o aprobare ulterioară de pornire, DNS de serviciu: `http://wizard-api:8000/health`.
- Imagine `wizard-api:issue-3`; fără restart automat în etapa de validare.
- La acest pas există **numai GET /health** (200, JSON `{"status":"ok"}`). Nu este o verificare de conectivitate/readiness Wizard. OpenAPI/Swagger, ReDoc și orice endpoint de terminal sunt dezactivate/inexistente.
- Nu se inițiază s3270, DNS, conexiuni Wizard sau autentificare automat. TLS efectiv se testează separat (#4); TN3270E și login la #5/#6; autentificarea API înainte de orice endpoint funcțional (#7).

## Configurare externă

Variabilele de pe gazdă `WIZARD_SECRETS_DIR` și `WIZARD_CONFIG_DIR` trebuie să indice directoare existente, separate, în afara clonei. Compose le montează doar pentru citire la /run/secrets și /run/config. Nu transmite valori de secrete ca variabile de mediu. Pentru #3 sunt suficiente directoare goale/sintetice: API-ul nu citește credențiale, iar fișierul CA nu este necesar. Variabilele din .env.example pentru Wizard rămân rezervate etapelor următoare; nu sunt încă transmise aplicației. Nu adăuga CA necunoscute și nu copia certificate private.

Pe Linux, când se ajunge la testul autorizat de login, administratorul trebuie să dea UID/GID 10001 doar drepturile de traversare/citire strict necesare pentru directoarele și fișierele dedicate; pe Windows Docker Desktop verifică drepturile de acces la directoare. Nu folosi permisiuni globale de scriere sau citire pentru date reale. Mount-urile read-only nu înlocuiesc ACL-urile de pe gazdă.

Contextul de build este limitat prin allowlist în .dockerignore. Nu conține .env, secrete, certificate, documentație sau rezultate de test.

## Teste înainte de merge

### 1. Teste Python și structură Compose (fără Docker)

Din directorul repository-ului, într-un mediu Python 3.12:

```text
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -p "test_*.py" -v
```

Se verifică health fără DNS/conexiune/procese, metoda și rutele permise, răspunsurile de eroare ale healthcheck-ului, rețeaua externă, lipsa porturilor, hardening, mount-uri, fixarea versiunilor și contextul de build.

### 2. Build și smoke test izolat (Docker Desktop, PowerShell)

**Numai după aprobarea validării locale**, din clona branch-ului de review:

```powershell
.\scripts\test-docker.ps1
```

Scriptul:
1. Creează directoare temporare cu fixture-uri sintetice, nu folosește .env real și validează configurația Compose rezolvată (config, nu up).
2. Construiește imaginea locală (necesită acces la Docker Hub, Debian Snapshot și PyPI).
3. Pornește exclusiv un container temporar cu nume unic și `--network none`, fără porturi publicate, cu aceleași restricții de runtime. Niciun container nu se atașează la wizard-net.
4. Așteaptă healthcheck-ul Docker și verifică UID/GID, versiunile, lipsa porturilor, mount-uri read-only și HTTP local, inclusiv rute inexistente.
5. Șterge containerul temporar și directoarele sintetice, inclusiv la eșec; păstrează imaginea construită pentru analiză.

Aprobarea și rezultatul local (PASS/eșec) se consemnează în #3. Dacă build-ul eșuează la o versiune/snapshot, nu scoate pin-urile și nu dezactiva validarea; transmite eroarea redactată. Nu partaja inspect complet, loguri cu secrete sau ecrane Wizard.

## Pornire ulterioară și rollback

Nu este autorizată de #3 fără acord explicit. După acord, verifică în prealabil că wizard-net există și n8n rămâne conectat. Nu este necesară crearea unei rețele alternative. Configurarea și testele de autentificare/conectivitate ulterioare sunt încă deschise.

Comenzile de start/stop se vor utiliza doar în etapa aprobată, din aceeași clonă și cu aceeași configurație de proiect:
```text
docker compose up -d --no-build wizard-api
docker compose stop wizard-api
docker compose rm -f wizard-api
```

Rețeaua externă nu este gestionată de Compose. Nu porni, opri, modifica sau șterge vechiul container Wizard, n8n ori rețeaua existentă.

## Stare

Rezultate din mediul de dezvoltare, 17.12.2026: 11/11 teste Python/statice PASS; toate cele 13 versiuni Python din lock corespund mediului local; test HTTP local Uvicorn pe loopback PASS. Mediul de dezvoltare nu dispune de Docker sau PowerShell.

Validare locală pe Docker Desktop, raportată de administrator la 17.12.2026 pentru commit-ul de implementare `deeed922`: build PASS (14,7 s); smoke test 3/3 PASS (0,811 s); `pip check` fără dependențe incompatibile. Scriptul a încheiat cu `PASS: isolated local build and smoke test. Nothing deployed.` Avertismentul privind cache-ul pip neinscriptibil este neblocant și compatibil cu restricțiile de runtime; nu se modifică permisiunile. La momentul validării nu se efectuaseră merge, deployment ori teste de conectivitate Wizard. Administratorul a aprobat integrarea PR #13; aprobarea nu include deployment.
