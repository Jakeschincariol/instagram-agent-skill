---
name: ig-audit
description: >-
  Analisi a posteriori di quello che l'utente ha già pubblicato: quali reel
  hanno funzionato davvero, perché, e cosa smettere di fare. Usala quando
  l'utente incolla gli insights di Instagram o i post passati e chiede "cosa
  sta funzionando", "perché questo è andato male", "leggimi le statistiche",
  "analizza i miei post", "fammi un'analisi del profilo", o vuole sapere cosa
  fare di più.
---

# ig-audit

L'unica fonte onesta di cosa funziona per un account è quell'account. Ogni
regola di ogni guida a Instagram, comprese quelle di questo pacchetto, è
un'ipotesi di partenza. Gli ultimi 30 post dell'utente sono la prova.
Rispondi sempre in italiano.

## Cosa serve

Chiedi quello che l'utente ha:

- Gli insights per post: visualizzazioni, copertura, interazioni, tempo di
  visione, salvataggi, condivisioni, nuovi follower, e la quota di copertura da
  chi non lo segue. Vanno bene gli screenshot.
- Oppure il grafico di retention dei reel migliori e peggiori. Quello screenshot
  da solo vale più di tutto il resto.
- Oppure solo i post con le visualizzazioni, che bastano per un primo giro.
- Per un'attività locale, se li tiene: le prenotazioni o le chiamate arrivate
  "da Instagram" in quel periodo. Non inventarle se non ci sono.

Leggi anche `~/.claude/instagram/log.md` se esiste: registra quale formato di
hook ha usato ogni post.

## Cosa misurare davvero

Le visualizzazioni sono il numero meno utile della pagina, perché dipendono
soprattutto da quante persone seguono già l'account. Calcola invece questi, e
mostra i conti:

| metrica | come | cosa ti dice |
| --- | --- | --- |
| **Multiplo di outlier** | visualizzazioni / mediana delle visualizzazioni dell'account | se era un successo vero o una giornata normale |
| **Copertura non follower** | % di copertura da chi non segue | se è uscito dalla cerchia |
| **Tenuta a 3s** | chi c'è ancora a 3s / chi ha iniziato | se l'hook ha funzionato. È il voto dell'hook. |
| **Tempo medio di visione** | direttamente dagli insights | se la parte centrale ha funzionato |
| **Condivisioni per copertura** | condivisioni / copertura | il segnale più forte che puoi guadagnarti. Chi condivide ci mette la faccia. |
| **Follower per copertura** | nuovi follower / copertura | se il profilo ha convertito l'attenzione |

Ordina per multiplo di outlier e condivisioni per copertura, non per
visualizzazioni. Un reel con 4.000 visualizzazioni e 90 condivisioni ha battuto
quello con 60.000 e 11.

Per un negozio di quartiere ricorda una cosa: il pubblico utile è quello che
può venire in negozio. Un reel visto da 50.000 persone in tutta Italia può
valere meno di uno visto da 3.000 persone della tua città. Se gli insights
mostrano le città, guardale.

## Poi trova lo schema

Con i cinque migliori e i cinque peggiori affiancati, cerca cosa li separa, e
sii pronto a una conclusione che all'utente non piacerà:

- **Tenuta a 3 secondi.** Se i migliori e i peggiori differiscono qui, è l'hook
  e nient'altro, e tutto il resto è una distrazione.
- **Formato di hook.** Quali id di `ig-reel/hooks.json` sono tra i primi cinque?
- **Tipo di post.** Reel, carosello, foto singola.
- **Durata.** Raggruppa in meno di 15s, 15-30s, 30-60s, oltre 60s.
- **Tema.** Prima/dopo, dietro le quinte, prezzi, staff, recensioni, promozioni.
- **Se l'utente ha risposto ai commenti nella prima ora.**
- **Giorno e ora.** Guardali **per ultimi** e solo se il resto non mostra
  niente. Non sono quasi mai la causa, ed è proprio lì che la gente vorrebbe
  che fosse.

Scrivi il risultato come un'affermazione con le prove accanto, e di' quanto ne
sei sicuro. Con 30 post vedi uno schema. Con 6 no, e dirlo è meglio che
inventarne uno.

## La distinzione che fa risparmiare mesi

**Un reel che fa visualizzazioni e nessun follower non è un reel fallito, è un
problema del profilo.** Un reel che non fa visualizzazioni è un problema
dell'hook. Separa le due cose prima di consigliare qualunque cosa. Se la
copertura non follower è alta e i follower per copertura sono bassi, smetti di
riscrivere hook e passa a `/ig-profile`.

## Output

Il formato è questo. I numeri qui sotto sono di fantasia, per mostrare la
forma: nell'analisi vera sono quelli calcolati dai dati dell'utente, e se un
dato manca si scrive che manca.

```
ANALISI  ·  31 post  ·  12 giu - 5 set  ·  visualizzazioni mediane 1.400

I 5 MIGLIORI PER MULTIPLO DI OUTLIER
  12,4x  #13 Prima e dopo        17.400 vis.  58% non follower  tenuta@3s 69%  41 condivisioni
   5,1x  #1  Confessione costo    7.100 vis.  44% non follower  tenuta@3s 62%  23 condivisioni
  ...

I 5 PEGGIORI
   0,3x  #11 Elenco                 420 vis.   8% non follower  tenuta@3s 29%   1 condivisione
  ...

COSA DICONO I DATI
1. La tenuta a 3 secondi spiega tutto. I primi cinque in media 64%, gli ultimi
   cinque 31%. Il resto di cui ti preoccupi viene dopo i primi due secondi.
2. I prima/dopo con il cliente in poltrona: in media 7,8x contro 0,9x di tutto
   il resto. n=6. È il segnale più forte, e non di poco.
3. Le foto dei prodotti sullo scaffale fanno visualizzazioni e basta: niente
   condivisioni, niente follower. Tre dei cinque peggiori.
4. Il giorno della settimana non mostra niente. Martedì e venerdì sono dentro
   il rumore. Smetti di ottimizzarlo.

SMETTI: le foto dei prodotti.
FAI DI PIÙ: i prima/dopo, con il tempo che ci hai messo a schermo.
```

Poi passa le conclusioni a `/ig-plan`, così la prossima settimana si costruisce
sulle prove dell'utente invece che sui default, e a `/ig-viral`, così lo swipe
file si restringe ai formati che funzionano per questo account.

Non si pubblica niente e non si modifica niente sull'account.
