---
name: ig-caption
description: >-
  Scrive la caption di Instagram in italiano: la prima riga che sopravvive al
  taglio "... altro", il corpo, l'unica richiesta, le parole per la ricerca e
  pochi hashtag, poi la controlla prima che esca. Usala quando l'utente dice
  "scrivi la caption", "fammi la descrizione", "cosa scrivo sotto al post",
  "testo per il post", ha un reel o un carosello pronto e gli serve il testo,
  o chiede degli hashtag.
---

# ig-caption

Rispondi sempre in italiano. In questa cartella c'è uno strumento e funziona:

```bash
python3 caption.py caption.txt
python3 caption.py caption.txt --keywords "barbiere chieti,taglio uomo"
```

Stampa la caption come la stampa il feed: i primi 125 caratteri in un
riquadro, tutto il resto dietro il tocco. Leggi quel riquadro prima di
qualunque altra cosa hai scritto.

Riconosce le call to action italiane (commenta PAROLA, scrivimi in privato,
salva, condividi o tagga, prenota, link in bio, chiama, passa in negozio,
segui, rispondi a una domanda), tira fuori la parola chiave da "Commenta
TAGLIO", e trova le parole di ricerca anche con accenti, desinenze o parolette
in mezzo ("barbiere chieti" trova "barbiere a Chieti").

## Prima di tutto: che lavoro fa questa caption

È la decisione che rovina le caption quando la si salta.

**Lavoro A: il video li ha già agganciati.** Un Reel ha il suo hook nei primi
due secondi, detto e a schermo. La caption non è un secondo hook, e fare
concorrenza al video è il modo per perdere entrambi. Il suo lavoro è la
richiesta, il contesto che la fa capire, e le parole che la gente cerca.

**Lavoro B: la caption è il contenuto.** Una foto, un'immagine singola, una
copertina di carosello che apre una curiosità. Qui la prima riga è l'hook e
funziona come quello di un Reel: concreta, corta, e tagliata su un cliffhanger,
non a metà di una subordinata.

Chiediti quale stai scrivendo. Se l'utente ha un Reel con un hook forte,
scrivi la A e di' perché.

## La forma

```
Riga 1      125 caratteri visibili. Lavoro A: la richiesta, detta chiara.
            Lavoro B: l'hook.
            Mai un saluto ("Ciao a tutti!", "Eccoci"), mai un hashtag, mai
            un'emoji come primo carattere.
Corpo       paragrafi corti, una riga vuota tra uno e l'altro. Da due a sei.
            Qui vivono le parole per la ricerca.
Richiesta   una. Commenta una parola, salva, scrivimi, oppure prenota. Una.
Hashtag     al massimo cinque, su una riga a parte in fondo, oppure nessuno.
```

Il limite è 2.200 caratteri e quasi niente ne ha bisogno. Una caption che si
guadagna il tocco e poi dà 600 caratteri batte una che ne dà 1.800.

## Hashtag, onestamente

Gli hashtag non sono più una leva per la copertura, e la piattaforma lo ha
detto con una modifica al prodotto. **Dal 18 dicembre 2025 Instagram ha messo un
tetto di cinque hashtag per post**, prima erano trenta, spiegando ai creator
che "using fewer (up to 5) more targeted hashtags, rather than many generic
ones" funziona meglio. Adam Mosseri aveva già detto a febbraio 2025 che gli
hashtag non aumentano la copertura e sono un'etichetta, non una leva di
distribuzione.

Quindi: al massimo cinque, specifici, come etichette di argomento o di luogo.
Se l'utente ha un blocco di venti hashtag salvato nelle note, quel blocco è
peso morto e il controllo lo boccia.

`#viral`, `#fyp`, `#perte`, `#virale`, `#instaitalia` non descrivono niente.
Toglili. Per un'attività locale un hashtag col nome della città
(`#barbierechieti`) almeno dice dove sei.

## Le parole di ricerca contano più degli hashtag

La ricerca di Instagram legge il testo della caption. Quindi la frase per cui
l'utente vuole essere trovato va nella caption come la scriverebbe una persona,
dentro una frase normale. Per un'attività locale quasi sempre è **mestiere +
città**: "barbiere a Chieti" come parole alla terza riga, non "#barbierechieti"
in un blocco in fondo.

Chiedi due o tre di questi termini, poi passali al controllo:

```bash
python3 caption.py bozza.txt --keywords "barbiere chieti,appuntamenti saltati"
```

## Regole

- **Niente link nella caption.** Non si possono cliccare. Un URL nel testo è
  testo morto che dice "questa piattaforma non la uso". Bio o messaggio privato.
- **Una richiesta.** Due richieste valgono quanto nessuna. `caption.py` le conta.
  "Prenota dal link in bio" lo conta come due (prenota + link in bio): lì è la
  stessa azione, quindi decidi tu e dillo.
- **La parola chiave deve essere una che si scrive facile.** Una parola, senza
  spazi, senza emoji, senza accenti, e va detta anche nel video. `Commenta
  TAGLIO` funziona. `Commenta "la guida al taglio"` no.
- **Il telefono si può scrivere, il link no.** Per ristoranti e negozi
  "chiamaci allo {{numero}}" è una richiesta valida. Il numero lo dà l'utente:
  mai inventarlo.
- **Se c'è un link, scrivi a parte il primo commento.** Dillo nel riepilogo.
- **Emoji come punteggiatura, non decorazione.** Il controllo segnala più di 4
  ogni 100 caratteri.
- **Il testo alternativo vale 20 secondi.** Per caroselli e foto, scrivilo. Lo
  leggono gli screen reader e lo legge Instagram.
- **Clienti nelle foto:** se la caption parla di un cliente o lo nomina,
  assicurati che l'utente abbia il suo permesso.

## Il giro

1. Decidi Lavoro A o B e di' quale.
2. Scrivi la bozza.
3. Passala a `/ig-human`. Le caption sono corte, quindi lo slop qui si sente più
   che in qualunque altro punto del pacchetto.
4. Lancia `caption.py` con le parole di ricerca dell'utente. Sistema ogni
   ERRORE. Su ogni AVVISO decidi ad alta voce, non in silenzio.
5. Stampa il blocco pronto da copiare, poi il riepilogo con i numeri usciti
   davvero dagli script:

```
CAPTION PRONTA
lavoro:      A - l'hook lo fa il reel
visibile:    103 dei 125 caratteri prima del taglio
richiesta:   una, commenta APPUNTAMENTO (parola chiave in privato)
hashtag:     3
ricerca:     "barbiere a Chieti" e "appuntamenti saltati" nell'ultimo paragrafo
controllo:   PRONTA
```

Non si pubblica niente. L'utente la incolla.
