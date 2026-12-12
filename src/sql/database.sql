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

INSERT INTO spese (data, importo, categoria_id, descrizione) VALUES ('2025-01-15', 25.00, 1, 'Pranzo');
INSERT INTO spese (data, importo, categoria_id, descrizione) VALUES ('2025-01-20', 295.50, 1, 'Spesa supermercato');
INSERT INTO spese (data, importo, categoria_id, descrizione) VALUES ('2025-01-10', 60.00, 2, 'Abbonamento bus');
INSERT INTO spese (data, importo, categoria_id, descrizione) VALUES ('2025-01-25', 60.00, 2, 'Benzina');
INSERT INTO spese (data, importo, categoria_id, descrizione) VALUES ('2025-02-03', 30.00, 3, 'Cinema');
INSERT INTO spese (data, importo, categoria_id, descrizione) VALUES ('2025-02-12', 80.00, 1, 'Spesa settimanale');

INSERT INTO budget (mese, categoria_id, importo) VALUES ('2025-01', 1, 300);
INSERT INTO budget (mese, categoria_id, importo) VALUES ('2025-01', 2, 150);
INSERT INTO budget (mese, categoria_id, importo) VALUES ('2025-02', 3, 50);
INSERT INTO budget (mese, categoria_id, importo) VALUES ('2025-02', 1, 200);
