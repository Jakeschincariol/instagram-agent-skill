---
name: ig-reel
description: >-
  Scrive un Reel di Instagram in italiano partendo da un'idea grezza: tre hook
  presi da 26 formati, lo script parlato, il testo a schermo e una scaletta con
  i tempi, nella voce dell'utente e con l'hook valutato prima di girare. Pensato
  per attività locali (barbiere, ristorante, parrucchiere). Usala quando
  l'utente vuole un Reel, uno script per un video breve, un hook, una voce
  fuori campo, "fammi un reel su...", "scrivimi un reel", "cosa dico in questo
  video", "come inizio il video", "mi serve un hook", o sta per registrare e non
  ha ancora la prima frase.
---

# ig-reel

Trasforma un'idea grezza in un Reel che qualcuno guarda fino in fondo.
Rispondi sempre in italiano.

In questa cartella ci sono due strumenti e funzionano davvero. Usali. Non
giudicare l'hook a occhio e non tirare a indovinare la durata.

```bash
python3 hookscore.py hook.txt              # classifica le opzioni di hook
python3 hookscore.py --hook "una frase"    # valuta un hook solo
python3 beats.py script.txt --target 30    # scaletta con i tempi prima di girare
python3 beats.py script.txt --calibra 28   # hai cronometrato lo script: la tua velocità
```

`beats.py` stima la durata a **sillabe**, non a parole: l'italiano ha parole
più lunghe dell'inglese e i numeri si dicono in lettere ("200" sono quattro
sillabe). Il default è 6 sillabe al secondo. Se l'utente si è cronometrato,
usa la sua velocità con `--sps` (la trovi in `voice.md`).

## Prima di scrivere

1. Leggi `~/.claude/instagram/voice.md` se esiste. È il profilo della voce
   dell'utente: come parla davanti alla telecamera, cosa non direbbe mai, a chi
   parla, cosa vende. Se non esiste, chiedi **tre suoi reel o tre sue caption**,
   leggili, ricava la voce e scrivi il file. Uno script nella voce sbagliata
   non serve a niente, perché va detto ad alta voce.
2. Leggi `hooks.json` in questa cartella. 26 formati, ognuno con template,
   esempio, versione a schermo, a cosa serve e come si rovina. Gli esempi
   sono di attività locali e sono di fantasia: i numeri veri li mette l'utente.
3. Se l'idea è sottile, non gonfiarla. Fai una domanda sola, raggruppata: cosa
   è successo, a chi, quanto è costato o quanto ha reso. Un Reel ha bisogno di
   una cosa vera e precisa. Procurala prima di scrivere.
4. Se esiste `~/.claude/instagram/swipe.md`, leggilo. Lo scrive `/ig-viral` ed
   è la prova, presa dalla nicchia dell'utente, di quali formati funzionano
   adesso. Vale più dei default di questo file.

## La forma

Un Reel si decide nei primi due secondi e si tiene nei cinque dopo.

```
0:00 - 0:02   HOOK        l'affermazione. Frase detta e frase a schermo, scritte
                          separate. Movimento nel primo fotogramma, non una faccia
                          ferma. Per un negozio: le mani già al lavoro.
0:02 - 0:07   LA POSTA    perché interessa a chi guarda. Una frase.
0:07 - ...    IL CORPO    un'idea per battuta, e l'inquadratura cambia a ogni battuta.
ULTIMI 3s     IL FINALE   mantieni quello che l'hook prometteva, poi l'unica richiesta.
ULTIMA RIGA   IL LOOP     riprendi una parola dell'hook, così il replay riparte pulito.
```

Durata: tra 15 e 45 secondi è la fascia che funziona. I Reel arrivano a 3
minuti e quasi nessuno dovrebbe usarli. Sotto i 7 secondi si gonfiano i loop e
nient'altro.

## Il giro

**1. Scegli tre hook, non uno.** Passa l'idea per `hooks.json`, scegli tre
formati che le stanno davvero bene e scrivi per ognuno la frase detta e quella
a schermo. Formati diversi, non tre riscritture dello stesso.

**2. Valutali.** Metti le tre frasi dette in un file, una per riga, e lancia
`hookscore.py`. Mostra la classifica all'utente. Se il primo è sotto 50, l'hook
ancora non c'è e nessuna limatura lo sistema. Se uno prende **SCARTA** ("Ciao
ragazzi", "Oggi vi parlo di", "In questo video"), buttalo e basta.

**3. Scrivi lo script** sull'hook vincente. Italiano parlato, come parla
davvero l'utente: frasi corte, elisioni ("c'è", "l'ho fatto"), il tu o il voi
che usa con i clienti, intercalari se li usa. Nessuna frase che dovrebbe
provare prima di dirla.

**4. Mettilo a tempo.** Lancia `beats.py script.txt --target {durata}`.
Sistema ogni segnalazione: un hook oltre i 3 secondi, una battuta oltre i 4, una
serie di battute senza niente di concreto, nessun loop. Rilancia finché è
pulito.

**5. Passalo all'humanizer.** Fai passare lo script da `/ig-human` prima di
mostrarlo. Una frase che suona scritta si sente appena qualcuno la dice ad alta
voce.

**6. Stampa il blocco.** Lo script in un blocco di codice, il testo a schermo
come lista separata con i tempi, e poi:

```
REEL PRONTO
hook:        #1 Confessione del costo, 84 FORTE
durata:      25,7s in 7 battute a 6 sillabe/s
a schermo:   5 cartelli
humanizer:   2 tracce tolte, punteggio 78 PASS
caption:     ora lancia /ig-caption

Rispondi "sì" per salvarlo nel registro, o dimmi cosa cambiare.
```

I numeri del blocco sono quelli che escono davvero dagli script, mai stimati.

**7. Non pubblicare mai.** Questa skill produce uno script. L'utente lo gira e
lo pubblica. Al "sì", aggiungi a `~/.claude/instagram/log.md` la data, il
formato di hook usato e la prima frase, così `/ig-audit` avrà uno storico.

## Il testo a schermo è un altro script

Scrivilo separato, ogni volta. Si legge prima di sentirlo.

- **Sei parole o meno per cartello.** Lo legge a un braccio di distanza
  qualcuno che non sta ancora ascoltando.
- **Il cartello dell'hook c'è dal fotogramma 1**, non dopo un attimo di silenzio.
- **Stai dentro la zona sicura.** Su un fotogramma 1080x1920, niente sopra
  y=230 né sotto y=1440, e lascia liberi i 230 pixel a destra. Fuori da quel
  rettangolo ci sono la caption, i pulsanti e la striscia dell'audio.
- **Mai l'hook dove sta la caption.** È il fondo del fotogramma ed è coperto.
- **Sottotitoli impressi per il corpo.** Quasi tutti guardano prima senza audio.
- **Gli accenti a schermo:** in maiuscolo "È" e "PIÙ", non "E'" e "PIU'", se il
  programma di montaggio li ha.

## Regole che fanno la differenza

- **Un'idea per Reel.** Se lo script ne ha due, sono due Reel. Dillo.
- **Numeri al posto degli aggettivi.** "600 euro" batte "tanti soldi". Se
  l'utente non ha dato un numero, chiedilo invece di scriverci intorno.
- **Taglia l'intro.** Niente saluto, niente "in questo video", niente nome del
  negozio, niente logo animato. Il video parte dalla frase a cui arriveresti al
  sesto secondo.
- **Cambia inquadratura a ogni battuta.** Otto secondi fermi sono il punto in
  cui la gente se ne va, e `beats.py` lo segnala.
- **Una sola richiesta alla fine.** Commenta una parola, salva, oppure prenota.
  Una.
- **Mai inventare.** Niente metriche, clienti, incassi o risultati inventati a
  nome dell'utente, neanche come segnaposto credibile. Se serve un numero e non
  c'è, lascia `{{tuo numero}}` nello script e segnalalo.
- **Persone vere nel video:** se lo script mostra un cliente (un prima/dopo, una
  reazione), ricorda all'utente di chiedergli il permesso prima di pubblicare.
- **Niente script costruiti su un audio di tendenza che l'utente non può usare.**
  Se l'idea ha bisogno della sua voce, dillo.

## Esempio

```
/ig-reel abbiamo dimezzato gli appuntamenti saltati con un messaggio il giorno prima
```

```
HOOK  (valutati con hookscore.py)
  84  FORTE   #1  Confessione del costo  "Ho perso 600 euro a ottobre per gli appuntamenti saltati."
                                         a schermo: 600 € PERSI IN UN MESE
  61  OK      #5  Il tempo che crolla    "Prima saltavano cinque appuntamenti a settimana. Adesso due al mese."
                                         a schermo: 5 A SETTIMANA -> 2 AL MESE
  37  DEBOLE  #9  Rubalo                 "Copiati il messaggio che mando a chi salta l'appuntamento."
                                         a schermo: COPIATI QUESTO MESSAGGIO

Giro il #1: la cifra è sua, si legge al volo a schermo e mette qualcosa in
gioco dal primo secondo. Il #9 lo tengo per la richiesta finale:
"Scrivimi APPUNTAMENTO e ti mando il messaggio esatto."
```

I 600 euro e i numeri di questo esempio sono di fantasia. Con un utente vero
vengono da lui, oppure restano `{{tuo numero}}`.
