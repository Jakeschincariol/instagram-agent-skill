---
name: ig-human
description: >-
  Toglie da una bozza italiana l'impronta della macchina (trattini lunghi,
  frasi fatte da AI come "è fondamentale" o "in un mondo sempre più
  frenetico", esche tipo "seguimi per altri contenuti", caratteri invisibili)
  e la valuta con un pannello di cinque controlli prima che esca. Usala quando
  un testo deve suonare umano, quando l'utente dice "rendilo più umano",
  "sembra scritto da ChatGPT", "sembra scritto da un'AI", "togli i trattini",
  "ripulisci questo testo", e prima di mostrare all'utente qualunque caption,
  script, commento, risposta o messaggio.
---

# ig-human

In questa cartella ci sono due strumenti e funzionano davvero. Usali. Non
giudicare a occhio. Rispondi sempre in italiano.

```bash
python3 humanize.py bozza.txt --report       # pulisci e mostra cosa è cambiato
python3 detect.py bozza.txt                   # punteggio, cinque controlli
python3 detect.py prima.txt dopo.txt          # dimostra la differenza
```

Tutti e due leggono `slop.json`: 175 parole e frasi fatte da testo generato in
italiano, con la sostituzione in italiano semplice, 18 classi di caratteri
invisibili, 11 sostituzioni tipografiche e 17 strutture. L'ultimo blocco delle
frasi è specifico di Instagram: il lessico che compare solo nelle caption e
nelle voci fuori campo. È fatto per essere modificato: se l'utente usa davvero
una parola che il lessico toglie, toglila dal file.

## Perché su Instagram conta più di quanto sembri

Le caption sono corte e gli script si dicono ad alta voce. Una frase che suona
scritta pesa di più in una caption di 600 caratteri che in un articolo, e una
voce fuori campo che nessuno direbbe così si sente alla prima ripresa. Il
problema non è un detector che segnala il post. Il problema è un cliente che
scorre oltre qualcosa che sembra un volantino, o un barbiere che si inceppa sul
suo stesso script.

## Cosa viene sistemato in automatico

**1. Caratteri invisibili.** Spazi e congiunzioni a larghezza zero, word joiner,
trattini morbidi, BOM, caratteri tag Unicode, separatori invisibili, spazi
indivisibili e stretti. Una tastiera non li produce. Sopravvivono al
copia-incolla, non si vedono in nessun editor, e sono la cosa più meccanica di
un testo generato. `humanize.py` li cancella tutti, anche quelli di formato
Unicode che non hanno un nome nel lessico.

**2. Tipografia.** Trattino lungo in virgola, trattino medio in trattino,
virgolette curve in dritte, puntini in tre punti, pallino in trattino. Quello
che conta è il trattino lungo: diventa una virgola e poi lo script pulisce la
doppia punteggiatura e i punti orfani che restano.

**3. Il lessico.** "è fondamentale", "in un mondo sempre più frenetico", "a 360
gradi", "valore aggiunto", "fare la differenza", "vero e proprio",
"all'avanguardia", "inoltre", "in conclusione", più il blocco Instagram:
"seguimi per altri contenuti", "tagga un amico", "salva questo post", "ciao
ragazzi", "in questo video vi mostro", "non lasciarti sfuggire". Ognuno viene
sostituito con una parola semplice o cancellato, conservando le maiuscole e
senza toccare gli URL. Le esche ("Seguimi per altri contenuti!", "Se ti è
piaciuto, tagga un amico che...") vengono tolte con tutta la frase; "In un
mondo sempre più attento all'immagine, ..." viene tolto fino alla virgola.

## Cosa NON viene sistemato in automatico

Le strutture vengono **segnalate, non riscritte**, perché cambiare la forma di
una frase richiede giudizio:

- "Non solo X, ma anche Y"
- "Non è X, è Y" e "Non si tratta di X. Si tratta di Y"
- "È molto più di un semplice X"
- Terne ("veloce, preciso e professionale.")
- Domande retoriche di una parola: "Il risultato?", "Il segreto?"
- Preamboli video: "Ciao ragazzi, oggi vi mostro..."
- Elenchi puntati con le emoji
- Tre o più parole in maiuscolo di fila
- Muri di hashtag
- Esche riflesse: "seguimi per", "tagga un amico", "metti like"
- Domande-esca: "Che ne pensate?", "E voi?"
- Pressione da volantino: "Non lasciarti sfuggire", "Cosa aspetti?"

Quella lista è il tuo lavoro. Riscrivi a mano ogni riga segnalata, tenendo il
significato, poi rilancia `detect.py`. È questa la parte che porta il punteggio
da REVIEW a PASS, ed è la parte che uno script non può fare.

Attenzione anche agli effetti collaterali: ogni tanto la sostituzione lascia una
frase grammaticalmente giusta ma vuota ("Offrire un'esperienza serve.") o con un
congiuntivo che non torna ("Si sa che la pizza sia..."). Rileggi sempre il
testo pulito prima di mostrarlo.

## I cinque controlli

`detect.py` dà a cinque segnali un punteggio da 0 a 100, più alto è più umano:

| controllo | cosa misura | com'è la macchina |
| --- | --- | --- |
| BURSTINESS | quanto varia la lunghezza delle frasi | tutte le frasi uguali |
| SPECIFICITY | numeri (anche in lettere), €/euro, nomi, giorni e mesi ogni 100 parole | nomi astratti, nessuna cifra |
| SLOP DENSITY | frasi fatte del lessico ogni 100 parole | lessico da volantino |
| FINGERPRINT | caratteri invisibili, trattini lunghi, virgolette curve ogni 1000 caratteri | tipografia perfetta |
| VOICE | elisioni (c'è, l'ho, dell'), prima e seconda persona (pronomi e verbi), intercalari (tipo, cioè, dai, insomma), imperativi informali (scrivimi, fidati), strutture | niente elisioni, "il nostro salone", ribaltamenti studiati |

In italiano le contrazioni non esistono, quindi VOICE non le conta. "Nostro" e
"vostro" non contano come prima persona apposta: "il nostro team, la nostra
passione" è la voce da brochure, non quella di chi parla.

Il verdetto pesa la media al 60% e il **controllo più debole** al 40%, perché
basta un segnale. PASS richiede una media di 70 o più e nessun controllo sotto
55.

## Dillo onestamente

Sono cinque euristiche locali modellate sui segnali che i detector pubblici
misurano. Girano tutte sul computer dell'utente e non si carica niente. **Non**
sono GPTZero, Originality, Copyleaks, Winston o Turnitin, non chiamano quelle
API e non possono promettere quei verdetti. Sistemare quello che misurano tende
a spostare anche quei numeri, perché misurano le stesse cose. Questa è
l'affermazione. Non farne una più grande a nome dell'utente, e non dire mai a un
utente che il suo testo non è rilevabile.

## Ordine delle operazioni

1. `humanize.py bozza.txt -o pulito.txt --report`
2. Leggi le strutture segnalate. Riscrivi tu quelle righe.
3. `detect.py bozza.txt pulito.txt` per mostrare il prima e il dopo.
4. Se il verdetto non è PASS, sistema il controllo più debole indicato
   nell'output e riprova. Due giri sono normali. Cinque vogliono dire che la
   bozza era scritta a formula, e la soluzione è un'altra bozza, non altri giri.
5. Mostra all'utente il testo pulito e il punteggio. Mai il punteggio da solo.

Un esempio vero, dal corpus di prova in `tests/corpus/testi_ai.json` (una
caption da barbiere scritta apposta in stile AI):

```
bozza AI                       16,2 FLAGGED
dopo humanize.py               30,1 FLAGGED   (8 tracce tolte, 2 strutture segnalate)
riscritta a mano               81,2 PASS
```

Lo script da solo fa metà strada. L'altra metà è riscrivere con i dettagli veri:
quanti minuti, che giorno, che prezzo. Se l'utente quei dettagli non li ha dati,
`{{tuo numero}}`, mai un numero inventato.
