# Mattino in mappa: generatore del video quotidiano

Da un file di dati con le notizie del giorno crea un video verticale 1080x1920: mappa animata, sottotitoli parola per parola, scheda con titolo e fonti, tre punti chiave, voce italiana. Tutto gratuito. Le regole editoriali sono in `ISTRUZIONI-PROGETTO.md`, il lavoro di ogni mattina in `ATTIVITA-QUOTIDIANA.md`.

## Uso
```
bash prepara.sh                                   # una volta per macchina, circa 1 minuto
bash genera.sh giornata.json prova.jpg            # foglio di fotogrammi da guardare, circa 15 secondi
bash genera.sh giornata.json video.mp4            # video completo, circa 3 minuti
VOCE=nicola bash genera.sh giornata.json v.mp4    # versione da pubblicare
```
Servono ffmpeg, Node con Playwright e Chromium, Python 3. Rete: naturalearth.s3.amazonaws.com, raw.githubusercontent.com, registry.npmjs.org, pypi.org e files.pythonhosted.org; speech.platform.bing.com per la voce Giuseppe; huggingface.co e us.aws.cdn.hf.co per la voce Nicola.

## Il file giornata.json
`esempio.json` è completo e funzionante: partire da una sua copia. `controlla.py` segnala gli errori e suggerisce i nomi giusti.

- `data` (AAAA-MM-GG), `ora` (facoltativa, 8:30), `apertura`, `chiusura`, `nome` (facoltativo), `notizie` (da 4 a 5).
- Ogni notizia: `id`, `tag` (1-2 parole), `paese` (bandierina della scheda), `ora_locale` {nome, fuso}, `titolo` (fino a 62 caratteri), `voce` (fino a 40 parole), `fonti` [{nome, url}] almeno due, `punti` (tre, con `quando`), `bandiere` (fino a 3 Paesi colorati sulla mappa, codici di due lettere), `inquadrature`, `elementi`.
- Nella `voce` le parole tra *asterischi* diventano ambra nei sottotitoli. Numeri e simboli si scrivono come si leggono: "8 per cento", "14 e 30".
- `quando` è una parola della voce, senza apostrofi né accenti cambiati ("l'Iran" diventa "liran"). Per la seconda occorrenza: "mashhad#2". Anche "inizio".
- `inquadrature`: la prima parte subito, le altre al loro `quando`. `luoghi` è l'elenco di ciò che deve entrare nello schermo; `zoom` facoltativo.
- I luoghi sono nomi italiani di città, Paesi, mari e stretti, oppure {"nome","lon","lat"}.

Elementi (tutti con `quando`; `fino` facoltativo, altrimenti spariscono al cambio di inquadratura; `colore`: rosso, ambra, bianco, azzurro, verde):

| tipo | campi | uso |
|---|---|---|
| etichetta | luogo, testo, lato (r l u d) | nome di un luogo |
| esplosione | luogo, forza | attacchi confermati |
| missili, aerei | da, a, quanti | solo se le fonti ne parlano |
| rotta | da, a | viaggi, diplomazia, commerci |
| onde | luogo | sirene, terremoti, allarmi |
| mirino | luogo | bersagli, minacce |
| bandiera | paese, luogo | forze o delegazioni |
| simbolo | icona, luogo, segno | icona Tabler (tabler.io/icons); senza luogo si mette in un angolo libero |
| numero | valore, testo | una cifra in un cerchio |
| dato | valore, testo, andamento (su, giu, no), icona | economia, percentuali |
| nota | testo | una precisazione breve |

Massimo 2 tra simbolo, numero e dato nello stesso momento.

## Licenze, verificate il 2/1/2027
- Mappe Natural Earth: pubblico dominio. Bandiere flag-icons e icone Tabler: MIT. Caratteri Archivo e Source Serif: OFL. Musica ed effetti: generati da `audio.py`.
- Voce Nicola (modello Kokoro): Apache 2.0, adatta alla pubblicazione.
- Voce Giuseppe (servizio di lettura di Microsoft Edge): non c'è un documento pubblico di Microsoft che ne autorizzi l'uso in video pubblicati. Usarla solo per l'ascolto personale.

## Spazi di TikTok
Testi e schede restano tra 130 e 1500 pixel dall'alto; sotto gli 840 pixel restano nei primi 890 da sinistra, perché a destra ci sono i pulsanti. Non spostarli fuori.
