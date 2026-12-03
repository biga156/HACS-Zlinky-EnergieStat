# Plugin Energy Statistics – manuel d'installation et de configuration

> Document vivant : ce fichier doit être mis à jour en continu au fil des itérations de développement.

## 1) Objectif

L'intégration calcule les statistiques d'énergie côté backend Home Assistant, tandis que le tableau de bord n'affiche que les entités de sortie prêtes à l'emploi.

Premier profil de référence : **Linky/Zlinky** (pour EDF et contrats français similaires).

## 2) Prérequis

- Une instance Home Assistant fonctionnelle.
- Des capteurs d'énergie disponibles (généralement Zlinky) exposant :
  - `device_class: energy`
  - `state_class: total_increasing`
  - unité : `Wh` ou `kWh`

## 3) Installation (manuelle)

1. Copiez le dossier [custom_components/energy_stats/](./custom_components/energy_stats/) dans la configuration Home Assistant, sous `custom_components`.
2. Redémarrez Home Assistant.
3. Ouvrez **Settings → Devices & Services → Add Integration**.
4. Recherchez **Energy Statistics**.

## 3.1) Installation via HACS (dépôt personnalisé)

1. Dans HACS, ouvrez **Integrations**.
2. Ouvrez le menu puis choisissez **Custom repositories**.
3. Ajoutez l'URL du dépôt :
   - `https://github.com/biga156/HACS-Zlinky-EnergieStat`
4. Catégorie : **Integration**.
5. Installez **Energy Statistics** depuis HACS, puis redémarrez Home Assistant.

## 4) Configuration via le config flow

Champs d'intégration (recipe-first) :

- **Name** : nom libre (par exemple `Energy Statistics`).
- **Profile** : actuellement `zlinky`.
- **Tariff recipe** : sélectionnez Single rate ou une recette HC/HP (flexible, 2+2, 3+3).\n- **Currency** : devise des capteurs de coût (par défaut : EUR).\n- **Import HC sensors** : liste multi-sélection (menu déroulant) d'entity IDs.
- **Import HP sensors** : liste multi-sélection (menu déroulant) d'entity IDs.
- **Export HC/HP sensors** *(optionnel)* : si vous avez de l'injection réseau.
- **Battery charge/discharge sensors** *(optionnel)* : si une batterie fournit des compteurs cumulés charge/décharge.\n- **Import general price** : requis pour la recette Single rate (prix par kWh).\n- **Import HC price / Import HP price** : requis pour les recettes HC/HP (prix par kWh).\n- **Export HC price / Export HP price** *(optionnel)* : utilisé pour calculer la valeur d'export.

## 5) Exemples de mapping (Zlinky)

### 5.1 HC/HP classique (exemple 4 index)

- Import HC : `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- Import HP : `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`

### 5.2 Contrats de type Tempo / Zen Weekend

L'affectation des index dépend du fournisseur et de la configuration du compteur.  
Modèle recommandé côté plugin :

- **Groupe HC** : tous les index facturés en HC.
- **Groupe HP** : tous les index facturés en HP.

Ainsi, l'agrégation backend reste stable et seul le regroupement des index change.

## 6) Capteurs de sortie (pour dashboards)

Convention de nommage :

- `sensor.energy_stats_<profile>_kwh_daily_hc`
- `sensor.energy_stats_<profile>_kwh_daily_hp`
- `sensor.energy_stats_<profile>_kwh_daily_total`
- `sensor.energy_stats_<profile>_kwh_daily_total_delta_abs`
- `sensor.energy_stats_<profile>_kwh_daily_total_delta_pct`

Même principe pour les périodes `weekly`, `monthly` et `yearly`.

Branches optionnelles :

- export : `..._export_hc|hp|total` + `..._export_total_delta_abs|pct`
- batterie : `..._battery_charge|discharge`

## 7) Référence dashboard

Fichier de référence :
- [Dashboards/Energy+_plugin_reference.yaml](./Dashboards/Energy+_plugin_reference.yaml)

Cette vue montre une structure basée uniquement sur les sorties du plugin :
- histogramme journalier (30 jours)
- histogramme hebdomadaire (25 semaines)
- histogramme mensuel (12 mois)
- bloc de comparaison de périodes

## 8) Gestion d'erreurs et diagnostic

Capteur d'état :
- `sensor.energy_stats_<profile>_status`

États possibles :
- `ok` : aucun problème de qualité de données détecté
- `degraded` : avertissements présents (voir attribut `issues`)

Causes courantes :
- `missing`
- `unavailable`
- `invalid_device_class`
- `invalid_state_class`
- `invalid_unit`
- `counter_reset`

## 9) Notes de fonctionnement

- Le delta en pourcentage n'est calculé que si la valeur de la période précédente est non nulle.
- Les baselines et états de période sont stockés localement ; après réinstallation/suppression de l'entrée, la baseline redémarre.

## 10) Évolutions prévues

- Presets de contrats prédéfinis (par exemple variantes Tempo).
- Reporting plus riche des flux import/export et batterie.
- Profils supplémentaires en conservant le même contrat de sortie.

## 11) Configurations d'exemple concrètes (recettes)

> Important : l'affectation exacte des index dépend toujours de votre compteur et de votre contrat.

### 11.1 Tempo (exemple typique)

- **Import HC sensors** : `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf05`
- **Import HP sensors** : `sensor.zlinky_tic_easf02, sensor.zlinky_tic_easf04, sensor.zlinky_tic_easf06`
- **Export HC sensors** : *(vide)*
- **Export HP sensors** : *(vide)*
- **Battery charge/discharge sensors** : *(vide)*

### 11.2 Zen Weekend (exemple typique)

- **Import HC sensors** : `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- **Import HP sensors** : `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`
- **Export HC sensors** : *(vide)*
- **Export HP sensors** : *(vide)*
- **Battery charge/discharge sensors** : *(vide)*

### 11.3 Exemple complet (import + export + batterie)

- **Import HC sensors** : `sensor.zlinky_tic_easf01, sensor.zlinky_tic_easf02`
- **Import HP sensors** : `sensor.zlinky_tic_easf03, sensor.zlinky_tic_easf04`
- **Export HC sensors** : `sensor.solar_export_hc_total`
- **Export HP sensors** : `sensor.solar_export_hp_total`
- **Battery charge sensors** : `sensor.battery_charge_total`
- **Battery discharge sensors** : `sensor.battery_discharge_total`

Séquence recommandée :
- démarrer avec l'import uniquement,
- ajouter l'export une fois stable,
- puis ajouter la batterie.


