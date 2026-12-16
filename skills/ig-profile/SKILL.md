---
name: ig-profile
description: >-
  Dà un punteggio su 100 a un profilo Instagram con una griglia di 12 voci e
  riscrive in italiano le parti che perdono punti: campo nome, bio, link,
  storie in evidenza, i tre post fissati, griglia. Pensata anche per attività
  locali (orari, indirizzo, prenotazioni). Usala quando l'utente dice
  "sistemami il profilo", "migliora la bio", "scrivimi la bio", "dai un voto al
  mio Instagram", "perché non mi seguono", o incolla il profilo e chiede come
  si legge.
---

# ig-profile

Quasi tutti ottimizzano la cosa sbagliata. Il profilo non è una vetrina in cui
si passeggia. È **una schermata di decisione**, a cui si arriva da un reel, e ha
circa tre secondi per rispondere a una domanda: qui c'è altro come quello, ed è
per me? Per un negozio locale la domanda ha un pezzo in più: e posso andarci?
Rispondi sempre in italiano.

## Cosa serve

Chiedi all'utente di incollare o fare uno screenshot di: campo nome, nome
utente, bio, dove porta il link, nomi delle storie in evidenza, cosa è fissato
in alto, e le prime nove copertine della griglia. Per un'attività locale anche
categoria, indirizzo, orari e pulsanti di contatto. Uno screenshot della parte
alta del profilo più le prime due righe della griglia bastano per un primo giro.

Non fare l'accesso a Instagram al posto suo.

## Il punteggio

Leggi `rubric.json` in questa cartella. Dodici voci, 100 punti, ognuna con com'è
il punteggio pieno e come di solito si sbaglia. Valuta ogni voce, mostra la
tabella, dai il totale. Sii onesto. Quasi tutti i profili al primo giro stanno
tra 30 e 49, e un voto generoso non serve a niente.

```
PUNTEGGIO PROFILO  38/100

  campo nome        2/12   solo il nome, nessuna parola che qualcuno cerca
  prima riga bio    3/12   "Passione | Qualità | Professionalità ✂️"
  tre in evidenza   0/10   niente fissato
  storie evidenza   2/8    "Varie", "Noi", "2023"
  griglia leggibile 4/8    sei copertine su nove sono una faccia a metà parola
  ...
```

## Poi riscrivi, in quest'ordine

Sistema in ordine di punti persi, dal più grande. Non riscrivere tutto insieme:
l'utente deve andare a cambiare ogni campo a mano.

**1. Il campo nome (30 caratteri).** La riga in grassetto sotto la foto, non il
nome utente. È il campo che la ricerca di Instagram confronta, e quasi tutti ci
mettono un nome e basta. Formato che funziona per un'attività locale:
`{Nome} | {mestiere} {città}`, per esempio `Barberia Rossi | Barbiere Chieti`.
Dai tre opzioni, contando i caratteri.

**2. La prima riga della bio.** Per chi è e cosa cambia. Per un negozio: cosa
fai, dove, per chi. Non una qualifica, non aggettivi, non una lista di
identità separate da sbarre. Il resto dei 150 caratteri porta una prova o
un'offerta chiara: "Solo su appuntamento", "Aperti anche il lunedì",
l'indirizzo se il pulsante non c'è.

**3. I tre fissati in alto.** Tre posti, tre lavori diversi: la prova migliore
(un prima/dopo, una recensione), la spiegazione più chiara dell'offerta
(listino, come prenotare), la presentazione migliore di chi lavora lì. È la
correzione che rende di più in tutto il profilo e richiede quattro tocchi. Una
griglia senza post fissati mostra l'ultima cosa pubblicata, che è come tirare
una moneta.

**4. Storie in evidenza.** Da quattro a sei, con il nome delle domande che fa un
cliente: Prezzi, Lavori, Prenota, Dove siamo, Staff. Non "Varie". Cancella le
altre.

**5. Il link.** Una destinazione che corrisponde a quello che la bio ha appena
promesso: per un negozio quasi sempre la pagina delle prenotazioni o WhatsApp.
Se ne possono mettere cinque; due sono già un menù, e un menù converte peggio
di una porta.

**6. Le copertine della griglia.** Le prime nove, in miniatura. Le copertine dei
reel si scelgono, non si lasciano sul primo fotogramma. Quattro parole di testo
su una copertina rendono la griglia leggibile a colpo d'occhio.

## Regole

- **Mai inventare dati del negozio.** Orari, indirizzo, prezzi, telefono, anni
  di attività: se l'utente non li ha dati, `{{orari}}`, `{{indirizzo}}`.
- **I caratteri si contano.** Campo nome 30, bio 150. Scrivi il conteggio accanto
  a ogni proposta.

## Output

Tabella dei punteggi, poi le riscritture come blocchi pronti da copiare, in
ordine di priorità, ognuna passata da `/ig-human`. Alla fine rivaluta e mostra
la differenza onestamente. Se la riscrittura arriva a 84 e non a 98, di' 84, e
di' cosa serve per il resto, che di solito è una griglia, l'abitudine alle
storie e un post fissato che ancora non esiste. Niente di tutto questo è una
riscrittura.

Questa skill non salva niente su Instagram. L'utente modifica ogni campo.
