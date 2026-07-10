# Contributions au projet
## Membres du groupe
- Madior SEYE — @madior-seye

## Répartition du travail
| Membre | Modules / classes développés | Contribution estimée |
|--------|-------------------------------|----------------------|
| Madior SEYE | models.py, main.py, persistence | 100% |

## Répartition par phase
| Phase | Responsable principal |
|-----------------------------------|------------------------|
| Conception (diagramme de classes) | Madior SEYE |
| Implémentation POO | Madior SEYE |
| Persistance fichiers (JSON/CSV) | Madior SEYE |
| Persistance SQL | Madior SEYE |
| Tests / gestion des exceptions | Madior SEYE |
| README / documentation | Madior SEYE |

## Difficultés rencontrées et résolution
1. **Validation stricte des configurations réseau** : Résolu par la création d'exceptions personnalisées pour intercepter les adresses IP invalides lors de l'instanciation des équipements.
2. **Intégrité des données relationnelles** : Résolu par la mise en place de clés étrangères SQL avec l'option `ON DELETE CASCADE` pour l'historique des incidents.