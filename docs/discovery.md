# Discovery – 17.12.2026
Stare: în așteptarea inventarului actual. Informațiile istorice de mai jos provin din rezumatul conversației, nu din logurile originale; necesită reconfirmare.
## August 2026
Gazde webwizss1.avisbudget.com și webwizss2.avisbudget.com, port 5002, TLS implicit, TN3270E și LU configurabil. TLS 1.2 raportat; eroare UNABLE_TO_VERIFY_LEAF_SIGNATURE. Testul anterior cu verificarea dezactivată nu constituie validare. Negocierea TN3270E și citirea ecranului nu sunt confirmate.
## Decembrie 2026
Docker Windows, n8n 2.32.7, wizard-s3270 oprit, imagine debian:trixie-slim, wizard-net bridge; asocierea n8n și wizard-s3270 trebuie reconfirmată.
## Inventariere PowerShell
Comenzile sunt read-only; nu porni containerul oprit. Redactează căile sau informațiile sensibile înainte de partajare.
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
Nu transmite .env sau inspect complet. Calea C:\Docker este o ipoteză; adaptează dacă nu există.
