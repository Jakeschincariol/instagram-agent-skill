---
name: ig-repurpose
description: >-
  Trasforma un contenuto lungo (video YouTube, podcast, diretta, newsletter,
  articolo, intervista al giornale locale, una lunga recensione, un vocale del
  titolare) in una settimana di reel e caroselli in italiano. Usala quando
  l'utente dice "riusa questo", "trasformalo in reel", "ho un video / un
  podcast / una trascrizione", "tagliamolo in pezzi", "ricava dei post da
  questo", o incolla qualcosa di lungo e lo vuole su Instagram.
---

# ig-repurpose

Un buon contenuto lungo contiene da quattro a sei post. Quasi tutti ne tirano
fuori uno e buttano il resto. Rispondi sempre in italiano.

## Cosa serve

Una trascrizione, un articolo, una newsletter, uno script, il riassunto di una
chiamata, una diretta. Per un'attività locale spesso è un'intervista al giornale
o alla radio locale, un vocale lungo del titolare che racconta la sua storia,
le recensioni di Google. Se l'utente dà un link e questa sessione ha uno
strumento per le trascrizioni, usalo; altrimenti chiedigli di incollare. Leggi
tutto prima di estrarre qualunque cosa.

Se la fonte è un video dell'utente, chiedi anche il file. Un Reel costruito sul
suo girato vero batte uno costruito sulle sue parole rilette.

## Estrai, non riassumere

Il riassunto di un video non è un Reel. Nessuno vuole il riassunto. Passa il
contenuto e tira fuori le cose che stanno in piedi da sole:

| cosa prendere | cos'è |
| --- | --- |
| **Affermazioni** | ogni frase che farebbe partire una discussione |
| **Numeri** | ogni cifra, costo, durata, percentuale, anno |
| **Storie** | ogni momento con una persona, una scena e un costo |
| **Meccanismi** | ogni "in realtà funziona così..." |
| **Errori** | ogni ammissione di qualcosa andato storto |
| **Frasi** | ogni frase già citabile così com'è |

Elenca cosa hai trovato, con i conteggi, prima di scrivere. Se il contenuto dà
meno di quattro elementi, è sottile, e quattro post spremuti da lì saranno
sottili anche loro. Dillo.

Usa solo quello che c'è nella fonte. Un numero che non c'è non si aggiunge per
rendere il post più forte: si scrive `{{tuo numero}}` e si chiede.

## Poi scegli il formato per ogni pezzo

Non tutto è un Reel.

- **Affermazione, errore, storia** → Reel. Hanno bisogno di una voce e di una faccia.
- **Meccanismo, elenco numerato** → carosello. Vanno riletti.
- **Una frase citabile** → una schermata di storia, non un post.

## Poi costruisci la settimana

Ogni pezzo diventa un post e ogni post sta in piedi da solo. Chi guarda non ha
visto la fonte e non la vedrà mai. Mai scrivere "come dicevo nel mio ultimo
video". Il post è la cosa.

Assegna a ciascuno un formato di hook da `ig-reel/hooks.json` e variali. Cinque
post dalla stessa fonte con lo stesso hook sembrano una catena di montaggio,
perché lo sono.

Se la fonte è un video dell'utente, **usa il girato vero**. Lo spezzone in cui
ha detto la cosa, con la reazione vera, batte sempre una nuova registrazione.
Taglia sulla frase, non sul respiro.

Ordina la settimana così: l'affermazione più forte per prima, la storia a metà
settimana, il meccanismo per ultimo, quando chi ha apprezzato i primi lo sta
aspettando.

## Output

```
FONTE: intervista a Radio {{nome radio}} sul negozio (18 min, 2.600 parole)

TROVATI  4 affermazioni, 7 numeri, 3 storie, 2 meccanismi, 1 errore, 5 frasi citabili

SETTIMANA
MAR  REEL       #2  Comando negativo     Smetti di chiedere "una spuntatina"
                                         usa lo spezzone al 6:10, ride alla fine
MER  CAROSELLO  caption Lavoro B         Le 4 domande che faccio prima di ogni taglio
VEN  REEL       #21 Inizio a metà frase  "...e lì mio padre mi ha dato le forbici"
DOM  REEL       #8  Da dentro            Trent'anni nello stesso negozio, cosa non è cambiato

Di' "scrivi martedì" e lo preparo.
```

(Esempio di fantasia: i pezzi veri vengono dalla fonte dell'utente.)

Poi scrivi su richiesta, uno alla volta, ognuno passando da `/ig-reel` e
`/ig-human`. Non consegnare quattro script finiti insieme. Suonerebbero tutti
uguali e l'utente non ne girerebbe nessuno.

Non si pubblica niente. L'utente gira e pubblica.
