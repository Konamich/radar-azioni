Nome: Mattino in mappa – video quotidiano
Orario: ogni giorno alle 7:45, ora di Roma (la Rassegna audio parte alle 7:12 e di solito è online entro le 7:35)

Testo dell'attività:

Prepara il video di oggi di "Mattino in mappa" e consegnalo entro le 8:30, ora di Roma. Scrivi tutto in italiano.

1. PREPARA. Collega il repository Konamich/radar-azioni se non c'è, poi: git clone --depth 1 --branch claude/project-thread-a9nwtr https://github.com/Konamich/radar-azioni ~/mim-repo. Lavora in ~/mim-repo/mattino-in-mappa: leggi LEGGIMI.md e lancia bash prepara.sh in background. Non scrivere nel repository.

2. SCEGLI LE NOTIZIE. Leggi l'edizione di oggi della Rassegna audio, senza modificarla: git fetch --depth 1 origin rassegna && git show FETCH_HEAD:data/edizioni.json (la prima edizione deve avere la data di oggi). Se non c'è ancora, fai tu le ricerche. Scegli 4-5 notizie, le più importanti, di temi diversi e che si possano mostrare su una mappa. Almeno una riguarda l'Italia.

3. RICONTROLLA. Per ogni notizia apri almeno due fonti indipendenti tra testate riconosciute e verifica numeri, nomi, luoghi e orari. Le notizie in corso vanno ricercate di nuovo adesso, perché possono essere cambiate. Niente blog, social, Wikipedia o aggregatori. Se le fonti non concordano, dillo nella voce oppure lascia fuori il dato.

4. SCRIVI oggi.json partendo da esempio.json. Ogni voce ha 25-40 parole, frasi brevi e parole tue. Ogni elemento sulla mappa deve corrispondere a un fatto riportato dalle fonti.

5. PROVA. bash genera.sh oggi.json prova.jpg, poi guarda il foglio: niente testi sovrapposti o tagliati, luoghi giusti, mappa leggibile. Correggi e ripeti finché va bene.

6. GENERA. bash genera.sh oggi.json /mnt/project-files/video/AAAA-MM-GG-mattino-in-mappa-personale.mp4. Salva lì accanto anche oggi.json come AAAA-MM-GG.json. Se la voce usata è Nicola invece di Giuseppe, dillo nel messaggio.

7. CONSEGNA. Manda un messaggio con il video allegato, i titoli delle notizie in una riga e l'ora dell'ultima verifica. Se qualcosa non è riuscito, scrivilo nella prima frase. Non pubblicare il video da nessuna parte.

Se ti viene chiesta la versione da pubblicare: VOCE=nicola bash genera.sh con lo stesso oggi.json, nome che finisce con -da-pubblicare.mp4, dopo aver ricontrollato le notizie in corso.
