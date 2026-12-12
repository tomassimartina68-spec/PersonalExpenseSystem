import sqlite3
from datetime import datetime

DB_PATH = "spese.db"

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE categorie (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE
    CHECK(length(trim(nome)) > 0)
);

CREATE TABLE spese (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data TEXT NOT NULL
    CHECK(data GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    importo REAL NOT NULL
    CHECK(importo > 0),
    categoria_id INTEGER NOT NULL,
    descrizione TEXT,
    FOREIGN KEY(categoria_id) REFERENCES categorie(id)
);

CREATE TABLE budget (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mese TEXT NOT NULL
    CHECK(mese GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]'),
    categoria_id INTEGER NOT NULL,
    importo REAL NOT NULL
    CHECK(importo > 0),
    UNIQUE(mese, categoria_id),
    FOREIGN KEY(categoria_id) REFERENCES categorie(id)
);

INSERT INTO categorie (nome) VALUES ('Alimentari');
INSERT INTO categorie (nome) VALUES ('Trasporti');
INSERT INTO categorie (nome) VALUES ('Svago');

INSERT INTO spese (data, importo, categoria_id, descrizione)
VALUES ('2025-01-15', 25.00, 1, 'Pranzo');

INSERT INTO spese (data, importo, categoria_id, descrizione)
VALUES ('2025-01-20', 295.50, 1, 'Spesa supermercato');

INSERT INTO spese (data, importo, categoria_id, descrizione)
VALUES ('2025-01-10', 60.00, 2, 'Abbonamento bus');

INSERT INTO spese (data, importo, categoria_id, descrizione)
VALUES ('2025-01-25', 60.00, 2, 'Benzina');

INSERT INTO spese (data, importo, categoria_id, descrizione)
VALUES ('2025-02-03', 30.00, 3, 'Cinema');

INSERT INTO spese (data, importo, categoria_id, descrizione)
VALUES ('2025-02-12', 80.00, 1, 'Spesa settimanale');

INSERT INTO budget (mese, categoria_id, importo)
VALUES ('2025-01', 1, 300);

INSERT INTO budget (mese, categoria_id, importo)
VALUES ('2025-01', 2, 150);

INSERT INTO budget (mese, categoria_id, importo)
VALUES ('2025-02', 3, 50);

INSERT INTO budget (mese, categoria_id, importo)
VALUES ('2025-02', 1, 200);
"""


def connetti():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    esiste = conn.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type='table'
        AND name='categorie'
        """
    ).fetchone()

    if esiste is None:
        conn.executescript(SCHEMA)
        conn.commit()

    return conn


def trova_categoria(conn, nome):
    risultato = conn.execute(
        "SELECT id FROM categorie WHERE LOWER(nome) = LOWER(?)",
        (nome,)
    ).fetchone()

    return risultato[0] if risultato else None

    

def leggi_importo(testo):
    try:
        return float(testo.replace(",", "."))
    except ValueError:
        return None


# -------------------------
# MODULO 1 - CATEGORIE
# -------------------------

def gestione_categorie(conn):
    nome = input("Nome della categoria: ").strip()

    if nome == "":
        print("Errore: il nome non può essere vuoto.")
        return

    if trova_categoria(conn, nome) is not None:
        print("La categoria esiste già.")
        return

    conn.execute(
        "INSERT INTO categorie(nome) VALUES(?)",
        (nome,)
    )
    conn.commit()

    print("Categoria inserita correttamente.")


# -------------------------
# MODULO 2 - SPESE
# -------------------------

def inserisci_spesa(conn):

    data = input("Data (YYYY-MM-DD): ").strip()

    try:
        datetime.strptime(data, "%Y-%m-%d")
    except ValueError:
        print("Errore: formato data non valido.")
        return

    importo = leggi_importo(input("Importo: "))

    categoria = input("Nome della categoria: ").strip()

    descrizione = input(
        "Descrizione (facoltativa): "
    ).strip()

    if importo is None or importo <= 0:
        print("Errore: l'importo deve essere maggiore di zero.")
        return

    categoria_id = trova_categoria(conn, categoria)

    if categoria_id is None:
        print("Errore: la categoria non esiste.")
        return

    conn.execute(
        """
        INSERT INTO spese
        (data, importo, categoria_id, descrizione)
        VALUES (?, ?, ?, ?)
        """,
        (
            data,
            importo,
            categoria_id,
            descrizione if descrizione else None
        )
    )

    conn.commit()

    print("Spesa inserita correttamente.")


# -------------------------
# MODULO 3 - BUDGET
# -------------------------

def definisci_budget(conn):

    mese = input("Mese (YYYY-MM): ").strip()

    try:
        datetime.strptime(mese, "%Y-%m")
    except ValueError:
        print("Errore: formato mese non valido.")
        return

    categoria = input("Nome della categoria: ").strip()

    importo = leggi_importo(
        input("Importo budget: ")
    )

    if importo is None or importo <= 0:
        print("Errore: il budget deve essere maggiore di zero.")
        return

    categoria_id = trova_categoria(conn, categoria)

    if categoria_id is None:
        print("Errore: la categoria non esiste.")
        return

    conn.execute(
        """
        INSERT INTO budget
        (mese, categoria_id, importo)
        VALUES (?, ?, ?)

        ON CONFLICT(mese, categoria_id)
        DO UPDATE SET importo = excluded.importo
        """,
        (
            mese,
            categoria_id,
            importo
        )
    )

    conn.commit()

    print("Budget mensile salvato correttamente.")


# -------------------------
# REPORT 1
# -------------------------

def report_totale_categoria(conn):

    risultati = conn.execute(
        """
        SELECT c.nome,
               COALESCE(SUM(s.importo), 0)

        FROM categorie c

        LEFT JOIN spese s
            ON s.categoria_id = c.id

        GROUP BY c.id

        ORDER BY c.nome
        """
    ).fetchall()

    print("\nCategoria".ljust(25) + "Totale")

    for nome, totale in risultati:
        print(f"{nome:<25}{totale:.2f}")


# -------------------------
# REPORT 2
# -------------------------

def report_spese_vs_budget(conn):

    risultati = conn.execute(
        """
        SELECT
            b.mese,
            c.nome,
            b.importo,
            COALESCE(SUM(s.importo),0)

        FROM budget b

        JOIN categorie c
            ON c.id = b.categoria_id

        LEFT JOIN spese s
            ON s.categoria_id = b.categoria_id
            AND substr(s.data,1,7)=b.mese

        GROUP BY b.id

        ORDER BY b.mese,c.nome
        """
    ).fetchall()

    if not risultati:
        print("Nessun budget definito.")
        return

    for mese, categoria, budget, speso in risultati:

        stato = (
            "SUPERAMENTO BUDGET"
            if speso > budget
            else "NEI LIMITI"
        )

        print(f"\nMese: {mese}")
        print(f"Categoria: {categoria}")
        print(f"Budget: {budget:.2f}")
        print(f"Speso: {speso:.2f}")
        print(f"Stato: {stato}")


# -------------------------
# REPORT 3
# -------------------------

def report_elenco_spese(conn):

    risultati = conn.execute(
        """
        SELECT
            s.data,
            c.nome,
            s.importo,
            COALESCE(s.descrizione,'')

        FROM spese s

        JOIN categorie c
            ON c.id = s.categoria_id

        ORDER BY s.data
        """
    ).fetchall()

    print(
        f"\n{'Data':<12}"
        f"{'Categoria':<15}"
        f"{'Importo':>10}  "
        f"Descrizione"
    )

    print("-" * 65)

    for data, categoria, importo, descrizione in risultati:
        print(
            f"{data:<12}"
            f"{categoria:<15}"
            f"{importo:>10.2f}  "
            f"{descrizione}"
        )


# -------------------------
# MENU REPORT
# -------------------------

def visualizza_report(conn):

    while True:

        print("\n----- REPORT -----")
        print("1. Totale spese per categoria")
        print("2. Spese mensili vs budget")
        print("3. Elenco completo delle spese")
        print("4. Ritorna al menu principale")

        scelta = input(
            "Inserisci la tua scelta: "
        ).strip()

        match scelta:

            case "1":
                report_totale_categoria(conn)

            case "2":
                report_spese_vs_budget(conn)

            case "3":
                report_elenco_spese(conn)

            case "4":
                break

            case _:
                print("Scelta non valida. Riprovare.")


# -------------------------
# MENU PRINCIPALE
# -------------------------

def main():

    conn = connetti()

    print("Benvenuto nel Sistema Spese Personali!")

    while True:

        print("\n-------------------------")
        print("SISTEMA SPESE PERSONALI")
        print("-------------------------")
        print("1. Gestione Categorie")
        print("2. Inserisci Spesa")
        print("3. Definisci Budget Mensile")
        print("4. Visualizza Report")
        print("5. Esci")
        print("-------------------------")

        scelta = input(
            "Inserisci la tua scelta: "
        ).strip()

        match scelta:

            case "1":
                gestione_categorie(conn)

            case "2":
                inserisci_spesa(conn)

            case "3":
                definisci_budget(conn)

            case "4":
                visualizza_report(conn)

            case "5":
                print("Arrivederci!")
                break

            case _:
                print("Scelta non valida. Riprovare.")

    conn.close()


if __name__ == "__main__":
    main()
