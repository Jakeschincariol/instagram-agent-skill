# Instagram agent skill, versione italiana

Tredici skill Claude per gestire l'Instagram di un'attività locale italiana:
barbiere, ristorante, parrucchiere, pizzeria, bar, centro estetico. Gratis, MIT,
nessuna registrazione, nessuna chiave API, niente da collegare.

È l'adattamento italiano di
[instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill)
di Jake Schincariol. Non è una traduzione delle sole istruzioni: i cinque
strumenti Python sono stati rifatti per l'italiano, perché quelli originali
riconoscono solo l'inglese (un buon hook italiano prendeva 50,6 su 100, lo
stesso in inglese 80,8).

Una skill scrive i Reel partendo da 26 formati di hook in italiano parlato e
valuta l'hook prima che tu sprechi una ripresa. Una va a vedere cosa funziona
nella tua nicchia. Una scrive la caption e ti fa vedere cosa mostra il feed
prima del "... altro". Una dà un voto al profilo. Una pianifica la settimana. E
una è l'humanizer, con un lessico italiano: toglie "è fondamentale", "in un
mondo sempre più frenetico", "seguimi per altri contenuti" e i trattini lunghi
da ogni bozza prima che tu la veda.

**Non si pubblica niente finché non dici sì.** Queste skill scrivono. Pubblichi tu.

## Installazione

Incolla questo in Claude:

```
https://github.com/Feeeerro/instagram-agent-skill-it

Installa questa skill, poi controlla che /ig-reel funzioni.
```

Oppure a mano, in Claude Code:

```bash
git clone https://github.com/Feeeerro/instagram-agent-skill-it.git
cp -r instagram-agent-skill-it/skills/ig-* ~/.claude/skills/
```

Oppure come plugin:

```
/plugin marketplace add Feeeerro/instagram-agent-skill-it
/plugin install instagram-agent-it
```

Per un solo progetto invece che per tutti: copia le stesse cartelle in
`.claude/skills/` del progetto. Senza Claude Code? Incolla un singolo `SKILL.md`
all'inizio di una chat e funziona come modalità. Perdi i cinque strumenti
Python, che sono quasi tutto il valore di `/ig-reel` e `/ig-human`, ma il resto
funziona.

Servono solo Python 3 e la sua libreria standard.

Poi dedica dieci minuti a `templates/voice.md`. Copialo in
`~/.claude/instagram/voice.md` e compilalo, oppure manda a Claude tre tuoi reel
e di' "scrivi il mio voice.md da questi". C'è un esempio compilato per un
barbiere in [`templates/voice-esempio-barbiere.md`](templates/voice-esempio-barbiere.md).
Tutte le skill leggono quel file. Tutti i file di lavoro (voice, swipe, piano,
registro) restano in `~/.claude/instagram/`.

## Le tredici

I comandi hanno gli stessi nomi dell'originale. Si attivano anche con frasi in
italiano come quelle tra virgolette.

| comando | cosa fa | si attiva anche con |
| --- | --- | --- |
| `/ig-reel` | Un'idea in un Reel. Tre hook da [26 formati](skills/ig-reel/hooks.json), valutati, poi lo script, il testo a schermo e la scaletta con i tempi. | "fammi un reel su...", "mi serve un hook" |
| `/ig-viral` | Va a vedere cosa funziona nella tua nicchia, lo ordina per multiplo sulla mediana di ogni account, dà il nome al formato, scrive lo swipe file. | "cosa funziona adesso", "cosa pubblicano gli altri barbieri" |
| `/ig-caption` | La caption, controllata. Mostra i 125 caratteri che il feed fa vedere prima del tocco. | "scrivi la caption", "cosa scrivo sotto al post" |
| `/ig-carousel` | Caroselli. La copertina che fa scorrere, il testo delle slide e i file 1080x1350. | "fammi un carosello", "listino in slide" |
| `/ig-story` | Le storie del giorno, quale adesivo fa cosa, e il percorso verso i messaggi che parte da loro. | "cosa metto nelle storie" |
| `/ig-profile` | Voto del profilo su 100 con una [griglia di 12 voci](skills/ig-profile/rubric.json), poi riscrittura in ordine di priorità. | "sistemami il profilo", "scrivimi la bio" |
| `/ig-plan` | La settimana: cosa pubblicare, in che formato, quando, e i 10 account con cui interagire. Tiene conto dei giorni di chiusura. | "piano della settimana", "non so cosa postare" |
| `/ig-human` | L'humanizer. Due script che girano davvero. Vedi sotto. | "rendilo più umano", "sembra scritto da ChatGPT" |
| `/ig-comment` | Commenti sotto i post degli altri. Nove tipi, scelti in base a cos'è il post. Mai "🔥🔥🔥". | "commenta questo", "cosa scrivo sotto" |
| `/ig-reply` | I commenti sotto i tuoi post: li smista in parola chiave / cliente / sostanza / domanda / sostegno / rumore, e risponde in quell'ordine. | "rispondi a questi commenti" |
| `/ig-dm` | La consegna della parola chiave, la risposta a chi chiede il prezzo, il primo messaggio, la proposta di collaborazione e i due follow-up. Due. | "cosa gli mando", "mi ha chiesto il prezzo" |
| `/ig-repurpose` | Un video, un podcast, un'intervista in una settimana di reel e caroselli che stanno in piedi da soli. | "trasformalo in reel" |
| `/ig-audit` | Analisi di quello che hai già pubblicato. Ordina per multiplo di outlier e condivisioni per copertura, non per visualizzazioni. | "leggimi le statistiche", "perché è andato male" |

## I cinque strumenti che girano davvero (più uno)

Nessuna dipendenza, niente rete, niente caricato da nessuna parte. Girano sul
tuo computer, sul tuo testo. Gli output qui sotto sono copiati dagli script.

### Hook

```bash
python3 hookscore.py hook.txt                # classifica le opzioni
python3 beats.py script.txt --target 30      # mettilo a tempo prima di girare
python3 beats.py script.txt --calibra 28     # calcola la tua velocità di lettura
```

```
CLASSIFICA HOOK
==============================================================================
->  84.4 FORTE   Ho perso 600 euro a ottobre per gli appuntamenti saltati.
        più debole: ADDRESS (70)
    81.4 FORTE   Nessun barbiere te lo dice: la sfumatura dura tre settimane.
        più debole: STAKES (70)
    22.2 DEBOLE  Non scorrere se vuoi un taglio perfetto 🔥
        più debole: SPECIFICITY (15)
        bloccante: Apre con "non scorrere". Chiedere attenzione dimostra che non te la sei guadagnata.
        bloccante: Emoji nell'hook. A schermo, a dimensione da hook, c'è spazio per le parole o per un'emoji, non per entrambe.
    13.2 SCARTA  Ciao ragazzi, oggi vi parlo di come curare la barba
        più debole: FRONTLOAD (0)
        bloccante: Saluto o preambolo ("Ciao ragazzi", "Oggi vi parlo di", "In questo video"). Scartalo: parti dalla frase a cui arriveresti al sesto secondo.
```

Cosa cambia rispetto all'originale:

- **Le cinque proprietà leggono l'italiano**: parole di tensione (non, senza,
  mai, perso, sbagliato, invece, colpa), numeri anche in lettere ("trenta",
  "duemila", "vent'anni"), €/euro, giorni e mesi, la seconda persona anche nei
  verbi (hai, devi, lavarti) e non solo nei pronomi.
- **"Ciao ragazzi", "Oggi vi parlo di" e "In questo video" danno SCARTA**: il
  punteggio non supera 25 e l'hook non può essere FORTE.
- **I 26 formati di `hooks.json` sono riscritti per l'italiano parlato.**
  Template, esempio (sempre di un'attività locale), testo a schermo, e una regex
  di riconoscimento costruita su come lo dice un italiano ("mi è costato", "ci
  mettevo… adesso ci metto", "me lo chiedete", "faccio il pizzaiolo da
  vent'anni"), non sul template. Il nome inglese resta in `name_en`.

**`beats.py` conta le sillabe, non le parole.** L'italiano ha parole più lunghe
e i numeri si dicono in lettere: "200" è una parola scritta e quattro sillabe
dette. Il nuovo `sillabe.py` conta le sillabe (dittonghi, iati, ci/gi/gli, qu) e
legge i numeri come si dicono ("9:30" = nove e trenta, "€" = euro).

Come è calibrato il default di **6 sillabe al secondo**:
`tests/calibra_durata.py` prende i 26 esempi inglesi dell'originale e la loro
traduzione fedele, calcola la durata di ogni frase inglese come faceva
l'originale (165 parole al minuto), assume che la stessa frase in italiano duri
uguale, e divide le sillabe italiane per quei secondi. Risultato: **5,97
sillabe al secondo** (2,01 sillabe per parola; per frase da 4,30 a 10,08). Con il
vecchio metodo a parole l'errore medio sull'italiano sarebbe stato del 14%.
È una conversione dell'ipotesi dell'originale, non una misura di voci vere. Per
questo c'è `--calibra`: registrati mentre leggi uno script, cronometra, e usa la
tua velocità con `--sps`.

### La caption

```bash
python3 caption.py caption.txt --keywords "zaini chieti,negozio di zaini"
```

Instagram mostra circa 125 caratteri di caption nel feed e nasconde il resto
dietro un tocco. Quasi tutte le caption che non funzionano si perdono lì. Quindi
la prima cosa che stampa è quella finestra:

```
  COSA SI VEDE NEL FEED
  +------------------------------------------------------+
  | Abbiamo venduto 200 zaini in 3 giorni senza fare     |
  | pubblicità.                                          |
  |                                                      |
  | Vuoi sapere come? Commenta ZAINO e ti mando la lista |
  | in privato                                           |
  +------------------------------------------- ... altro +

  OK      LUNGHEZZA      151 / 2200 caratteri
  OK      PRIMA RIGA     60 caratteri, si vede intera
  OK      HOOK CONCRETO  2 numeri, nomi o giorni nella parte visibile
  OK      HASHTAG        3 hashtag: #zaini #chieti #negozio
  OK      POSIZIONE TAG  gli hashtag sono sotto il taglio
  OK      LINK           nessun link morto nel testo
  OK      UNA RICHIESTA  una call to action: parola chiave in privato (parola chiave: ZAINO)
  OK      EMOJI          0 emoji, 0.0 ogni 100 caratteri
  AVVISO  PAROLE CHIAVE  1/2 presenti, 0 nella parte visibile. Mancano: negozio di zaini
```

Riconosce le call to action italiane (commenta PAROLA, scrivimi in privato,
salva, condividi o tagga, prenota, link in bio, chiama, passa in negozio, segui,
rispondi a una domanda), estrae la parola chiave, e non scambia per una
richiesta frasi come "chi prenota entro domenica paga meno". Le parole chiave le
trova anche con accenti, desinenze o parolette in mezzo: "barbiere chieti"
trova "barbiere a Chieti". Applica il tetto attuale di **cinque hashtag per
post**, in vigore dal 18 dicembre 2025.

### L'humanizer

```bash
python3 humanize.py bozza.txt --report      # pulisci, mostra ogni modifica
python3 detect.py bozza.txt                  # punteggio, cinque controlli
python3 detect.py prima.txt dopo.txt         # dimostra la differenza
```

**Cosa toglie in automatico:**

- **Caratteri invisibili.** Spazi a larghezza zero, word joiner, trattini
  morbidi, BOM, caratteri tag Unicode, spazi indivisibili. La tastiera non li
  produce e sopravvivono al copia-incolla.
- **Tipografia.** Trattino lungo in virgola, virgolette curve in dritte, puntini
  in tre punti, e la punteggiatura orfana che resta.
- **Il lessico.** 175 parole e frasi fatte da testo generato in italiano, con la
  sostituzione in italiano semplice: "è fondamentale", "in un mondo sempre
  più…", "a 360 gradi", "valore aggiunto", "fare la differenza", "vero e
  proprio", "all'avanguardia", "in conclusione", più il blocco Instagram
  ("seguimi per altri contenuti", "tagga un amico", "salva questo post", "ciao
  ragazzi", "in questo video vi mostro", "non lasciarti sfuggire"). Le esche
  vengono tolte con tutta la frase. Sta in
  [`slop.json`](skills/ig-human/slop.json) ed è fatto per essere modificato.

**Cosa segnala invece di correggere (17 strutture):** "non solo X, ma anche Y",
"non è X, è Y", "è molto più di un semplice", "Il risultato?", preamboli video,
elenchi con emoji, terne, "che ne pensate?", muri di hashtag, pressione da
volantino. Cambiare la forma di una frase richiede giudizio.

**Il controllo VOICE è rifatto per l'italiano.** L'originale premiava le
contrazioni inglesi (don't, it's), quindi un testo italiano prendeva sempre poco.
Ora conta elisioni (c'è, l'ho, dell'), prima e seconda persona in pronomi e
verbi, intercalari (tipo, cioè, dai, insomma) e imperativi informali
(scrivimi, fidati). "Nostro/vostro" non conta: "il nostro salone, la nostra
passione" è la voce da brochure. SPECIFICITY conta anche numeri in lettere,
€/euro, giorni e mesi.

Su una caption da barbiere scritta apposta in stile AI (dal corpus di prova):

```
bozza AI              16,2 FLAGGED
dopo humanize.py      30,1 FLAGGED   (8 tracce tolte, 2 strutture segnalate)
riscritta a mano      81,2 PASS
```

### Lo swipe file

```bash
python3 swipe.py raccolti.tsv --out ~/.claude/instagram/swipe.md
```

Le visualizzazioni da sole non sono una prova. `swipe.py` ordina per multiplo
sulla mediana di ogni account, dà il nome al formato di hook con le regex
italiane, e dice cosa separa il terzo migliore dal peggiore. Accetta colonne in
inglese o in italiano (views/visualizzazioni, median/mediana).

```
SWIPE FILE  ·  3 reel  ·  3 account  ·  riferimento: mediana dell'account
==============================================================================
    37.5x  hook  81  #3  Nessuno te lo dice     @a                  41.200
           "Nessun barbiere te lo dice: la sfumatura dura tre settimane"
     6.0x  hook  37  #9  Rubalo                 @c                   9.000
           "Copiati il messaggio che mando a chi salta l'appuntamento"
     1.3x  hook  13  -   non classificato       @b                   1.200
           "Ciao ragazzi, oggi vi mostro il salone"
```

## Risultati dei test

Tutti i numeri di questa sezione escono da `python tests/run_all.py`. I test
usano solo la libreria standard.

| cosa | risultato |
| --- | --- |
| hookscore: AUC hook buoni contro scarsi (20 + 10) | **0,97** |
| stesso corpus, script originale inglese | 0,83 |
| hook scarsi sotto la mediana dei buoni | 10/10 |
| hook di riferimento "Abbiamo venduto 200 zaini in 3 giorni senza fare pubblicità" | 80,8 FORTE (originale: 50,6) |
| formati di hook riconosciuti su 52 varianti parlate diverse dagli esempi | 52/52 (50/52 al primo giro) |
| humanizer: testi AI con punteggio più alto dopo humanize.py | 10/10 |
| humanizer: punteggio medio AI / dopo humanize.py / riscritto a mano | 17,5 / 35,5 / 74,0 |
| humanizer: riscritture a mano con verdetto PASS | 4/10 (le altre REVIEW) |
| caption: richieste e parola chiave esatte su 10 caption | 10/10 (originale: 1/10) |
| controlli totali | 400/400 |

L'AUC si legge come nell'originale: la probabilità che un hook buono preso a
caso prenda più di uno scarso. 0,50 è una moneta, 1,00 è separazione perfetta.

**Come leggere questi numeri, onestamente:**

- **Il corpus l'ho scritto io, insieme agli script.** 20 hook buoni, 10 scarsi,
  10 caption, 10 testi "da AI" con la loro riscrittura a mano: tutti di
  fantasia, nessuno preso da account reali. Misurano quanto le regole
  funzionano sui miei esempi, non su Instagram.
- **0,97 non è confrontabile con lo 0,83 dell'autore originale.** Lui ha usato
  74 hook veri trascritti; i miei hook scarsi sono scarsi in modo evidente. Il
  numero dice che lo script riconosce saluti, frasi vuote e slogan. Non dice
  quale di due hook decenti farà più visualizzazioni: l'autore originale ha
  misurato che su quello il suo script era vicino a una moneta (AUC 0,56), e non
  c'è motivo di pensare che questa versione faccia meglio.
- **Alcune regole sono state corrette dopo aver visto gli errori**: due regex
  dei formati (vent'anni, dal primo gennaio) e due criteri di VOICE (via
  "nostro/vostro" e gli imperativi da volantino come "Prenota ora"). Quei
  risultati sono in parte misurati sugli stessi dati usati per correggere.
- **La velocità di lettura è una conversione, non una misura.** Vedi sopra.

Un test su caption e hook veri dell'attività (pubblicati, con le loro
visualizzazioni) sarebbe la prova che manca.

## Limiti noti

- **humanize.py ogni tanto lascia frasi grammaticali ma vuote** ("Offrire
  un'esperienza serve.") o con un congiuntivo che dopo la sostituzione non torna
  ("Si sa che la pizza sia…"). Rileggi sempre.
- **Non intercetta tutto.** Le terne senza "e" ("un momento di pausa, un rito
  quotidiano, un'occasione di incontro") e aggettivi come "impeccabile" (non si
  sostituiscono senza sbagliare il genere) restano.
- **Il conteggio delle sillabe è approssimato.** Sbaglia gli iati con la i o la
  u accentate non scritte: "mio" lo conta 1 invece di 2, "paura" 2 invece di 3.
- **caption.py conta le richieste dalle parole, non dal senso.** "Prenota dal
  link in bio" sono due richieste per lo script, una per il cliente.
- **Alcuni hook buoni prendono poco.** "Cera o pasta? Le ho usate un mese
  ciascuna." prende 34: niente numeri, niente parole di tensione. Lo script
  premia una forma, non l'intelligenza dell'idea.
- **Le regex dei formati sono italiane.** Gli hook in inglese raccolti con
  `/ig-viral` di solito restano "non classificato".
- **Dialetto e parlato regionale** non sono nel lessico né nei controlli VOICE.
- **Stessi nomi di comando dell'originale.** Se installi sia questa versione
  sia quella inglese, le skill `ig-*` si sovrascrivono: tienine una sola.

## Le regole, che sono la parte onesta

**Queste skill non pubblicano su Instagram.** Esiste un'API di pubblicazione per
gli account professionali, ma richiede un'app sviluppatore Meta, una pagina
collegata, un token a lunga durata e una revisione dell'app: non è una cosa che
una skill può darti. Tutto il resto che si usa per automatizzare pubblicazioni,
commenti, follow o messaggi è automazione del browser o strumenti di terzi, e
entrambi violano i
[Termini d'uso di Instagram](https://help.instagram.com/581066165581870) e fanno
bloccare gli account. Quindi ogni skill finisce allo stesso modo: un blocco
pronto da copiare, e lo pubblichi tu.

L'unica eccezione sono le risposte automatiche alle parole chiave nei messaggi,
che Instagram supporta con i suoi strumenti e i partner approvati, e che partono
solo dopo che qualcuno ha commentato. `/ig-dm` dice dov'è il confine.

**`/ig-viral` legge, non fa scraping.** Dieci account, una dozzina di reel l'uno,
a velocità umana, con te che guidi il tuo browser. Non chiede mai la password e
non entra mai al posto tuo.

**I cinque controlli dell'humanizer sono euristiche locali, non API di
detector.** Non sono GPTZero, Originality, Copyleaks, Winston o Turnitin, non
chiamano quei servizi e non possono promettere quei verdetti. Nessuno può
venderti onestamente un testo "non rilevabile".

**Niente viene inventato.** Nessun numero, cliente, prezzo, orario o risultato
inventato a tuo nome. Se una bozza ha bisogno di un numero che non hai dato,
torna con `{{tuo numero}}` dentro e una segnalazione, ogni volta.

**Persone vere.** Se un reel o una caption mostra o nomina un cliente, le skill
ti ricordano di chiedergli il permesso.

**I numeri della piattaforma invecchiano.** Il tetto degli hashtag è passato da
30 a 5 a dicembre 2025. Se qualcosa qui contraddice quello che fa Instagram
quando leggi, ha ragione Instagram.

## File

```
skills/ig-reel/hooks.json          26 formati di hook in italiano parlato: template, esempio,
                                   testo a schermo, a cosa serve, come si rovina, regex
skills/ig-reel/hookscore.py        il pannello delle cinque proprietà dell'hook
skills/ig-reel/beats.py            dallo script alla scaletta con i tempi, a sillabe
skills/ig-reel/sillabe.py          conteggio delle sillabe italiane (nuovo)
skills/ig-caption/caption.py       anteprima del taglio e controllo della caption
skills/ig-human/slop.json          il lessico: 175 voci, 18 classi invisibili, 17 strutture
skills/ig-human/humanize.py        i tre passaggi di pulizia
skills/ig-human/detect.py          il pannello dei cinque controlli
skills/ig-viral/swipe.py           classifica per outlier e riconoscimento dei formati
skills/ig-profile/rubric.json      il voto del profilo su 100
templates/voice.md                 il tuo profilo di voce. Compilalo per primo.
templates/voice-esempio-barbiere.md  un voice.md compilato, di fantasia
tests/                             corpus italiano e test (python tests/run_all.py)
```

## Crediti

Versione originale di Jake Schincariol, [opusjake.ai](https://opusjake.ai):
[instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill).
Struttura delle skill, regole, metodo di misura e gran parte del testo vengono
da lì. Adattamento italiano per attività locali: questo fork.

## Licenza

MIT, come l'originale. Vedi [LICENSE](LICENSE).
