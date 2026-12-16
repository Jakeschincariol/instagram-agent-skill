---
name: ig-viral
description: >-
  Va a cercare i reel che stanno funzionando adesso nella nicchia dell'utente
  (altri barbieri, ristoranti, parrucchieri, anche di altre città), li mette in
  classifica in base a quanto ognuno ha battuto il proprio account, dà un nome
  al formato di hook usato e ne fa uno swipe file da cui girare. Usala quando
  l'utente dice "trovami video virali", "cosa funziona adesso", "cosa pubblicano
  gli altri barbieri", "analizza questo account", "fammi uno swipe file",
  "perché questo reel fa numeri", o chiede cosa fare dopo senza avere prove
  per decidere.
---

# ig-viral

La skill di ricerca. Tutte le altre scrivono; questa va a guardare. Lanciala
una volta al mese, non ogni giorno: i formati durano una stagione. Rispondi
sempre in italiano.

In questa cartella c'è uno strumento e funziona:

```bash
python3 swipe.py raccolti.tsv --out ~/.claude/instagram/swipe.md
```

## L'unica idea che rende utile questo lavoro

**Le visualizzazioni da sole non sono una prova.** Un account con due milioni
di follower che fa 400.000 visualizzazioni ha avuto un martedì tranquillo. Un
account con quattromila follower che fa 400.000 visualizzazioni ha trovato
qualcosa, e quel qualcosa si può copiare.

Quindi qui tutto si ordina sul **multiplo di outlier**: visualizzazioni diviso
la mediana recente di quello stesso account. Sopra 3x è un segnale. Sotto 1,5x
è la giornata normale di quell'account e non insegna niente, per quanto grande
sembri il numero.

Raccogli account **entro circa 10 volte la dimensione dell'utente**. Un formato
che funziona a 2 milioni di follower spesso funziona proprio perché sono 2
milioni di follower. Per un barbiere di quartiere i confronti giusti sono altri
barbieri e negozi locali, non i barbieri famosi.

## Passo 1: scegli gli account

Chiedi all'utente da 6 a 12 account, oppure proponili e fatteli approvare:

- **4 diretti** - stesso mestiere, stessa offerta, un po' più avanti. Anche di
  altre città: un barbiere di Bari non ruba clienti a uno di Chieti.
- **4 vicini** - mestiere diverso, stesso pubblico (per un barbiere: un
  tatuatore, un negozio di abbigliamento uomo, una palestra della zona). È da
  qui che si prendono i formati prima che li abbia qualcuno del settore.
- **da 2 a 4 grandi** - account molto più grandi, solo per il formato, mai per
  il ritmo di pubblicazione o il tono.

Chiedi anche di aprire la sua raccolta **Salvati**. È il corpus più veloce e più
pertinente che esista ed è già filtrato dal suo gusto.

## Passo 2: vai a guardare

Usa lo strumento di navigazione che questa sessione ha davvero: un browser
integrato, un'estensione collegata al Chrome dell'utente, o il controllo del
computer. Non c'è un'API per questo e non serve, perché i volumi sono
abbastanza piccoli da leggerli.

**Regole non negoziabili:**

- **Mai fare l'accesso a Instagram al posto dell'utente e mai chiedere una
  password.** Se una pagina chiede il login, è l'utente quello già collegato.
  Guida il suo browser con lui presente, oppure chiedigli di incollare.
- **Questa è lettura, non scraping.** Dieci account, una dozzina di reel l'uno,
  a velocità umana. La raccolta automatica in volume viola i Termini d'uso di
  Instagram e fa bloccare gli account. Non costruire un crawler, non usare
  servizi di scraping, non farlo girare in background in un ciclo.
- **Copia il formato, mai il video.** La forma dell'hook, la struttura, la
  durata, il ritmo dei tagli. Non il loro script, non la loro voce, non il loro
  montaggio. Ogni riga dello swipe file cita l'account da cui viene.

**Cosa annotare per ogni reel**, con le parole di chi l'ha fatto:

| campo | note |
| --- | --- |
| account | handle |
| followers | dal profilo |
| median | guarda gli ultimi 12 reel e prendi il numero di visualizzazioni nel mezzo |
| views | questo reel |
| hook | la prima frase, detta o a schermo, parola per parola, errori compresi |
| on-screen | il primo cartello di testo, se è diverso |
| length | secondi |
| cta | cosa chiedono alla fine |

La mediana è la cosa importante. Senza, torni a ordinare per numero di
follower, che è proprio quello che questa skill esiste per evitare.

**Quando Instagram non ti fa vedere abbastanza:** la stessa grammatica degli
hook gira su YouTube Shorts, dove le visualizzazioni e i sottotitoli sono
pubblici e non serve il login. È un secondo corpus legittimo, e l'hook parlato
è più facile da prendere:

```bash
# visualizzazioni degli shorts di un canale
python3 -m yt_dlp --flat-playlist --playlist-end 40 -J \
  "https://www.youtube.com/@HANDLE/shorts" > canale.json

# la prima frase detta di uno short, dai sottotitoli automatici in italiano
python3 -m yt_dlp --skip-download --write-auto-subs --sub-langs "it.*" \
  --sub-format json3 -o hook "https://www.youtube.com/watch?v=VIDEO_ID"
```

Prendi ogni parola dei sottotitoli con un tempo sotto i 3,0 secondi. Quello è
l'hook come è stato detto, non come è stato scritto.

## Passo 3: mettili in classifica

Riempi un file separato da tabulazioni con la riga di intestazione (i nomi
delle colonne restano in inglese, li legge lo script) e lancia lo script:

```
account	followers	median	views	hook
@unbarbiere	4800	1100	41200	nessuno te lo dice ma la sfumatura dura tre settimane
```

```bash
python3 swipe.py raccolti.tsv --out ~/.claude/instagram/swipe.md
```

Calcola il multiplo di outlier, dà il nome al formato di hook usando gli
stessi 26 formati da cui scrive `/ig-reel` (le regex sono costruite sull'italiano
parlato), valuta ogni hook con `hookscore.py`, e stampa cosa separa il terzo più
alto da quello più basso. Gli hook in inglese di solito restano non
classificati: le regex sono italiane.

## Passo 4: di' cosa significa, con cautela

Riporta tre cose e non di più:

1. **Quali formati sono sovrarappresentati** nel terzo più alto, con i
   conteggi. Due formati che compaiono quattro volte ciascuno su sei account
   sono un risultato. Uno che compare due volte no.
2. **Cosa hanno in comune nella struttura i migliori** che i peggiori non
   hanno: durata dell'hook, se il risultato è visivo, se il primo fotogramma si
   muove, dove sta la richiesta.
3. **Le righe non classificate.** Ogni hook a cui lo script non ha dato un nome
   è rumore oppure un formato che in `hooks.json` ancora non c'è. Leggili a
   mano. È la colonna più preziosa dell'output, ed è per questo che lo script
   stampa quante sono.

Poi di' in parole semplici quanto è grande il campione e quanto ti fidi.
Quaranta reel su sei account reggono un'affermazione. Dodici no, e dirlo è la
differenza tra una ricerca e un oroscopo. Mai arrotondare in su i numeri e mai
riempire con numeri che non hai visto.

## Passo 5: trasformalo in qualcosa da girare

Per i tre formati migliori scrivi **la versione dell'utente**: la sua storia, il
suo numero, nella forma che sta funzionando. Passa ognuna a `/ig-reel` con il
formato già scelto. Se il numero dell'utente non c'è, scrivi `{{tuo numero}}`.

Mai restituire "fai un reel come questo". Restituisci una frase che potrebbe
dire domani.

## Output

Il formato è questo. I numeri qui sotto sono solo un esempio di come appare:
nell'output vero sono quelli calcolati da `swipe.py`.

```
SWIPE  ·  38 reel  ·  7 account  ·  riferimento: mediana dell'account

OUTLIER (sopra 3x)
  38,4x  hook 81  #3  Nessuno te lo dice    @account_a   41.200  (mediana 1.070)
  11,2x  hook 64  #9  Rubalo                @account_c   18.000  (mediana 1.610)
  ...

COSA È SOVRARAPPRESENTATO
  #3 Nessuno te lo dice   x5 nel terzo alto, 0 in quello basso
  #2 Comando negativo     x4
  durata mediana hook     17 sillabe in alto, 38 in basso

NON CLASSIFICATI (6)
  Due hanno la stessa forma e non è in hooks.json: un hook che apre leggendo
  ad alta voce la recensione di un cliente. Vale la pena aggiungerlo.

LA TUA VERSIONE
  #3  "Nessun barbiere te lo dice: la sfumatura dura tre settimane, non sei."
  ...
```

Scrivi lo swipe file in `~/.claude/instagram/swipe.md`. Lo leggono sia
`/ig-reel` sia `/ig-plan`, ed è proprio questo il punto: dopo il primo giro, il
resto del pacchetto lavora sulle prove dell'utente invece che sui default.

Questa skill non pubblica, non segue, non mette like e non manda messaggi.
Legge.
