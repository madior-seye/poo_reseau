"""
Module : main.py
Description : Script principal d'orchestration et de démonstration pour la soutenance.
"""

import logging
from models import Site, Routeur, Switch, Firewall, EtatEquipement, ParcException
from persistence import PersistenceManager

def run_demonstration():
    logging.info("=== INITIALISATION DE LA SÉQUENCE DE DÉMONSTRATION L2RI ===")
    
    # 1. Création des sites géographiques (Agrégation)
    site_dakar = Site("Campus Dakar")
    site_thies = Site("Campus Thiès")
    
    # 2. Instanciation des matériels réseaux
    r1 = Routeur("R-Dakar-Core", "10.10.10.254", EtatEquipement.ACTIF)
    sw1 = Switch("SW-Dakar-Access", "10.10.10.2", EtatEquipement.ACTIF)
    fw1 = Firewall("FW-Dakar-Edge", "10.10.10.1", EtatEquipement.EN_PANNE) # Équipement en panne
    
    r2 = Routeur("R-Thies-Core", "192.168.1.1", EtatEquipement.ACTIF)
    sw2 = Switch("SW-Thies-Vlan", "192.168.1.2", EtatEquipement.MAINTENANCE) # Équipement en maintenance
    fw2 = Firewall("FW-Thies-Auth", "192.168.1.3", EtatEquipement.ACTIF)
    
    # Association des équipements aux sites respectifs
    site_dakar.associer_equipement(r1)
    site_dakar.associer_equipement(sw1)
    site_dakar.associer_equipement(fw1)
    
    site_thies.associer_equipement(r2)
    site_thies.associer_equipement(sw2)
    site_thies.associer_equipement(fw2)
    
    # 3. Déclaration et composition des incidents réels
    fw1.enregistrer_incident("Alerte de sécurité : Tentative d'intrusion DDOS détectée sur le port WAN.")
    sw2.enregistrer_incident("Surchauffe matérielle constatée sur le module SFP d'interconnexion.")
    
    # Agrégation globale pour traitements automatisés
    parc_global = [site_dakar, site_thies]
    
    # 4. Affichage du tableau d'état directement dans la console
    print("\n" + "="*50)
    print("📋 RAPPORT DE SYNTHÈSE DU PARC INFORMATIQUE")
    print("="*50)
    for site in parc_global:
        print(f"\n📍 Infrastructure : {site.nom_site}")
        for eq in site.equipements:
            status_ping = "RÉUSSI" if eq.tester_connectivite() else "ÉCHOUÉ"
            print(f"  ▪️  [{eq.__class__.__name__}] {eq.nom} - IP: {eq.ip} | État: {eq.etat.value} | Ping: {status_ping}")
    print("="*50 + "\n")
    
    # 5. SIMULATION ET CAPTURE DU BLOCK D'EXCEPTION EXIGÉE
    try:
        logging.info("Validation du mécanisme d'exception : tentative d'ajout d'une IP corrompue...")
        # L'IP suivante va faire planter la création de l'objet
        Routeur("R-Erreur-Syntaxe", "10.10.PasUneIP.1", EtatEquipement.ACTIF)
    except ParcException as ex:
        logging.error(f"[SUCCÈS CAPTURE] L'application a intercepté l'anomalie de configuration suivante : {ex}")
        
    # 6. SÉCURISATION ET PERSISTANCE DES DONNÉES
    logging.info("Lancement des scripts de sérialisation et d'enregistrement...")
    
    # Écritures fichiers plats
    PersistenceManager.sauvegarder_json(parc_global)
    PersistenceManager.exporter_csv_incidents(parc_global)
    
    # Écritures et requêtes base relationnelle SQL
    PersistenceManager.initialiser_base_sql()
    PersistenceManager.enregistrer_dans_sql(parc_global)
    PersistenceManager.executer_requetes_metier_sql()
    
    logging.info("=== FIN DE LA PRÉSENTATION APPLICATIVE - PRÊT POUR L'EXAMEN ===")

if __name__ == "__main__":
    run_demonstration()