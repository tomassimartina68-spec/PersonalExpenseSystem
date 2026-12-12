# Sistema di Gestione delle Spese Personali e del Budget

Applicazione console in Python con database SQL (SQLite) per registrare spese, organizzarle per categoria, definire budget mensili e visualizzare report.

## Requisiti

- Python 3.10 o superiore (necessario per `match/case`)
- Librerie standard usate: `sqlite3`, `datetime` (nessuna installazione aggiuntiva)

## Esecuzione

Non serve compilare. Dalla cartella principale del repository esegui:

    python src/main.py

(su alcuni sistemi: `python3 src/main.py`)

Al primo avvio il programma crea il database `spese.db` nella cartella corrente, con le tabelle e alcuni dati di esempio. Lo stesso schema SQL è riportato in `sql/database.sql`.

Per ripartire da zero, elimina il file `spese.db` e riavvia il programma.

## Struttura

    PersonalExpenseSystem/
    ├── src/main.py
    ├── sql/database.sql
    ├── demo/demo_video.mp4
    └── README.md

## Funzioni

1. Gestione Categorie
2. Inserisci Spesa
3. Definisci Budget Mensile
4. Visualizza Report (totale per categoria, spese vs budget, elenco spese per data)
5. Esci
