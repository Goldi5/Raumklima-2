# Raumklima – documentation (français)

🇩🇪 [Deutsche Dokumentation](../de/README.md) · 🇬🇧 [English documentation](../en/README.md)

**Version actuelle : 2.0.6b18** – modifications dans le [CHANGELOG](../../CHANGELOG.md) · prévu : [ROADMAP](../../ROADMAP.md)

**Raumklima** transforme chaque thermostat de radiateur (TRV) de Home Assistant en thermostat d’ambiance intelligent : il régule selon une vraie sonde dans la pièce, se met en pause quand une fenêtre est ouverte, vous guide pour aérer, abaisse la température quand personne n’est là – avec protection contre les moisissures – et ne chauffe que quand il fait vraiment froid dehors.

> Raumklima est en **version de test (early release)**. La traduction française est nouvelle – les corrections sont les bienvenues via une [issue](https://github.com/Goldi5/Raumklima-2/issues).


![Raumklima](../images/hero.png)

## Pour qui ?

| | |
|---|---|
| 🌱 **Vous débutez** | Quelques thermostats, Home Assistant qui tourne, et surtout l’envie d’avoir chaud en rentrant – avec une vue d’ensemble claire. Choisir le thermostat, confirmer la sonde, c’est tout ; le tableau de bord se crée tout seul. |
| 🛠️ **Vous aimez bricoler** | Plus de capteurs que de prises, des bêtas installées « juste pour voir » : détecteurs de présence, CO₂, calendriers, automatisations, diagnostics et une page « Pourquoi la pièce chauffe-t-elle (ou pas) ? ». Amusez-vous – et dites-nous ce qui a cassé. |
| 📊 **Vous aimez les chiffres** | Comparaison corrigée de la météo, note A–F, coûts en euros, cuve de fioul, rendement de la pompe à chaleur, rapports PDF. |
| 🏘️ **Plusieurs logements** | Maison, résidence secondaire, l’appartement de votre fille – chacun avec ses habitants, notifications et rapports. |

## Humain + IA

Raumklima est une **œuvre commune** : les idées, les essais dans de vrais logements et les décisions viennent de [Goldi5](https://github.com/Goldi5) ; une grande partie du code, des tests et de la documentation a été écrite avec l’IA **Claude** d’Anthropic. Chaque version passe des tests automatiques – mais c’est un projet de loisir, sans garantie. L’utiliser ou non reste entièrement votre choix. Les questions et les issues reçoivent souvent une réponse rédigée avec l’aide de Claude ou d’une autre IA – non par paresse, mais parce que l’IA connaît tout le code et va plus vite et plus loin que moi. Je relis, je décide et j’assume chaque réponse. 😉

## Pages

| Page | Sujet |
|---|---|
| [Installation et configuration](installation.md) | Marketplace, première pièce, réglages généraux, Matter/Thread |
| [Utilisation](utilisation.md) | Tableau de bord, cartes, rapport, journal, page de réglages |
| [Fonctionnement](fonctionnement.md) | Régulation, décalage, fenêtres, fiabilité, aération, absence, protection anti-moisissure, saison de chauffage |
| [Notifications](notifications.md) | Qui reçoit quoi, heures calmes, heures de sommeil, actions, voix |
| [Commande vocale](commande-vocale.md) | Interroger Assist, connecter un agent IA, limites d'Alexa et cie |
| [Référence](reference.md) | Tous les réglages, entités, déclencheurs d’appareil, événements |
| [Appareils & thermostats](appareils.md) | Ce que chaque appareil sait faire, particularités et limites |
| [FAQ](faq.md) | Questions fréquentes pour débuter |
| [Dépannage](depannage.md) | Problèmes et solutions |
| [Développement](developpement.md) | Tests, construction de la carte, structure du code |

## En bref

- **Régulation selon la sonde de la pièce** au lieu de la sonde du radiateur – décalage (offset) automatique ou compensation de consigne. Nouveau dans 2.0.4b33 en **bêta** : plusieurs capteurs de température par pièce, chacun avec sa propre correction et attribuable à un thermostat (Pièce → Appareils & capteurs).
- **Fenêtre ouverte = pause**, puis reprise avec le réglage précédent ; fenêtre ouverte détectée aussi **sans contact** grâce à la chute de température. Plusieurs radiateurs et autant de contacts de fenêtre que nécessaire par pièce.
- **Particules fines (PM2,5) :** capteur optionnel par pièce – dès 35 µg/m³ Raumklima conseille d’aérer, sous 15 µg/m³ l’air est considéré comme renouvelé.
- **Pièce de surveillance :** une pièce sans thermostat – mesurer, rappeler, rapporter, avec sa propre grande carte ; les consignes ne sont jamais touchées.
- **Apprentissage & pourquoi :** vitesse de montée apprise avec fiabilité, heures de sommeil, profil de présence et un onglet décisions avec justification; page de contrôle « Pourquoi la pièce chauffe-t-elle (ou pas) ? ».
- **Assistant d’aération** : humidité et CO₂, durée d’aération selon la température extérieure, « l’aération assèche-t-elle vraiment ? », alerte « la pièce se refroidit », **aération nocturne** ; compte à rebours sur l’écran verrouillé et **signal lumineux**.
- **Absence** : habitants + zone, abaissement « absence courte » / « absence prolongée », préchauffage selon la distance et l’heure d’arrivée, calendrier (vacances, télétravail), **détecteurs de présence** (mmWave et PIR).
- **Saison de chauffage** selon la moyenne journalière et la prévision météo, côté ensoleillé, nuits de gel.
- **Notifications** par destinataire, heures calmes, heures de sommeil apprises, annonces vocales.
- **Rapports PDF** (semaine, mois, saison) avec note A–F, comparaison avec l’année précédente, conseils d’économie – en téléchargement, en push ou **par e-mail**.
- **Contrôle de santé** : piles, radio, sonde bloquée, « la pièce ne chauffe pas », équilibrage hydraulique; prévision des piles et alerte en cas de trop nombreuses commandes radio.
- **Tableau de bord 2.0** avec « Aujourd’hui » (aperçu, énergie et apprentissage), cartes de pièces, historique, chronologie, rapport, journal des décisions et page de réglages entièrement modifiable – en allemand, anglais ou français selon la langue de Home Assistant. La carte énergie affiche compteur, tarif, autoconsommation PV et coûts sur 7/30/90 jours ; la carte apprentissage affiche vitesse de montée, utilisation, profil d’aération, présence et heures de sommeil. L’ombrage commande les volets sélectionnés au soleil et la nuit – automatique, conseil seulement ou arrêt. Le plancher chauffant reçoit sa propre régulation lente avec départ/retour et alerte de débit. La climatisation peut chauffer lorsque le COP et le prix du gaz sont plus avantageux. Le rapport PDF peut être envoyé avec pièce jointe via l’intégration SMTP de Home Assistant. Le modèle d’apprentissage 2.0 apprend la vitesse de montée, la perte de chaleur et l’apport solaire, et s’arrête plus tôt avant la consigne. La régulation de vanne sans à-coups pilote directement un actionneur `number`. Les climatiseurs refroidissent avec une consigne séparée et une protection anti-cycle. La demande de chaleur agrège toutes les pièces et propose une température de départ. Les tarifs dynamiques et le surplus PV sont affichés. L’historique compare la température réelle et prédite. Le mode démo montre des pièces simulées sans matériel. L’assistant de configuration guide à travers toutes les facettes. La nouvelle page de réglages (**bêta**, à partir de 2.0.4b32) s’active avec « Nouvelle vue (bêta) » en haut des réglages.
- **Accès invité (bêta) :** un lien pour les visiteurs, sans compte Home Assistant. L’invité voit les pièces partagées, chauffe pour une durée choisie et aide en cas de panne ; vous fixez droits, durée et notifications.
- **Piles (bêta) :** les appareils suspects de tous les logements, avec liste d’achats.

## Installation

1. **Marketplace** (anciennement HACS) → ⋮ → **Dépôts personnalisés** → `https://github.com/Goldi5/Raumklima-2`, catégorie **Intégration**.
2. Chercher **Raumklima** dans le Marketplace → **Télécharger**, puis redémarrer Home Assistant.
3. **Paramètres → Appareils et services → Ajouter une intégration → Raumklima** : choisir le thermostat, la sonde de la pièce, les fenêtres et le type de pièce.
4. **Paramètres → Tableaux de bord → + Ajouter un tableau de bord → Raumklima** – le tableau de bord se construit tout seul.

**Avant de commencer**, désactivez sur le thermostat ses propres plannings, sa détection de fenêtre et ses modes « boost » – sinon le thermostat et Raumklima travaillent l’un contre l’autre.

## Quels thermostats ?

Tout thermostat de radiateur qui apparaît comme entité `climate` dans Home Assistant et dont on peut régler la température – Zigbee, Z-Wave, Wi-Fi, Shelly, Matter/Thread ou cloud (Tado, Netatmo). Sans réglage de décalage, Raumklima utilise automatiquement la compensation de consigne. Testé jusqu’ici : Tuya TRV602Z (Zigbee2MQTT). Détails : [Quels thermostats fonctionnent ?](installation.md#quels-thermostats-fonctionnent-)

## Langue

| Partie | Français |
|---|---|
| Assistants de configuration | ✅ |
| Tableau de bord et cartes, explications « ? » | ✅ |
| Rapports PDF | ✅ |
| Notifications push, journal et messages d’erreur | ✅ (selon la langue du système Home Assistant) |
| Documentation détaillée et manuel PDF | ✅ en français, allemand et anglais |

## Aide

- Installation et première pièce : [installation](installation.md) · Questions fréquentes : [FAQ](faq.md) · Problèmes : [dépannage](depannage.md)
- Documentation en d’autres langues : [allemand](../de/README.md) · [anglais](../en/README.md)
- Signaler un bug ou une idée : [issues GitHub](https://github.com/Goldi5/Raumklima-2/issues)
