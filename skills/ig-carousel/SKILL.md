---
name: ig-carousel
description: >-
  Costruisce un carosello di Instagram in italiano: la copertina che fa
  scorrere, il testo slide per slide e i file 1080x1350 da caricare. Usala
  quando l'utente dice "carosello", "fammi un carosello", "slide", "post a
  scorrimento", "trasformalo in un carosello", "listino in slide", o ha
  un'idea a elenco o a passaggi che come foto singola morirebbe.
---

# ig-carousel

I caroselli sono il formato in cui la gente resta di più sulla griglia, perché
scorrere è un'interazione e scrollare no. Hanno anche una seconda occasione:
Instagram può mostrare di nuovo un carosello partendo da una slide successiva a
chi non ha interagito la prima volta, quindi anche la seconda slide deve reggersi
da sola. Rispondi sempre in italiano.

Il formato premia un'idea divisa in passaggi. Punisce una caption tagliata a
pezzi.

## Quando usarlo al posto di un Reel

Usa un carosello quando l'idea ha **una sequenza e va riletta**: passaggi, uno
schema in più parti, un prima e dopo, un elenco da salvare. Per un'attività
locale: il listino spiegato, "come mantenere il taglio a casa in 4 passaggi",
i 5 piatti del menù d'autunno, la settimana tipo dello staff. Usa un Reel quando
l'idea ha movimento, una faccia, o un risultato che va visto mentre succede.

Se l'idea è un'affermazione sola, non è né l'uno né l'altro. Passala a
`/ig-reel` e dillo.

## Struttura

Da 6 a 10 slide. Il massimo è 20 e 20 sono quasi sempre un libro che nessuno
finisce. Sotto le 5 non si comincia nemmeno a scorrere.

```
1         COPERTINA  l'hook. 6 parole o meno, a una dimensione che si legge
                     nella griglia in miniatura. Una riga di promessa sotto.
2         LA POSTA   perché interessa, in una frase. Questa slide è anche una
                     seconda copertina, quindi non può essere preparazione.
3 - N     UN'IDEA PER SLIDE. Un titolo da 3 a 7 parole, al massimo 25 parole
                     sotto. Se una slide ha bisogno di un paragrafo, sono due slide.
N+1       RIEPILOGO  tutto quanto come elenco. È la slide da screenshot.
ULTIMA    RICHIESTA  un'azione. Salva, commenta una parola, oppure prenota. Una.
```

## Regole per il testo delle slide

- **La copertina è l'80% del risultato.** Sei parole. Grandi. Niente nel resto
  del carosello salva una copertina che nessuno scorre.
- **Progetta per il ritaglio della griglia.** La griglia del profilo ritaglia
  un rettangolo verticale, e la proporzione esatta è cambiata più di una volta.
  Costruisci a 1080x1350 e tieni il testo della copertina ben dentro il centro,
  lontano dai 120 pixel esterni su ogni lato, così il ritaglio smette di contare.
- **Numera le slide** (3/8). Quando si vede la fine, si arriva in fondo più spesso.
- **Nessuna slide è un paragrafo.** Se non si dice in 25 parole, dividila.
- **La slide di riepilogo è quella che la gente fotografa e manda.** Le
  condivisioni sono il segnale più forte. Falla leggibile da sola, senza contesto.
- **Il nome dell'account su ogni slide**, piccolo, in un angolo in basso. Gli
  screenshot viaggiano senza di te.
- **Prezzi e orari solo se veri.** Se il carosello è un listino, i prezzi li dà
  l'utente. Se mancano, `{{prezzo}}`, mai una cifra inventata.
- **Testo alternativo almeno sulla copertina.** Lo leggono gli screen reader e
  lo legge Instagram.

## Costruire i file

Instagram vuole 1080x1350 (4:5), JPEG o PNG, fino a 20 elementi. Costruiscilo in
HTML e stampa ogni slide:

```bash
# una <section> per slide, 1080x1350, page-break-after: always
# poi Chrome headless --print-to-pdf, o qualunque HTML-in-immagine già usi
```

Scrivi l'HTML con `width:1080px; height:1350px`, un solo colore d'accento, e
testo mai sotto i 32px, perché si legge su un telefono a un terzo della
dimensione reale. Se il progetto ha una skill di brand o un design system,
usalo e non inventare una palette. Controlla che gli accenti (à, è, ù) escano
bene con il font scelto.

## Output

Prima il testo slide per slide, come elenco numerato che l'utente legge in
dieci secondi e corregge prima che si generi qualunque cosa. Poi la **caption**,
che per un carosello è il Lavoro B di `/ig-caption`: qui la caption lavora,
perché la copertina ha già usato le sue sei parole.

Passa tutti e due da `/ig-human`. Costruisci i file solo dopo che l'utente ha
approvato il testo.

```
CAROSELLO  ·  8 slide

1  COPERTINA  LA SFUMATURA DURA 3 SETTIMANE
              Come farla arrivare a quattro, a casa.
2  POSTA      Dopo 21 giorni i capelli ai lati crescono di circa un centimetro.
              È lì che la sfumatura sparisce.
3             LO SHAMPOO
              Due volte a settimana. Ogni giorno apre il taglio.
...
7  RIEPILOGO  I quattro passaggi, in ordine.
8  RICHIESTA  Salvalo e riguardalo tra due settimane.

Caption: Lavoro B, hook nella riga 1, una richiesta, 3 hashtag.
```

(Esempio di fantasia: i dati tecnici li conferma il barbiere, non li scrive
il modello.)

Non si carica niente. L'utente lo pubblica.
