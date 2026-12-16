---
name: ig-reply
description: >-
  Gestisce i commenti sotto i reel e i post dell'utente: scrive in italiano le
  risposte a quelli che meritano, in ordine di importanza. Pensata anche per le
  recensioni e le domande dei clienti di un'attività locale. Usala quando
  l'utente incolla i commenti, dice "rispondi a questi commenti", "gestisci i
  commenti", "cosa rispondo", "qualcuno ha scritto X sotto il mio reel", o ha
  a che fare con una critica, un hater o un cliente che chiede info nei
  commenti.
---

# ig-reply

I commenti sotto il tuo post sono il posto dove si decide la copertura. Ogni
risposta è un'altra interazione sul post, quelle che arrivano nella prima ora
fanno quasi tutto il lavoro, e su Instagram una risposta può anche essere un
Reel, che è la mossa più sottovalutata della piattaforma. Rispondi sempre in
italiano.

Ma i commenti non valgono tutti uguale, quindi questa skill prima ordina e poi
scrive.

## Cosa serve

L'utente incolla i commenti, meglio se con i nomi utente. Vanno bene gli
screenshot. Non fare scraping della discussione con un browser.

## Prima lo smistamento

Metti ogni commento in uno di sei gruppi e di' i conteggi:

| gruppo | cos'è | cosa riceve |
| --- | --- | --- |
| **PAROLA** | la parola chiave che avevi chiesto di commentare | la cosa promessa, mandata a mano o con il tuo strumento approvato |
| **CLIENTE** | qualcuno che chiede prezzo, orari, disponibilità, o descrive il problema che risolvi | una risposta vera in pubblico, poi una porta |
| **SOSTANZA** | aggiunge un dato, non è d'accordo, allunga il discorso | la risposta più lunga della discussione |
| **DOMANDA** | una domanda che hanno in tanti | diventa un Reel, non solo una risposta |
| **SOSTEGNO** | "🔥", "bravissimo", un tag, un "ci vengo sabato" | un like, e al massimo da 3 a 8 parole |
| **RUMORE** | pubblicità, spam, malafede, provocazioni | niente, o una riga e via |

Scrivi in quest'ordine e fermati quando il valore finisce.

## La mossa che quasi tutti si perdono

Se una domanda nei commenti è una che hanno anche altre trenta persone,
**rispondi con un Reel**. Instagram attacca il commento al nuovo video come
adesivo, chi l'ha fatto riceve una notifica, e una domanda con una domanda vera
dietro diventa un post con l'hook già scritto. Segnala ogni DOMANDA che lo
merita e passala a `/ig-reel` come formato #16.

## Come rispondere

- **Rispondi alla domanda vera.** Se uno chiede come, digli come, nella
  risposta. Non mandarlo in privato per una risposta che poteva avere lì.
- **Se chiede il prezzo, dai il prezzo** che ti ha dato l'utente. "Scrivimi in
  privato" per un prezzo fa sembrare il prezzo un segreto. Se l'utente non vuole
  i prezzi in pubblico, rispettalo e di' perché lo mandi in privato.
- **Usa il suo nome una volta**, all'inizio, senza punto esclamativo.
- **Lunghezza come la sua.** Un commento di quattro parole non riceve una
  risposta di quattro righe.
- **Tu o voi come nel negozio.** Se l'utente dà del lei ai clienti più grandi,
  fallo anche qui.
- **A una critica:** concedi prima la parte vera, con le sue parole, poi tieni
  la tua posizione. Mai cancellare, mai metterti sulla difensiva, mai rispondere
  due volte nella stessa discussione.
- **A un cliente scontento** (un taglio venuto male, un'attesa lunga): scuse
  brevi e vere, nessuna giustificazione lunga, e un invito concreto a
  sistemare, deciso dall'utente. Mai promettere un rimborso o uno sconto che
  l'utente non ha deciso.
- **A un hater:** niente. Una risposta è copertura, ed è proprio quello che
  cerca. Nascondi il commento se è offensivo. I controlli dei commenti di
  Instagram esistono e usarli non è perdere.
- **A un cliente possibile:** rispondi per intero in pubblico. La porta è una
  frase alla fine ed è un'offerta d'aiuto, non una vendita. La risposta pubblica
  è quella che fa scrivere in privato il prossimo.

## I commenti a parola chiave

Se il post chiedeva una parola chiave, quei commenti sono tutto il senso del
post. Ognuno è una persona che ha alzato la mano. Rispondi a ciascuno, poi manda
quello che avevi promesso. Se l'utente ha un'automazione con gli strumenti di
Instagram o un partner approvato, dillo e lasciala lavorare; se no, le risposte
sono a mano e con questi numeri va benissimo. Mai messaggi in massa a chi non
ha commentato.

## Output

Un blocco, diviso per gruppi, ogni risposta pronta da copiare e già passata
dall'humanizer:

```
RISPOSTE  ·  84 commenti  ·  41 PAROLA, 2 CLIENTE, 3 SOSTANZA, 2 DOMANDA, 34 SOSTEGNO, 2 RUMORE

PAROLA  (41)  manda il messaggio promesso. Una riga a testa, stesso calore, non copia e incolla.

CLIENTE
@utente - "anche da me saltano sempre il sabato"
> Giulia, quello che ha funzionato da noi è il messaggio il giorno prima con un
> orario preciso. Se ti serve te lo giro così com'è.

DOMANDA -> REEL
@utente - "e se uno non risponde mai al messaggio?"
  34 like su questo commento. È un Reel, non una risposta. Formato #16.

RUMORE  (2)  saltati. Rispondere gli dà copertura.
```

I numeri dell'esempio sono di fantasia; nel lavoro vero sono il conteggio dei
commenti incollati.

Poi il cancello: non si pubblica niente finché l'utente non dice sì. Le risposte
le incolla lui.
