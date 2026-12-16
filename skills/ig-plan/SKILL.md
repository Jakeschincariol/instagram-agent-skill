---
name: ig-plan
description: >-
  Costruisce la settimana su Instagram: cosa pubblicare, in che formato, quando,
  e con chi interagire. Pensata per attività locali (barbiere, ristorante,
  parrucchiere). Usala quando l'utente dice "piano della settimana", "fammi il
  piano editoriale", "cosa pubblico questa settimana", "calendario dei post",
  "non so cosa postare", o vuole un calendario di pubblicazione e una lista di
  account con cui interagire.
---

# ig-plan

La sala di controllo. Tutto il resto del pacchetto esegue; questa skill decide
cosa eseguire. Lanciala una volta a settimana, sempre lo stesso giorno.
Rispondi sempre in italiano.

## Cosa serve

Se esistono `~/.claude/instagram/voice.md`, `swipe.md` e `log.md`, leggili. Lo
swipe file è la prova, raccolta da `/ig-viral`, di quali formati funzionano
adesso nella nicchia dell'utente, e conta più di qualunque cosa in questo file.
Il registro evita che il piano ripeta un tema delle ultime due settimane.

Se non esistono, chiedi quattro cose e scrivile:

1. Cosa vende l'utente, a chi, e dove (la città o il quartiere).
2. I tre o quattro temi per cui vuole essere conosciuto.
3. Cosa è successo davvero questa settimana: un cliente particolare, un prima e
   dopo, un numero, un errore, una novità in negozio, una discussione. È da qui
   che nascono i post.
4. Dieci account a cui vale la pena farsi vedere, meglio se della stessa città.

E chiedi il **calendario del negozio**: giorni di chiusura, ferie, festività,
promozioni già decise, eventi in città. Un piano che fa uscire un reel su un
lunedì di chiusura, o che ignora il sabato prima di Natale, è un piano sbagliato.

## Cosa pubblicare

Da quattro a cinque post a settimana, almeno tre dei quali Reel. I Reel sono
l'unico formato di Instagram che raggiunge con regolarità chi non segue
l'account. I caroselli lavorano in profondità con chi segue già. Le storie sono
tutti i giorni e si pianificano a parte (`/ig-story`).

Mescola nella settimana, mai due dello stesso tipo di seguito:

| tipo | quanti | a cosa serve | per un'attività locale |
| --- | --- | --- | --- |
| **Prova** | 1 a settimana | una cosa successa, con un numero. Reel. | un prima/dopo, una recensione letta ad alta voce |
| **Insegna** | 1-2 a settimana | una cosa che chi guarda può fare oggi. Reel o carosello. | come mantenere il taglio, come scegliere il vino col piatto |
| **Opinione** | 1 a settimana | una posizione che potrebbe farti perdere follower. Reel. | "la sfumatura alta non sta bene a tutti" |
| **Storia** | 1 ogni due settimane | una scena con un costo. Reel. | il cliente più difficile, il primo giorno di apertura |
| **Offerta** | 1 ogni due settimane | cosa vendi, detto chiaro, senza scusarti. Carosello o storie. | listino, posti liberi, novità, promozione vera |
| **Staff** | quando c'è | chi lavora lì, con un dettaglio vero. Reel. | il nuovo collaboratore, chi fa cosa |

Per ogni slot dai: il tema, l'angolo preciso preso da quello che è successo
questa settimana, il formato, e il numero del formato di hook di
`ig-reel/hooks.json`. Non un argomento, un angolo. "Barba" non è un piano. "Il
cliente che non si radeva da un anno e ci ha messo 40 minuti" è un Reel.

## Quando pubblicare

Quando il pubblico dell'utente è sveglio e non al lavoro. Per un pubblico di
clienti di solito è la sera presto; per le prenotazioni del fine settimana il
giovedì e il venerdì contano di più.

Ma dillo chiaramente: **l'ora conta molto meno dei primi due secondi.**
Instagram continua a mostrare per giorni un Reel che funziona, e ne seppellisce
uno pubblicato all'ora perfetta che non funziona. Se l'utente ottimizza gli
orari prima che i suoi hook funzionino, sta lucidando la cosa sbagliata, e
devi dirglielo.

## Il giro di interazione, che non è facoltativo

20 minuti al giorno, prima di pubblicare, non dopo. Fai una lista di 10:

- **5 copertura** - account con un pubblico che all'utente interessa, dove un
  buon commento si vede: la pagina del quartiere, l'evento in città, il locale
  famoso della zona. Commenta presto, prima che ci siano 200 commenti.
- **3 colleghi** - stessa dimensione, stesso settore, anche di altre città. È
  il gruppo che ricambia.
- **2 clienti possibili** - persone o attività che potrebbero davvero comprare
  o collaborare. Commenta per settimane prima di qualunque messaggio, e mai una
  proposta in un commento.

Passa la lista a `/ig-comment`.

## Output

```
SETTIMANA DAL 15 SETTEMBRE

LUN  chiuso - solo interazione (20 min, lista sotto)
MAR  19:30  REEL       PROVA     #13 Prima e dopo        - la barba di Antonio, 40 minuti
MER  solo storie + interazione
GIO  19:00  CAROSELLO  INSEGNA   caption Lavoro B        - mantenere la sfumatura in 4 passaggi
VEN  19:30  REEL       OPINIONE  #2  Comando negativo    - smetti di lavare i capelli ogni giorno
SAB  -      (negozio pieno: storie dal salone)
DOM  18:00  REEL       STORIA    #21 Inizio a metà frase - il cliente che voleva il taglio "come l'anno scorso"

STORIE  tutti i giorni, da 3 a 5 schermate, giovedì il box domande sui posti del sabato.

INTERAZIONE  (5 copertura / 3 colleghi / 2 clienti possibili)
  ...

Di' "scrivi martedì" e lo preparo.
```

Antonio e gli angoli dell'esempio sono di fantasia: nel piano vero vengono da
quello che l'utente ha raccontato. Se un dettaglio manca, scrivi `{{da chiedere}}`.

Scrivi il piano in `~/.claude/instagram/plan.md` così le altre skill lo possono
leggere. Non si programma né si pubblica niente da nessuna parte. È un piano e
lo esegue l'utente.
