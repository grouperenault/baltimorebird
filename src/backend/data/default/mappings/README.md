# Mappings - Signal Name Correspondences

Ce dossier contient les fichiers de mapping entre les noms de variables internes et les signaux sources.

## Format des fichiers

Les mappings sont stockés au format JSON avec l'extension `.json`.

### Structure d'un fichier de mapping

```json
{
  "id": "mapping_default",
  "name": "Default Mapping",
  "description": "Mapping standard pour l'enregistrement de démonstration",
  "created": "2026-01-01T00:00:00Z",
  "modified": "2026-01-01T00:00:00Z",
  "variables": [
    {
      "id": "mapping_1",
      "name": "WheelSpeedFL",
      "description": "Vitesse roue avant gauche",
      "unit": "km/h",
      "aliases": [
        "WheelSpeed_FL",
        "WhlSpd_FL",
        "Wheel_Speed_Front_Left"
      ]
    },
    {
      "id": "mapping_2",
      "name": "EngineTorque",
      "description": "Couple moteur",
      "unit": "Nm",
      "aliases": [
        "Engine_Torque",
        "EngTrq",
        "Torque_Actual"
      ]
    }
  ]
}
```

## Utilisation

Le système de mapping permet de :

1. **Abstraction des noms** - Utiliser des noms internes cohérents dans les scripts
2. **Résolution automatique** - Le système trouve le bon signal dans les données source
3. **Portabilité** - Les scripts fonctionnent avec différentes sources de données

### Exemple de résolution

```python
# Le script utilise le nom interne
signal = resolve_signal("WheelSpeedFL", available_signals)
# Retourne "WheelSpeed_FL" si présent dans available_signals
# Ou "WhlSpd_FL" si c'est celui qui est disponible
```

## API Endpoints

- `GET /api/mappings` - Liste tous les fichiers de mapping
- `GET /api/mappings/{id}` - Récupère un mapping
- `POST /api/mappings` - Crée un nouveau mapping
- `PUT /api/mappings/{id}` - Met à jour un mapping
- `DELETE /api/mappings/{id}` - Supprime un mapping
- `GET /api/mappings/{id}/resolve?signal=X&available=A,B,C` - Résout un signal