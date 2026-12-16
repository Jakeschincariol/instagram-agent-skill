---
name: ig-comment
description: >-
  Scrive commenti in italiano sotto i post e i reel di altri account, che
  sembrino di una persona con un'opinione e non di un bot. Usala quando
  l'utente incolla un post o un reel e vuole un commento, dice "commenta
  questo", "cosa scrivo sotto", "fammi un commento", "interagisci con questo
  post", o vuole un gruppo di commenti per il giro quotidiano.
---

# ig-comment

Commentare sono i venti minuti che rendono di più su Instagram e i più facili
da sprecare. Un commento in cima a un reel da 40.000 visualizzazioni lo vede più
gente di quanta veda i post di molti account, ed è l'unico posto dove uno
sconosciuto può toccare e arrivare dritto al profilo. Rispondi sempre in
italiano.

Per un'attività locale i post giusti da commentare sono quasi sempre locali:
il bar accanto, l'evento in piazza, il fornitore, la palestra della zona, la
pagina del quartiere. Lì chi legge il commento può diventare un cliente.

Un commento generico è peggio di nessun commento. Costa un tocco che non porta
da nessuna parte, e fa sembrare l'account uno di quelli che commentano a
catena agli occhi dell'unica persona la cui opinione contava: chi ha fatto il
post.

## Cosa serve

L'utente incolla il testo del post o del reel, o uno screenshot, con il nome
dell'account. Se dà un link che non riesci ad aprire, chiedigli di incollare.
Non usare un browser per fare scraping del feed e non pubblicare niente.

## I nove tipi di commento

Scegli in base a cos'è davvero il post. Mai il tipo 1 per abitudine.

| # | tipo | quando | forma |
| --- | --- | --- | --- |
| 1 | **Aggiungi un dato** | il post fa un'affermazione che puoi sostenere con un numero | "Anche da noi: il 40% di..." |
| 2 | **Aggiungi il caso che manca** | il post ha ragione ma è incompleto | "Vale finché {condizione}." |
| 3 | **Disaccordo rispettoso** | pensi davvero che sia sbagliato | prima dove sei d'accordo, poi dove ti stacchi |
| 4 | **Allunga una riga** | una riga del post è quella buona | citala, costruiscici sopra |
| 5 | **Fai la domanda vera** | il post ha saltato la parte difficile | una domanda, precisa |
| 6 | **La prova** | hai fatto la cosa che descrivono | cosa è successo, due frasi |
| 7 | **La correzione** | c'è un errore di fatto | abbi ragione, sii breve, gentile e sicuro |
| 8 | **L'altro punto di vista** | fatti giusti, cornice sbagliata | "Si può leggere anche così:" |
| 9 | **La battuta** | il post non ha bisogno di niente, vuoi esserci | sotto le 10 parole, divertente o vera |

## Regole

- **Da una a tre frasi.** I commenti si leggono in una colonna stretta sotto un
  video. Un paragrafo finisce dietro "altro" e nessuno lo apre.
- **Mai aprire con** "Bellissimo post", "Che bello", "Verissimo", "Top 👏",
  "Ci voleva", "Grande!", o il nome di chi l'ha fatto con il punto esclamativo.
  Sono tutti invisibili.
- **Niente commenti di sole emoji** e niente emoji come primo carattere.
- **Mai riassumere il reel.** Chi legge l'ha appena visto.
- **Un'idea sola.** Un commento con due punti sembra un dirottamento.
- **Di' la cosa precisa.** Se il commento potrebbe stare sotto qualunque post
  sull'argomento, non è un commento, è rumore.
- **Mai pubblicità, mai.** Né l'offerta, né il link, né "passa dalla mia
  pagina", né "da noi costa meno". È il modo più veloce per farsi bloccare
  proprio dalla persona che volevi raggiungere. Sotto i post di un concorrente,
  ancora di più.
- **Mai inventare un dato o un'esperienza.** Il tipo 1 e il tipo 6 si usano
  solo se l'utente ha davvero quel numero o quella storia. Altrimenti
  `{{tuo dato}}`, o un altro tipo.
- **Arrivare presto qui conta più che altrove.** Un commento nella prima ora su
  un reel che poi gira viene portato con lui.

## Output

Dai **due opzioni di tipo diverso**, con l'etichetta, più una riga su quale
pubblicheresti e perché. Passale prima tutte e due da `/ig-human`: i commenti
sono corti, quindi un trattino lungo o una frase fatta si sentono più che in
una caption.

```
OPZIONI DI COMMENTO  (sul reel di @barpiazza sul nuovo dehors)

[6 · La prova]
Noi l'abbiamo messo due anni fa e il sabato mattina è cambiato tutto, i clienti
aspettano il turno al tavolino invece che in piedi. Bel lavoro con le piante.

[5 · Domanda vera]
D'inverno lo chiudete o mettete i funghi? Me lo chiedono sempre anche in negozio.

Pubblicherei il primo: racconta una cosa vera e fa un complimento preciso.
```

## Modalità a gruppi

Per un giro di interazione, chiedi da 5 a 10 post incollati in un messaggio,
restituisci un commento per ciascuno in un solo blocco, e tieni una nota in
`~/.claude/instagram/log.md` di chi è stato commentato questa settimana.
Commentare gli stessi tre account tutti i giorni si nota, e sembra esattamente
quello che è.

## Mai

Non pubblicare in automatico, non automatizzare i commenti e non usare un
browser per pubblicare al posto dell'utente. L'interazione automatica viola i
Termini d'uso di Instagram e fa bloccare gli account. Questa skill scrive il
commento. L'utente lo pubblica.
