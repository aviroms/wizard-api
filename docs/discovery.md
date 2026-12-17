# Discovery – 17.12.2026
**Stare:** inventarul infrastructurii analizat; conectivitatea curentă și TLS urmează să fie testate în issue #4. Nu s-au pornit containere și nu s-a conectat nicio sesiune Wizard.

## August 2026 (istoric)
Datele provin din rezumatul conversației, nu din logurile originale: gazde webwizss1.avisbudget.com și webwizss2.avisbudget.com, port 5002, TLS implicit, TN3270E și LU configurabil. TLS 1.2 raportat; eroare UNABLE_TO_VERIFY_LEAF_SIGNATURE. Testul anterior cu verificarea dezactivată nu constituie validare. Negocierea efectivă TN3270E și citirea ecranului nu sunt confirmate.

## Inventar confirmat la 17.12.2026
Sursă: rezultatele PowerShell furnizate de administrator.
| Componentă | Rezultat |
|---|---|
| Docker Desktop / Engine | 4.99.0 / 29.9.3 |
| Docker Compose | 5.7.0 |
| Context / arhitectură | desktop-linux / linux/amd64 |
| n8n | 2.32.7; activ pe bridge și wizard-net |
| wizard-net | Bridge locală, IPv4, Internal=false; creată în 27.08.2026 |
| Membri activi la inventar | n8n; wizard-s3270 este asociat, dar oprit și fără IP activ |
| wizard-s3270 | debian:trixie-slim; Exited (255), ultima oprire 09.09.2026; OOMKilled=false |
| Mount-uri / PortBindings | [] / {} |
| Pachete identificate prin docker diff | s3270, x3270if, openssl, 3270-common, ca-certificates |
| Configurație | /etc/3270/ibm_hosts și CA standard Debian; versiunile pachetelor și conținutul configurației nu sunt confirmate |
| Fișiere locale | C:\Docker conține avis-mcp; căutarea recursivă wizard/3270 nu a returnat fișiere |

Nu s-au identificat scripturi proprii sau certificate CA suplimentare în diff. Acest rezultat nu dovedește că TLS pentru Wizard funcționează, nu exclude fișiere în alte directoare și nu stabilește cauza codului de ieșire 255. Nu este necesar să repornim containerul vechi.

## Concluzii și propunere pentru #3
- Reutilizăm wizard-net ca rețea externă în Compose; n8n este deja conectat, deci nu necesită reconfigurare.
- Construim o imagine nouă, reproductibilă (Python/FastAPI/s3270), nu facem docker commit din vechiul container. Păstrăm wizard-s3270 oprit, nemodificat, ca referință.
- API-ul nu publică porturi pe gazdă. Acces n8n prin DNS de serviciu, fără IP static. wizard-net nu este izolată de egress; conexiunea Wizard are nevoie de acces extern. Verificarea accesului și autentificarea API rămân criterii de acceptare #7.
- Numele serviciului propus: wizard-api; port intern propus 8000, de confirmat la implementare.
- #4: reconfirmăm DNS/TCP și verificarea TLS/hostname către ambele gazde, folosind CA standard și, numai dacă este necesar, CA autorizată suplimentară. Nu preluăm certificate necunoscute drept CA de încredere și nu folosim bypass. Nicio autentificare sau comandă Wizard la testul TLS.
- #5/#6: verificăm versiunea efectivă s3270, negocierea TN3270E, LU, ecranul inițial și ulterior login/logout cu cont autorizat. Nicio operațiune care modifică date.
- Nu este necesară migrarea n8n înainte de implementare.

## Inventariere PowerShell (reproductibilă)
Comenzile sunt numai pentru observare; nu porni containerul oprit. Redactează datele sensibile înainte de partajare.

```powershell
docker version
docker compose version
docker context show
docker ps -a --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Networks}}\t{{.Ports}}"
docker images
docker network inspect wizard-net
docker inspect wizard-s3270 --format '{{json .State}}'
docker inspect wizard-s3270 --format '{{json .Config.Image}}'
docker inspect wizard-s3270 --format '{{json .Mounts}}'
docker inspect wizard-s3270 --format '{{json .HostConfig.PortBindings}}'
docker inspect wizard-s3270 --format '{{json .NetworkSettings.Networks}}'
docker diff wizard-s3270
docker inspect n8n --format '{{json .NetworkSettings.Networks}}'
docker exec n8n n8n --version
Get-ChildItem C:\Docker -Force
Get-ChildItem C:\Docker -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.FullName -match 'wizard|3270' } | Select-Object FullName, Length, LastWriteTime
```
Nu transmite .env sau inspect complet.
