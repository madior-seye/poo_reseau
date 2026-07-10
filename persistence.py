"""
Module : persistence.py
Description : Gestion des exports de données (JSON / CSV) et des requêtes SQL.
"""

import json
import csv
import sqlite3
from typing import List
from models import Site, Routeur, Switch, Firewall, EtatEquipement

class PersistenceManager:
    
    @staticmethod
    def sauvegarder_json(sites: List[Site], fichier: str = "parc_state.json") -> None:
        """Exporte l'arborescence complète des sites et équipements au format JSON."""
        structure = []
        for site in sites:
            donnees_site = {"nom_site": site.nom_site, "equipements": []}
            for eq in site.equipements:
                donnees_site["equipements"].append({
                    "type": eq.__class__.__name__,
                    "nom": eq.nom,
                    "ip": eq.ip,
                    "etat": eq.etat.value,
                    "incidents": [inc.to_dict() for inc in eq.incidents]
                })
            structure.append(donnees_site)
        
        # Utilisation stricte du gestionnaire de contexte 'with'
        with open(fichier, "w", encoding="utf-8") as f:
            json.dump(structure, f, indent=4, ensure_ascii=False)

    @staticmethod
    def exporter_csv_incidents(sites: List[Site], fichier: str = "incidents.csv") -> None:
        """Génère un rapport d'incidents global au format CSV pour l'administration."""
        with open(fichier, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            # En-tête du fichier CSV
            writer.writerow(["Site", "Nom Équipement", "Panne Signalée", "Date de création", "Statut Ticket"])
            
            for site in sites:
                for eq in site.equipements:
                    for inc in eq.incidents:
                        writer.writerow([site.nom_site, eq.nom, inc.description, inc.date_creation, inc.statut])

    @staticmethod
    def initialiser_base_sql(db_name: str = "parc_informatique.db") -> None:
        """Crée les tables SQLite structurées avec une relation Clé Étrangère."""
        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()
            
            # Table principale : Équipements réseau
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS t_equipements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    ip TEXT NOT NULL,
                    etat TEXT NOT NULL,
                    site TEXT NOT NULL
                )
            """)
            
            # Table dépendante : Interventions techniques liées par clé étrangère
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS t_interventions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    equipement_id INTEGER,
                    description_incident TEXT NOT NULL,
                    FOREIGN KEY(equipement_id) REFERENCES t_equipements(id) ON DELETE CASCADE
                )
            """)
            conn.commit()

    @staticmethod
    def enregistrer_dans_sql(sites: List[Site], db_name: str = "parc_informatique.db") -> None:
        """Vide puis synchronise l'état de la mémoire RAM dans la base SQLite."""
        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM t_interventions")
            cursor.execute("DELETE FROM t_equipements")
            
            for site in sites:
                for eq in site.equipements:
                    cursor.execute(
                        "INSERT INTO t_equipements (nom, ip, etat, site) VALUES (?, ?, ?, ?)",
                        (eq.nom, eq.ip, eq.etat.value, site.nom_site)
                    )
                    id_genere = cursor.lastrowid
                    
                    # Insertion des lignes enfants (Incidents/Interventions)
                    for inc in eq.incidents:
                        cursor.execute(
                            "INSERT INTO t_interventions (equipement_id, description_incident) VALUES (?, ?)",
                            (id_genere, inc.description)
                        )
            conn.commit()

    @staticmethod
    def executer_requetes_metier_sql(db_name: str = "parc_informatique.db") -> None:
        """Exécute les requêtes de filtrage complexes demandées à l'examen."""
        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()
            
            # REQUÊTE MÉTIER 1 : Trouver tous les matériels réseau en panne critique
            print("\n🚨 [SQL] REQUÊTE MÉTIER 1 : ÉQUIPEMENTS EN PANNE CRITIQUE")
            cursor.execute("SELECT site, nom, ip FROM t_equipements WHERE etat = 'EN_PANNE'")
            lignes = cursor.fetchall()
            if not lignes:
                print("Aucun équipement en panne actuellement.")
            for row in lignes:
                print(f" ⚠️  [Site: {row[0]}] -> Appareil: {row[1]} | IP: {row[2]}")

            # REQUÊTE MÉTIER 2 : Jointure relationnelle complète pour l'historique de maintenance
            print("\n📊 [SQL] REQUÊTE MÉTIER 2 : HISTORIQUE DES TICKETS AVEC JOINTURE (JOIN)")
            cursor.execute("""
                SELECT e.site, e.nom, i.description_incident 
                FROM t_interventions i 
                INNER JOIN t_equipements e ON i.equipement_id = e.id
            """)
            lignes_jointure = cursor.fetchall()
            if not lignes_jointure:
                print("Aucun ticket d'incident enregistré en base.")
            for row in lignes_jointure:
                print(f" 🛠️  [{row[0]}] {row[1]} : {row[2]}")