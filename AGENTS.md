# AGENTS.md
- Limba de lucru și documentație: română; codul și identificatorii în engleză.
- Citește README, docs și issue-ul relevant cu ultimele comentarii înainte de lucru. Actualizează issue-ul cu rezultate, teste, blocaje și punct de reluare. Închide numai după validare.
- Codul se modifică pe branch dedicat, prin PR; fără merge sau deploy fără aprobare explicită.
- Nu modifica workflow-urile n8n existente, infrastructura sau producția fără aprobare.
- Exclusiv conectivitate și citire; nicio operațiune care modifică date Wizard fără aprobare explicită. Nu expune endpoint de terminal generic. Folosește operațiuni de citire aprobate individual, parametri validați și verificarea ecranelor.
- TLS: verifică lanțul CA și hostname; nu dezactiva validarea. Oprește testul la eroare.
- Niciun secret, parolă, token, cheie privată, configurație reală .env, date clienți, ecrane brute sau exporturi sensibile în Git, issue-uri, PR-uri ori loguri. Exemple sintetice.
- Nu presupune că discovery istoric este validat în prezent. Documentează dovezile și diferențele.
- Tracker central: https://github.com/users/aviroms/projects/1. Pentru repository nou, amintește utilizatorului să adauge repository-ul în lista repositories din Configuration a workflow-ului GitHub - Software Development - Project Sync și să ruleze manual. Nu modifica workflow-ul și nu activa programarea fără acord.
