"""
Module : models.py
Description : Gestion de l'architecture Orientée Objet du parc informatique.
"""

from abc import ABC, abstractmethod
from enum import Enum
from datetime import datetime
from typing import List
import logging

# Configuration de base des logs pour voir ce qui se passe en temps réel
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- 1. EXCEPTIONS PERSONNALISÉES ---
class ParcException(Exception):
    """Exception de base pour tous les problèmes liés au parc informatique."""
    pass

class InvalidIPError(ParcException):
    """Levée lorsque l'adresse IP d'un équipement réseau est mal formatée."""
    pass

class ConfigurationError(ParcException):
    """Levée lors d'une erreur d'application de configuration ou de paramètre vide."""
    pass


# --- 2. ENUMS (Types et États) ---
class TypeEquipement(Enum):
    ROUTEUR = "Routeur"
    SWITCH = "Switch"
    FIREWALL = "Firewall"

class EtatEquipement(Enum):
    ACTIF = "ACTIF"
    INACTIF = "INACTIF"
    EN_PANNE = "EN_PANNE"
    MAINTENANCE = "MAINTENANCE"


# --- 3. COMPOSITION : Classe Incident ---
# Un incident n'existe pas sans un équipement informatique associé.
class Incident:
    """Représente un ticket d'incident ou de panne réseau."""
    def __init__(self, description: str):
        self.description: str = description
        self.date_creation: datetime = datetime.now()
        self.statut: str = "Ouvert"

    def to_dict(self) -> dict:
        """Permet de convertir l'incident en dictionnaire pour l'export JSON."""
        return {
            "description": self.description,
            "date_creation": self.date_creation.isoformat(),
            "statut": self.statut
        }


# --- 4. CLASSE ABSTRAITE (ABC) ---
class EquipementBase(ABC):
    """Classe abstraite imposant le comportement de base de tout matériel réseau."""
    
    def __init__(self, nom: str, ip: str, etat: EtatEquipement):
        # Validation simple de l'adresse IP
        if not ip or "." not in ip or len(ip.split(".")) != 4:
            raise InvalidIPError(f"L'adresse IP '{ip}' fournie pour {nom} est invalide.")
        
        self.nom: str = nom
        self.ip: str = ip
        self.etat: EtatEquipement = etat
        # RÈGLE DE COMPOSITION : La liste d'incidents est gérée en interne
        self.incidents: List[Incident] = []

    @abstractmethod
    def tester_connectivite(self) -> bool:
        """Simule un ping réseau pour tester si l'appareil répond."""
        pass

    @abstractmethod
    def appliquer_configuration(self, commande: str) -> None:
        """Applique une configuration technique spécifique à l'appareil."""
        pass

    def enregistrer_incident(self, description: str) -> None:
        """Crée et affecte directement un incident à cet équipement (Composition)."""
        if not description:
            raise ConfigurationError("La description d'un incident ne peut pas être vide.")
        nouvel_incident = Incident(description)
        self.incidents.append(nouvel_incident)
        logging.warning(f"[ALERTE] Nouvel incident sur {self.nom} : {description}")


# --- 5. CLASSES FILLES CONCRÈTES ---
class Routeur(EquipementBase):
    def tester_connectivite(self) -> bool:
        return self.etat == EtatEquipement.ACTIF

    def appliquer_configuration(self, commande: str) -> None:
        if not commande:
            raise ConfigurationError("Commande de routage vide.")
        logging.info(f"[Routeur {self.nom}] Application des routes statiques : {commande}")


class Switch(EquipementBase):
    def tester_connectivite(self) -> bool:
        return self.etat != EtatEquipement.EN_PANNE

    def appliquer_configuration(self, commande: str) -> None:
        logging.info(f"[Switch {self.nom}] Configuration des VLANs Trunk : {commande}")


class Firewall(EquipementBase):
    def tester_connectivite(self) -> bool:
        return self.etat == EtatEquipement.ACTIF

    def appliquer_configuration(self, commande: str) -> None:
        logging.info(f"[Firewall {self.nom}] Injection des règles de filtrage de sécurité.")


# --- 6. AGRÉGATION : Classe Site ---
# Un Site regroupe des équipements, mais les équipements existent indépendamment du site.
class Site:
    """Représente une infrastructure ou une succursale distante (ex: Campus Dakar)."""
    def __init__(self, nom_site: str):
        self.nom_site: str = nom_site
        # RÈGLE D'AGRÉGATION : Reçoit des objets EquipementBase créés à l'extérieur
        self.equipements: List[EquipementBase] = []

    def associer_equipement(self, equipement: EquipementBase) -> None:
        """Associe un équipement réseau existant à ce site."""
        if equipement not in self.equipements:
            self.equipements.append(equipement)
            logging.info(f"Équipement '{equipement.nom}' affecté avec succès au site '{self.nom_site}'.")