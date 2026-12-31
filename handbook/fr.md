---
title: Raumklima
subtitle: Manuel – le chauffage qui anticipe
lang: fr
toc: Sommaire
cover_image: ../docs/images/raeume.png
footer: Raumklima pour Home Assistant · github.com/Goldi5/Raumklima-2
---

# Bienvenue

**Raumklima** transforme chaque thermostat de radiateur en thermostat d’ambiance qui anticipe. Il régule selon une vraie sonde dans la pièce, se met en pause pendant que vous aérez, abaisse la température quand personne n’est là et ne chauffe pas du tout en été.

Ce manuel explique pas à pas comment installer Raumklima et l’utiliser au quotidien. Aucune connaissance technique n’est nécessaire – il suffit d’un Home Assistant en fonctionnement.

:::tip
**En bref :** configurez une fois, ensuite tout fonctionne tout seul. Vous n’intervenez que lorsque vous voulez autre chose.
:::

> Les captures d’écran montrent l’interface en allemand. Les cartes, les messages push et le journal suivent la langue de votre Home Assistant (anglais, allemand ou français).

## Ce que Raumklima fait pour vous

| | |
|---|---|
| 🌡️ **Mesure correctement** | Régule selon une sonde placée au milieu de la pièce plutôt que selon le thermostat juste à côté du radiateur chaud. |
| 🪟 **Fenêtre ouverte = pause** | Quand une fenêtre est ouverte, le chauffage s’arrête. Ensuite, il reprend avec le réglage précédent. |
| 💨 **Aérer avec un plan** | Vous indique quand l’air est humide ou vicié, combien de temps aérer la pièce et quand c’est suffisant. |
| 🏠 **Personne à la maison = économies** | Abaisse la température quand tout le monde est absent et préchauffe avant le retour de quelqu’un. |
| 🧱 **Protection contre les moisissures** | N’abaisse jamais la température au point que les murs deviennent humides. |
| 🍂 **Chauffe seulement quand il fait froid** | Utilise les prévisions météo pour décider si le chauffage est nécessaire. |
| 📱 **Messages utiles** | Envoie des notifications sur votre téléphone – discrètement la nuit. Si vous le souhaitez, avec un compte à rebours d’aération sur l’écran verrouillé. |
| 💡 **Signal lumineux** | Les lumières de la pièce clignotent en bleu quand il est temps d’aérer et en orange quand la fenêtre doit être fermée. |
| 📈 **Rapport** | Montre combien a été chauffé et combien a été économisé. |

## Ce qu’il vous faut

- **Home Assistant** (version 2025.10 ou plus récente) avec le **Marketplace** (anciennement HACS)
- par pièce, un (ou plusieurs) **thermostat de radiateur** qui apparaît dans Home Assistant – qu’il soit Zigbee, Shelly, Matter ou cloud
- par pièce, une **sonde de température** (idéalement avec humidité)
- en option : des **contacts de fenêtre**, une **sonde CO₂**, un **capteur de particules** (PM2,5)
- pour la détection de présence : l’**application Home Assistant** sur vos téléphones

# Installation

## Étape 1 : installer

1. Ouvrez le **Marketplace** dans Home Assistant.
2. Touchez **⋮ → Dépôts personnalisés** en haut à droite.
3. Saisissez `https://github.com/Goldi5/Raumklima-2`, catégorie **Intégration**, puis validez.
4. Recherchez **Raumklima** dans le Marketplace et touchez **Télécharger**.
5. **Redémarrez Home Assistant** (*Paramètres → Système → Redémarrer*).

:::tip
Désactivez d’abord la détection de fenêtre intégrée de votre thermostat (si elle existe) et les anciennes automatisations pour les mêmes thermostats. Sinon, ils travaillent l’un contre l’autre.
:::

## Étape 2 : créer la première pièce

Allez dans **Paramètres → Appareils et services → Ajouter une intégration** et choisissez **Raumklima**.

1. **Choisir le thermostat** – celui qui se trouve sur le radiateur.
2. **Sondes et fenêtres** – Raumklima propose des sondes et des contacts de fenêtre de la même pièce. Vérifiez-les, continuez. Si la pièce possède **plusieurs radiateurs**, choisissez les autres thermostats sous **Autres thermostats de cette pièce**. Autant de contacts de fenêtre que vous voulez, c’est parfait.
3. **La pièce** – choisissez le **type de pièce** (salon, chambre, salle de bain…). Cela règle toutes les valeurs de manière sensée. Vous pouvez laisser les réglages techniques sous *Avancé* tels quels.
4. **Pour toute la maison** (première pièce uniquement) – qui habite ici, quelle zone est votre maison, qui reçoit les messages, d’où viennent les données météo.

Répétez l’opération pour chaque pièce supplémentaire – seule l’étape 4 est ignorée.

## Étape 3 : le tableau de bord

Raumklima est livré avec un tableau de bord prêt à l’emploi. Voici comment l’obtenir :

1. Ouvrez **Paramètres → Tableaux de bord**.
2. Touchez **+ Ajouter un tableau de bord** en bas à droite.
3. Choisissez **Raumklima** dans la liste et touchez **Suivant**.
4. Donnez-lui un nom (par ex. « Chauffage ») et une icône, puis **Créer**.

Le nouveau tableau de bord apparaît dans la **barre latérale** à gauche. Il se construit tout seul, avec les onglets *Pièces*, *Historique*, *Rapport*, *Journal* et *Réglages* – et s’enrichit au fur et à mesure que vous ajoutez des pièces.

:::tip
**Raumklima n’apparaît pas dans la liste ?** Rechargez la page (sur ordinateur **Ctrl + F5**, dans l’application : *Paramètres → Application compagnon → Réinitialiser le cache du frontend*). Les cartes sont chargées au démarrage de Home Assistant.
:::

### Les cartes dans votre propre tableau de bord

Vous préférez ajouter les cartes Raumklima à votre tableau de bord existant ? Voici comment faire :

1. Ouvrez votre tableau de bord et touchez le **crayon** (modifier) en haut à droite.
2. Touchez **+ Ajouter une carte**.
3. Saisissez **Raumklima** dans le champ de recherche.
4. Choisissez une carte et touchez **Enregistrer**.

| Carte | Affiche |
|---|---|
| **Raumklima – Vue d’ensemble** | toutes les pièces, la température extérieure, qui est à la maison |
| **Raumklima – Pièce** | une pièce avec sa température, ses commandes et son aération (choisissez la pièce dans l’éditeur) |
| **Raumklima – Historique** | la température, l’humidité ou la chronologie de toutes les pièces |
| **Raumklima – Rapport de chauffage** | semaine et mois, économies, santé |
| **Raumklima – Journal** | ce qui s’est passé, quand et pourquoi |
| **Raumklima – Réglages** | tous les réglages – de préférence sur une page dédiée en pleine largeur |

## Les 10 premières minutes

Après l’installation, prenez un moment pour ces points. Vous trouverez tout dans le tableau de bord sous **Réglages**, dans *Pour tout le logement*.

:::check
- **Sélectionnez les habitants** – qui habite ici ?
- **Choisissez la zone** – quelle zone est votre maison ?
- **Ajoutez des destinataires** – qui reçoit les messages ? Vérifiez avec **Tester**.
- **Choisissez une source météo** – par ex. `weather.forecast_home`.
- **Vérifiez les températures souhaitées** – par pièce dans son onglet.
:::

# Au quotidien

## Lire la carte de pièce

![Cartes de pièce](../docs/images/raeume.png)

- L’**arc** montre la température actuelle, le **point** la température souhaitée.
- **− / +** règle la température souhaitée par demi-degré, **⏻** éteint et rallume la pièce.
- Quand une fenêtre est ouverte, **« Fenêtre ouverte depuis 14:32 · 12 min »** apparaît sous le nom. Dans la vue d’ensemble en haut, vous voyez la durée à côté de l’icône de fenêtre de chaque pièce.
- En haut à droite s’affiche ce que fait la pièce :

| Affiché | Signification |
|---|---|
| **Chauffage** | La pièce est plus froide que souhaité et est en train de chauffer. |
| **Température atteinte** | Tout va bien, il fait assez chaud. |
| **En pause – fenêtre ouverte** | Une fenêtre est ouverte, le chauffage attend. |
| **Aération nocturne – fenêtre ouverte** | Quelqu’un dort avec la fenêtre ouverte. |
| **Abaissement – personne à la maison** | Tout le monde est absent, on économise l’énergie. |
| **Chauffage en pause** | Il fait assez doux dehors. |
| **Éteint** | Vous avez éteint la pièce. |
| **Sonde en panne** | La sonde ne transmet plus – le thermostat continue de réguler tout seul. |
| **Thermostat injoignable** | Problème de radio ou de pile. |
| **Surveillance** | Pièce sans thermostat – elle mesure et rappelle seulement. |
| **Thermostat 16,5° (décalage −1,3°)** | L'appareil reçoit une consigne abaissée du décalage ; votre cible s'applique toujours à la pièce. |

## Aération

Quand l’air devient trop humide (ou, avec une sonde CO₂, vicié), vous recevez **« veuillez aérer la pièce »**. Quand vous ouvrez la fenêtre, la carte affiche un **compte à rebours** avec la durée d’aération recommandée – seulement quelques minutes en hiver.

- **« Air renouvelé »** – vous pouvez fermer.
- **« Durée d’aération atteinte »** – veuillez fermer.
- **« La pièce se refroidit »** – fermez vraiment maintenant.

Les messages ont des boutons : **Terminé**, **Me rappeler dans 15 min** et **Pas aujourd’hui**.

:::tip
Aérer n’aide que lorsque l’air extérieur est plus sec. Raumklima calcule cela et ne vous demande pas d’aérer par temps humide.
:::

### Déshumidificateur

Un déshumidificateur peut être commandé directement – prise/interrupteur, ventilateur ou appareil natif. Raumklima l’allume au seuil d’humidité et l’éteint 5 % en dessous. Fenêtre ouverte, il reste éteint. Pendant son fonctionnement, la protection anti-moisissure renonce au coup de chauffage ; après trois heures sans amélioration, le chauffage protège à nouveau.

### Particules fines (PM2,5)

Si une pièce a un capteur de particules, il apparaît comme une tuile à part. Dès **35 µg/m³** Raumklima
vous demande d’aérer, sous **15 µg/m³** l’air est considéré comme renouvelé. Contrairement à l’humidité,
il n’y a pas de délai : les particules augmentent immédiatement en cuisinant, avec des bougies ou de la fumée.

### Pièce sans chauffage (surveillance)

Certaines pièces n’ont pas de thermostat – couloir, débarras, atelier. Créez-les en **« Surveillance »**
au lieu de « Pièce » : Raumklima mesure la température, l’humidité, le CO₂ et les particules, rappelle
d’aérer et rapporte – mais ne touche **jamais** à une consigne. Dans le tableau de bord, ces pièces
reçoivent leur propre grande carte avec les mêmes mesures, sans plus/moins, ni boost, ni consigne.

## Compte à rebours d’aération sur l’écran verrouillé

Avec l’application Home Assistant, vous voyez aussi le compte à rebours sur l’**écran verrouillé** – sur iPhone sous forme de Live Activity (également dans la Dynamic Island), sur Android dans le volet de notifications. Pas besoin de déverrouiller votre téléphone.

Comment l’activer :

1. Tableau de bord → **Réglages → Notifications → Qui reçoit quoi**.
2. Touchez **📱 Compte à rebours d’aération sur l’écran verrouillé** pour votre téléphone.
3. La prochaine fois que vous aérez une pièce, confirmez la notification d’écran verrouillé sur l’iPhone.

| Couleur | Signification |
|---|---|
| 🔵 Bleu, minuterie en cours | fenêtre ouverte, continuez d’aérer encore ce temps |
| 🟢 Vert | air renouvelé – vous pouvez fermer |
| 🟠 Orange | durée d’aération atteinte – veuillez fermer |
| 🔴 Rouge | la pièce se refroidit – fermez maintenant |

Quand la fenêtre est fermée, l’affichage disparaît de lui-même.

:::tip
**Prérequis :** iPhone avec iOS 17.2 ou plus récent et Home Assistant 2026.7 ou plus récent. Le téléphone doit pouvoir joindre Home Assistant lorsque vous êtes dehors. Si l’affichage reste bloqué : dans les réglages de l’iPhone, sous *Home Assistant → Live Activities*, désactivez puis réactivez-le.
:::

## Signal lumineux : les lumières le montrent

Tout le monde n’a pas son téléphone à la main. C’est pourquoi les lumières de la pièce peuvent vous prévenir : elles **clignotent trois fois** dans une couleur, puis reprennent leur état précédent.

Comment le configurer :

1. Tableau de bord → **Réglages** → l’onglet de la pièce (par ex. *Salle de bain*).
2. Section **Signal lumineux** → choisissez une lumière dans la liste → **Ajouter une lumière**. Plusieurs lumières fonctionnent aussi.
3. Sous **Clignoter sur**, touchez le moment où elle doit clignoter.
4. Essayez avec **Tester** – les lumières clignotent en bleu.

| Couleur | Quand | dès le départ |
|---|---|---|
| 🔵 Bleu | Veuillez aérer la pièce | activé |
| 🟠 Orange | Veuillez fermer / la pièce se refroidit | activé |
| 🟢 Vert | Air renouvelé | désactivé |
| 🔴 Rouge | Problème avec le chauffage | désactivé |

:::tip
Rien ne clignote pendant les heures calmes la nuit, pendant le sommeil avec la fenêtre ouverte, ou quand personne n’est à la maison. Les lumières sans couleur clignotent simplement en pleine intensité.
:::

## Détecteurs de présence : qui est dans la pièce ?

Avec les détecteurs de présence, Raumklima sait non seulement si quelqu’un est à la maison, mais aussi **dans quelle pièce**. Il en existe deux sortes :

| Quoi | **mmWave** (radar) | **PIR** (détecteur de mouvement) |
|---|---|---|
| détecte | aussi les personnes assises immobiles ou endormies | uniquement le mouvement |
| la pièce est considérée vide | après 3 minutes | seulement après 20 minutes |
| compte pour « quelqu’un est à la maison » | oui | non (les animaux !) – réglable |

**Le mmWave est bien plus fiable.** Le PIR fonctionne aussi, mais Raumklima est plus prudent avec lui.

Comment le configurer :

1. Tableau de bord → **Réglages** → l’onglet de la pièce.
2. Section **Détecteurs de présence** → choisissez un détecteur dans la liste (mmWave ou PIR est indiqué à côté) → **Ajouter un détecteur**.
3. **Abaisser une pièce vide :** *Automatique* rend le salon, la cuisine et les pièces rarement utilisées 1,5 °C plus froids après 30 minutes sans personne – uniquement avec du mmWave. Avec **Oui**, cela s’applique aussi aux autres pièces ou au PIR.

La carte de pièce affiche alors **« Quelqu’un dans la pièce »** ou **« Pièce vide depuis 25 min »**. Quand quelqu’un entre, elle chauffe immédiatement à nouveau jusqu’à la température souhaitée.

### Plus chaud tant que quelqu’un est dans la pièce

Exemple bureau : personne → 18,5 °C, quelqu’un au bureau → 21 °C.

1. Réglez la **température souhaitée** (Pièce → Température) sur la valeur pour la pièce **vide**, p. ex. 18,5 °C.
2. Pièce → **Présence → Détecteurs de présence :** ajoutez le capteur, puis sous **En présence** touchez **Activer** et choisissez la température, p. ex. 21 °C.
3. **… si occupé depuis :** quelqu’un doit être dans la pièce aussi longtemps (5 min par défaut, 0–30). Un simple passage ne compte pas.
4. **… retour après :** sans occupation pendant ce temps, la température d’avant s’applique de nouveau (5 min par défaut). Une sortie plus courte ne change rien.

Seuls les **capteurs mmWave** comptent – un détecteur de mouvement voit aussi le chat. Sous *Autres réglages*, « … aussi détecteurs de mouvement » peut être activé ; réglez alors « retour après » plutôt sur 20 min. Avec la température de présence, *Abaisser une pièce vide → Automatique* n’abaisse pas en plus – la température souhaitée est déjà la valeur pour la pièce vide. En haut du groupe s’affiche ce qui s’applique : « quelqu’un là depuis 3 min – 21 °C dès 5 min » ou « chauffe à 21 °C ».

:::tip
Un détecteur dans le salon empêche aussi Raumklima de penser à tort que « tout le monde est absent » – par ex. quand un téléphone est éteint ou qu’un visiteur est seul à la maison. Pendant les vacances, les détecteurs ne comptent pas, pour que le chat ne mette pas fin à vos vacances.
:::

**Préchauffer selon les horaires appris :** Raumklima retient quand la pièce est occupée. Si elle l’était à la même heure 3 des 4 derniers mêmes jours de semaine (p. ex. lun.–ven. dès 08:00), elle préchauffe à la température de présence – aussi tôt que la pièce en a besoin selon le temps de chauffe appris. Si personne ne vient dans les 30 minutes, la valeur d’avant s’applique de nouveau. Ce qui a été appris s’affiche sous l’interrupteur. Les anciennes habitudes sont oubliées après quatre semaines.

**Lampes comme présence :** sous *Autres réglages*, des lampes peuvent être ajoutées – une lampe de bureau allumée signifie alors « quelqu’un est dans la pièce ». Utile dans les pièces sans capteur mmWave. Les lampes ne comptent que pour la pièce, jamais pour « quelqu’un à la maison ».

## Pourquoi le thermostat affiche un autre chiffre

L'appareil affiche parfois une autre consigne que la carte – par exemple **cible 18,0 °C**, sur le
thermostat **16,5 °C**. C'est voulu : le thermostat mesure au radiateur, la sonde de pièce ailleurs.
S'il lit 1,3 K de trop, il chaufferait jusqu'à 19,3 °C dans la pièce.

Raumklima **apprend ce décalage** et l'applique à la consigne. La carte affiche alors
**« Thermostat 16,5° (décalage −1,3°) »** – votre cible reste 18,0 °C. La valeur est enregistrée et
rafraîchie toutes les 10 minutes pour atteindre aussi les appareils qui remontent rarement.

## Quelle version est installée ?

Sous la ligne des pièces, la version s'affiche en petit, p. ex. **« Raumklima 0.45.2 »**. Utile quand
une modification ne semble pas arriver : vérifiez d'abord que la carte a bien chargé la nouvelle version.

## Planning : quelle température et quand

Comme dans d’autres intégrations de chauffage : séjour 8–20 h à 20 °C, salle de bain 6–16 h à 22 °C, plus frais entre les deux.

1. *Pièce → Planning → « Ajouter une plage horaire »* : touche les jours, choisis de–à, règle la température de cette plage avec −/+.
2. Juste en dessous, **« En dehors des plages »** : **Absence courte** ou **Absent longtemps** abaisse entre les plages, **Sécurité** ne garde que le hors-gel. Avec **température souhaitée**, la pièce continue simplement de chauffer normalement – on remarque alors à peine le planning. C’est pourquoi Raumklima passe tout seul sur « Absence courte » à la première plage d’une pièce.
3. La carte de pièce montre sous les boutons ce qui s’applique : « Planning : 20 °C jusqu’à 20:00 · ensuite 17 °C » ou « 22 °C dès 06:00 · d’ici là 17 °C ».

Si tu es signalé absent, l’abaissement d’absence passe avant le planning. Si deux plages se chevauchent, celle du bas l’emporte. Au lieu de plages propres, un assistant de planning Home Assistant et un sélecteur de plan fonctionnent aussi (voir plus haut).

## Quand tout le monde est absent

Raumklima le remarque via vos téléphones dès que plus personne n’est à la maison :

| Situation | Ce qui se passe |
|---|---|
| Tout le monde absent depuis 30 minutes | abaissement à environ 18 °C |
| Absence de plus de 24 heures | abaissement à environ 16 °C |
| Quelqu’un est en route vers la maison | préchauffage à temps (dès 10 km) |
| Quelqu’un rentre | retour à la température souhaitée |

L’abaissement ne dépasse jamais le planning en cours. Lorsqu’une personne affectée à une pièce approche, cette pièce est également préchauffée. Une plage `00:00–00:00` compte comme la journée entière. Au lieu de ses propres plages, une pièce peut suivre un **assistant de planification** Home Assistant (*Pièce → Planning → Autres réglages*) : « activé » signifie plage active, `temperature: 21` dans le champ de données d’un bloc fixe la température. Sous *Concerne les personnes*, on peut aussi choisir des interrupteurs comme un interrupteur invité. Pour alterner entre programmes (travail, libre, malade), choisir un **sélecteur de programme** sous *Personnes et présence* et définir par pièce ce qui s’applique dans chaque programme. Pour moins de mouvements de vanne, choisir **Hystérésis (ouvert/fermé)** sous *Thermostat et sonde → Calibrage* : la vanne s’ouvre ou se ferme alors entièrement.

Si vous rentrez plus tôt et qu’il fait trop frais : montez simplement la température – l’abaissement est alors suspendu pendant 3 heures.

## Vacances et visiteurs

- **Vacances :** l’interrupteur *Vacances* dans les réglages – ou un événement de calendrier avec « vacances » dans le titre. Les vacances ne comptent que depuis le calendrier choisi, et le mot doit être un mot entier ou une fin de mot. Se termine automatiquement à votre retour.
- **Vacances scolaires :** un calendrier séparé avec des événements sur toute la journée et « Plus tard le matin ». Si un événement est actif aujourd’hui, les plages commençant avant 12:00 commencent plus tard du nombre de minutes réglé (60 min par défaut). Les horaires enregistrés restent inchangés.
- **Visiteurs :** l’interrupteur *Invités* – dans ce cas, il n’y a pas d’abaissement même lorsque tous les habitants sont sortis.

## Accès invité : un lien pour les visiteurs

Pour des voisins, la famille ou des hôtes de vacances qui ne doivent pas recevoir de compte dans Home Assistant. Sous
*Réglages → Personnes et présence → Accès invité*, saisissez un nom et une date de fin, puis touchez **Créer le lien**.
Raumklima indique d’abord à quoi vous donnez accès. Après confirmation, transmettez le lien ou le QR code.

Touchez un invité pour voir trois onglets : **Accès** avec les droits et la validité, **Notifications** avec ce qui arrive sur votre téléphone, et **Historique** avec messages, appareils et visites.

### Ce que l’invité voit et peut faire

- Sous **Pièces**, vous choisissez celles que l’invité peut voir et régler. Si toutes sont choisies, celles ajoutées plus tard en font partie. Vous pouvez modifier ce choix à tout moment ; le lien reste le même.
- Vous décidez de l’étendue de ce que voit l’invité. **Peu** montre la température et les fenêtres ouvertes, **moyen** ajoute l’humidité, le déshumidificateur, la température extérieure et si le chauffage fonctionne, **tout** ajoute la consigne, le mode réduit et le prochain chauffage. Une coche verte indique que la température est correcte. Avec *tout*, on voit facilement si le logement est vide.
- Avec **consultation seule**, l’invité ne peut rien modifier. Vous pouvez changer de mode à tout moment, le lien envoyé reste le même.
- Vous choisissez le titre de la page invité pour chaque lien. S’il est vide, le nom du logement s’affiche.
- Sous **Note sur la page invité**, laissez un mot à l’invité, par exemple où sont les piles. **Valable à partir du** et **Valable jusqu'au** peuvent être modifiés plus tard ; le lien reste le même.

### Chauffer, préchauffer, déshumidifier

- Le chauffage ne démarre que s’il le souhaite. Pour un simple passage, il n’a rien à toucher.
- Pour chauffer, il choisit **2 heures**, **jusqu’à ce soir** ou **jusqu’à demain**. Pendant ce temps, la température souhaitée s’applique, même si les vacances sont activées. Il peut régler chaque pièce entre 16 et 23 °C.
- Pour une seule pièce, il y touche **+** ou **−**. Cela dure 2 heures après le dernier appui ; les autres pièces restent inchangées.
- **Préchauffage :** si l’invité arrive aujourd’hui ou demain, il annonce son arrivée et la durée. Raumklima chauffe à temps. Sans temps de chauffe appris, il commence 90 minutes avant.
- Quand une pièce chauffe, l’invité lit vers quelle heure elle sera **chaude**, dès que Raumklima connaît le temps de chauffe. Dans la dernière demi-heure, il peut prolonger de **2 heures**. Si Raumklima conseille d’**aérer**, sa page l’affiche aussi.
- Si une pièce a un déshumidificateur, l’invité peut l’y allumer et l’éteindre. Cela dure 2 heures, puis l’humidité reprend la main.
- Avec **Arrêter le chauffage**, ou à la fin choisie, votre régulation normale reprend. Vos propres valeurs restent inchangées.
- Si vous réglez vous-même une pièce entre-temps, votre valeur s’applique.
- **Je suis là, sans chauffer** convient aux courtes visites : le chauffage reste tel quel et vous recevez un message indiquant que l’invité est dans le logement, au plus toutes les douze heures et indépendamment de *Signale*. Raumklima ne le sait que parce qu’il l’a touché ; ouvrir la page ne suffit pas.

### En cas de panne

- Avec **Afficher les problèmes**, vous demandez de l’aide à l’invité, par exemple si un capteur ne répond plus ou si une pile est vide. Quand il touche **Fait**, vous recevez un message. Les réglages indiquent si cela a aidé. Si tout va bien, la page invité indique que les appareils fonctionnent. Si un appareil ne répond plus, la pièce l’indique aussitôt ; après cinq minutes, la page demande à l’invité d’aller voir.
- Si l’invité ne peut pas régler un problème, il touche **Pas possible** et écrit ce qui manque. Vous le recevez sur votre téléphone. Si un appareil fonctionne à nouveau après **Fait**, il le lit sur sa page.
- Sous **Où sont les appareils ?**, décrivez pour chaque pièce où se trouvent capteurs et contacts et quelle pile il faut. L’invité le lit dès qu’un appareil y tombe en panne.
- Sous **Où sont les appareils ?**, ajoutez une **photo** par pièce. L’invité ne la voit qu’en cas de panne. Raumklima supprime le lieu et les données de l’appareil photo.

### Notifications et messages

- **Signale** définit quand vous recevez un message : chauffage lancé, chauffage arrêté, déshumidificateur ou page ouverte. Sous **À**, vous choisissez qui le reçoit, sinon tous ceux qui reçoivent les alertes Santé. Ce qui se passe en une minute et demie arrive en un seul message.
- **Résumé** sous *Signale* envoie après le chauffage un message avec la durée, les fenêtres ouvertes et ce que l’invité a fait. Il remplace « Chauffage arrêté ».
- **Fenêtre ouverte après la visite** sous *Signale* envoie un message si une fenêtre est encore ouverte une heure après la visite ou le chauffage.
- Avec **Écrire un message**, il vous joint sur votre téléphone, cinq fois par heure au plus. Les derniers messages figurent aussi chez l’invité dans les réglages.
- Vous **répondez** aux messages directement chez l’invité. Il ne reçoit pas de notification mais le lit en ouvrant sa page.

### Départ et prolongation

- **Je pars maintenant** arrête le chauffage et montre les fenêtres ouvertes. Les pièces sans contact de fenêtre sont citées pour que l’invité vérifie lui-même.
- La **liste de départ** s’écrit une fois par logement et s’active pour chaque invité. Il coche les points sous *Je pars maintenant* ; après 24 heures, la liste est de nouveau vide.
- Si le lien expire dans les sept jours, l’invité peut **demander plus de temps**. Vous recevez un message et une notification dans Home Assistant et répondez avec *+ 7 jours*, *+ 30 jours* ou *Non*, directement dans le message ou chez l’invité.

### Page, historique et appareils

- Une courte visite guidée démarre à la première ouverture. Le point d’interrogation permet de la relancer et de tout relire.
- L’invité peut ajouter la page à l’**écran d’accueil** ; le point d’interrogation explique comment. Sur iPhone, elle compte comme un appareil distinct (« iPhone, écran d’accueil »).
- Au niveau *tout*, une courbe des dernières 24 heures s’affiche par pièce.
- **Enregistrer les appareils** montre quels appareils ont ouvert le lien, par exemple « iPhone, Safari », combien de fois et quand pour la dernière fois. Avec **Nouvel appareil** sous *Signale*, vous recevez un message dès qu’un autre s’ajoute. Vous savez ainsi si le lien a été transmis. Un autre navigateur sur le même téléphone compte comme un nouvel appareil. Avec **Enregistrer les accès**, chaque entrée de l’historique indique aussi l’appareil. L’enregistrement commence à l’activation.
- **Voir comme l’invité** vous montre la page exactement comme chez lui. Cela ne compte pas comme une visite et ne déclenche rien.

:::tip
**Afficher le lien** montre à nouveau le lien et le code QR à tout moment. **Nouveau lien** le remplace ; l’ancien ne fonctionne alors plus. Le lien est pour cela enregistré dans Home Assistant, donc aussi dans vos sauvegardes.
**Bloquer** ferme l’accès immédiatement ; avec **Réautoriser**, le même lien fonctionne de nouveau. **Supprimer** retire l’invité définitivement. Touchez d’abord son nom pour voir ces boutons. Pour que le lien fonctionne à distance, Home Assistant a besoin d’une adresse
externe sécurisée. Raumklima détecte seul Nabu Casa. Sinon, saisissez votre adresse https sous
*Adresse des liens*. Si votre adresse Nabu Casa ne doit pas figurer dans le lien, saisissez-y votre propre domaine
qui pointe vers votre Home Assistant.
:::

Toute personne qui a le lien peut l’utiliser. Il ne donne accès à aucun autre appareil de Home Assistant. Un accès est valable
au plus 92 jours, puis il est supprimé avec le nom. L’ouverture de la page n’est enregistrée que si vous activez
**Enregistrer les accès** pour cet invité. Vous voyez alors les 30 derniers jours, et l’invité en est informé sur sa page. En cas de location, informez
vos hôtes et révoquez le lien après leur départ. Il n’est pas prévu pour des locataires permanents.

### Acheter des piles

*Réglages → Système et diagnostic → Piles* montre, pour tous les logements, quels appareils sont faibles, bientôt vides, muets
ou décrochent sans cesse. Indiquez une fois le type par appareil, par exemple « 2× AAA ». **À acheter** liste alors ce qu’il faut.

## Pause de chauffage au printemps et en automne

Quand la moyenne journalière extérieure est douce (par défaut : au-dessus de 15 °C), le chauffage se met en pause. Encore froid ? **Chauffer aujourd’hui** – cela s’applique pendant 24 heures.

## Rapport et journal

![Rapport de chauffage](../docs/images/bericht.png)

L’onglet **Rapport** montre, pour cette semaine ou ce mois, combien de temps le chauffage a fonctionné, combien l’abaissement a permis d’économiser et si le confort était bon. Le dimanche, un court résumé arrive sur votre téléphone.

### Le rapport en PDF

Chaque semaine, chaque mois et à la fin de la saison de chauffage, un **rapport PDF** (plusieurs pages) est créé. Il contient entre autres :

- une **note de A à F** pour votre climat intérieur – avec historique,
- la comparaison avec la période précédente et l’**année précédente**,
- chaque pièce avec une petite **courbe de tendance**, un **classement** et **jours de semaine vs week-end**,
- un **feu tricolore de l’humidité**, le CO₂ et un **résumé d’aération**,
- une **carte de chaleur** indiquant quand il chauffe,
- les **niveaux de pile**, les pannes et des **conseils d’économie** chiffrés,
- **énergie et coûts :** source, compteur, tarif, consommation, coûts, rendement PV, chaleur produite et – pour le fioul – niveau du réservoir et rappel de commande.

La page 1 est le résumé **« En un coup d’œil »** en phrases complètes avec les trois meilleurs conseils ; l’e-mail reprend ce résumé dans son texte, le rapport complet est joint en PDF. La page énergie montre coûts et prévision, chauffage et eau chaude, barres journalières, **coût par pièce**, rendement de la PAC, prix payé et part du PV et de la batterie.

Si vous saisissez vos **frais de chauffage par an** sous *Réglages → Chauffage et énergie → Rapports → Autres réglages*, le rapport convertit approximativement les économies en **euros**.

- **Téléchargement :** tout en bas de l’onglet **Rapport** sous *Rapports PDF* – touchez **Télécharger**. Les boutons *Semaine*, *Mois* et *Saison de chauffage* vous donnent immédiatement un rapport jusqu’à aujourd’hui.
- **Sur votre téléphone :** le message push contient un bouton **Ouvrir le PDF**.
- **Par e-mail :** *Réglages → Chauffage et énergie → Rapports → PDF par e-mail* → touchez **Configurer l’e-mail** juste en dessous, choisissez votre fournisseur (par ex. Gmail), saisissez l’utilisateur, le mot de passe et les destinataires, testez-les avec **Vérifier la connexion**, puis touchez **Enregistrer et envoyer un e-mail de test**. Gmail, iCloud et Outlook nécessitent un mot de passe d’application.

### Énergie et tarifs

Sous *Réglages → Chauffage et énergie → Énergie et tarifs*, quatre étapes guident la configuration – chacune avec un **guide** dépliable, chaque ligne avec un **?**. Raumklima ne fait que calculer : il ne pilote ni la pompe à chaleur ni la chaudière.

1. **Comment chauffez-vous ?** Pompe à chaleur, gaz, fioul, chauffage urbain ou électrique direct. Seuls les champs utiles s’affichent.
2. **Que mesure-t-on ?** Toujours des compteurs totaux croissants. Pour une PAC, l’électricité *et* – si disponible – la chaleur produite : le **rendement est alors mesuré**. L’**eau chaude** peut avoir son propre compteur et compte dans les coûts, affichée à part. Avec **consommation de la maison** et **soutirage réseau**, Raumklima calcule chaque heure la part venant du PV et de la batterie – gratuite. Si ton compteur mesure chauffage *et* eau chaude ensemble (p. ex. un gestionnaire d’énergie comme Heartbeat qui mesure la PAC chaque heure), règle **« Le compteur mesure : chauffage + eau chaude »** – le compteur d’eau chaude ne fait alors que répartir. Avec un prix dynamique, toujours prendre le compteur le plus fin. Le calcul commence au premier relevé du compteur – un compteur neuf ne compte pas d’abonnement pour des mois sans données.
3. **Combien coûte le kWh ?** Une **source de prix** (idéalement le capteur de votre fournisseur) et des **réserves** (p. ex. EPEX Spot) qui prennent le relais. Avec un tarif dynamique, chaque heure compte à son propre prix. Si le capteur ne donne que le prix de bourse, passer en HT et saisir frais de réseau et taxes – ils changent chaque 1er janvier.
4. **Comparaison avec la climatisation :** seulement le COP ; le prix de l’électricité vient de l’étape 3.

L’onglet *Énergie* montre en haut les chiffres clés – coûts (chiffre annuel par degrés-jours ou les 12 derniers mois du compteur), consommation, chaleur produite, rendement (mesuré et selon la PAC), prix moyen payé et électricité du PV et de la batterie. Dessous : **où va l’argent**, **consommation par jour** (par mois à partir de 60 jours) avec axes kWh et °C – touche une barre pour le jour, **prix de l’électricité aujourd’hui et demain** avec les trois heures les moins chères, **quand la PAC tourne** (jour × heure avec prix moyen), la **courbe de chauffe** de ta maison, **combien coûte 1 kWh de chaleur** comparé au gaz, au fioul ou à une PAC, **PV et batterie** – avec les capteurs « chargée »/« déchargée », l’électricité chargée la nuit sur le réseau compte au prix de charge – l’**électricité de toute la maison** (soutirage × prix horaire plus abonnement, moins le tarif de rachat s’il est renseigné) et le **coût par pièce** avec heures de vanne. Déjà configuré le **tableau de bord énergie de Home Assistant** ? Les réglages énergie montrent ce qui y a été trouvé et **Reprendre** remplit les champs vides. Sans compteur de maison, Raumklima calcule la consommation à partir du soutirage, du PV, de l’injection et de la batterie. Chaque **?** ouvre une courte explication. Les blocs n’apparaissent que si les données existent. La carte d’apprentissage se trouve maintenant dans l’onglet *Historique et apprentissage*.

### Fioul et réservoir

Sous *Réglages → Chauffage et énergie*, choisissez **Fioul** comme source. Un compteur de fioul en litres est converti via son contenu énergétique (10 kWh/L par défaut), le prix se saisit par litre. Un **capteur de niveau du réservoir** affiche facultativement la quantité restante ; Raumklima estime la consommation et les jours restants à partir du niveau qui baisse, ignore les remplissages et rappelle de commander lorsque la quantité restante configurée ou 14 jours de réserve sont atteints. Les petites variations du niveau ne comptent pas comme consommation : c’est la différence nette entre deux remplissages qui est utilisée. Sous « Dernier hiver », saisissez les litres et les jours ; le prix du fioul est noté avec sa date dans l’historique des prix. Vous pouvez aussi choisir une entité de prix du marché en €/L ; la carte affiche le prix actuel, la comparaison sur 30 jours et l’écart avec votre prix.

:::tip
Le rapport suit la langue de Home Assistant : allemand, français, anglais pour toute autre langue. Les messages push, le journal et les notifications font de même.
:::

L’onglet **Journal** liste chaque décision avec sa raison – pratique quand vous vous demandez « pourquoi fait-il si froid maintenant ? »

# Réglages

Vous trouverez tous les réglages dans le tableau de bord sous l’onglet **Réglages**. Les longues listes de choix disposent d’un champ de recherche juste au-dessus. Vous ne savez pas à quoi sert un réglage ? Touchez le **« ? »** à côté pour ouvrir une explication. Les modifications sont enregistrées après une courte pause et prennent effet immédiatement.

:::tip
Vous hésitez ? Gardez les valeurs par défaut. Elles suivent les recommandations des associations de consommateurs allemandes et de l’Agence fédérale de l’environnement allemande.
:::

![Réglages](../docs/images/einstellungen.png)


## Structure des réglages

Vos pièces se trouvent à gauche, suivies des thèmes **Pour tout le logement**. Sur téléphone, cette liste
s'affiche en premier : touchez une pièce ou un thème pour l'ouvrir, la flèche en haut à gauche ramène à la
liste. Le champ de recherche trouve chaque réglage par mot-clé.

| Pour tout le logement | Contenu |
|---|---|
| **Logement** | nom, type de bâtiment, source météo, apprentissage |
| **Personnes et présence** | habitants, zone, vacances, invités, accès invité, télétravail, nuit et heures calmes |
| **Chauffage et énergie** | saison de chauffe, seuil de chauffe, compteurs, tarifs, rapports |
| **Notifications** | destinataires, conseils d'aération, alerte tempête |
| **Apparence** | tuiles, ordre, taille, couleurs, noms courts |
| **Système et diagnostic** | santé du chauffage, outils |

| Dans une pièce | Contenu |
|---|---|
| **Température** | souhaitée, absence courte ou longue et hors-gel sur une seule échelle |
| **Planning** | la semaine en barres : touchez-en une et modifiez-la à côté |
| **Fenêtres & aération**, **Présence** | contacts, pauses, humidité, détecteurs |
| **Sources de chaleur**, **Appareils & capteurs** | cheminée ou climatisation, thermostats, capteurs et corrections |
| **Messages**, moisissure et apprentissage | notifications, niveau de protection, valeurs apprises |

Le menu **⋮** en haut à droite contient ce dont on a moins souvent besoin : copier la pièce, appliquer à toutes les
pièces, réinitialiser, autotest, diagnostic, sauvegarder et restaurer.

:::tip
Jusqu'à la version 2.0.3, la page était différente. Si vous préférez l'ancienne : **⋮ → Ancienne vue**. Pour revenir :
**⋮ → Nouvelle vue**. Seuls les administrateurs peuvent changer de vue ; le choix vaut pour le logement sur tous les appareils.
:::

## Ordre, taille et couleur

Sous *Apparence* vous décidez de l'affichage des pièces dans la vue d'ensemble :

- **Tuiles côte à côte** : automatique ou 1 à 6 ; moins si la place manque
- **Nom court** : pour les tuiles de la vue d'ensemble, par exemple « Chbre » ; *Afficher les noms courts* choisit s'il apparaît seulement si la place manque, toujours ou jamais
- **Ordre** avec ▲▼ – la première carte est en haut
- **Taille** : grande carte, tuile ou masquée
- **Couleur** : huit teintes, visibles comme liseré sur l'en-tête de la carte
- **Batterie dans les cartes** : seulement si faible ou toujours, affiche la batterie la plus faible de la pièce

Les changements s'appliquent immédiatement sur toutes les cartes du même logement.

## Apprentissage et pourquoi

Raumklima ne se contente pas de commander, il retient aussi ce qui se passe réellement chez vous.
Vous le trouvez sous *Réglages → Pièce → Apprentissage* et pour le logement sous *Logement → Apprentissage*.

| Valeur | Signification |
|---|---|
| **Vitesse de montée** | rapidité de chauffe d'une pièce (°C par heure), mesurée sur de vraies montées |
| **Préchauffage pour 2 K** | combien de minutes avant une plage horaire il faut démarrer pour être à l'heure |
| **Fiabilité** | *encore incertain* (moins de 3 mesures), *utilisable* (3–5), *fiable* (6 et plus) |
| **S'applique actuellement** | la décision active en ce moment – et en dessous **les dernières décisions avec leur justification** |

Les justifications viennent du journal des décisions, également visible dans l'onglet *Journal*.
Exemple : « Abaissé car personne n'est à la maison depuis 40 minutes. »

### Profil de présence

Toutes les 15 minutes, la centrale note si **quelqu'un** est à la maison – jamais qui. Sur quatre
semaines, cela donne un graphique en barres pour les jours de semaine et le week-end, avec une phrase du
type « généralement quelqu'un à la maison de 17:15 à 08:00 ». C'est la base des propositions d'abaissement
et de préchauffage.

### Heures de sommeil

À partir de l'aération nocturne et des signaux lumineux, Raumklima apprend l'heure de coucher et de lever
habituelles (jours de semaine et week-end séparément, à partir de quatre nuits). Il en déduit les heures
calmes : 30 minutes avant le coucher jusqu'à 30 minutes après le lever – jamais plus court que réglé.

### Les sous-onglets de l'apprentissage

L'espace d'apprentissage est divisé en onglets – selon que vous êtes dans une pièce ou dans *Logement* :

| Onglet | Où | Contenu |
|---|---|---|
| **Aperçu** | pièce | vitesse de montée, préchauffage pour 2 K, fiabilité, décision en cours |
| **Sommeil & présence** | logement | heures de coucher et de lever apprises, profil de présence, suggestion |
| **Décisions** | les deux | historique avec heure, décision et justification – filtrable par période et domaine |
| **Comment ça calcule** | les deux | d'où viennent les valeurs et quelles sont leurs limites |

Dans l'onglet **Décisions**, choisissez la période (aujourd'hui, 7 ou 14 jours) et le domaine
(chauffage, aération, présence, santé). Trois indicateurs en haut, l'historique en dessous. Toucher une
ligne déploie la justification complète avec les valeurs mesurées. Dans *Logement*, un sélecteur de pièce s'ajoute.

### Pourquoi la pièce chauffe-t-elle (ou pas) ?

Premier onglet sous *Pièce → Apprentissage*. En haut le résultat (« Chauffe à 21,0 °C », « Ne chauffe pas – fenêtre ouverte »), en dessous
- les **conditions** avec ✓/! : saison de chauffage, thermostat allumé, fenêtre, thermostat joignable, commandes confirmées, capteur de pièce, vanne,
- **chaque règle** dans son ordre : celle qui *fixe la consigne*, celles qui *s’appliqueraient mais sont prioritaires plus bas* (p. ex. programme sous boost) et celles qui *ne s’appliquent pas*.

La page ne fait que lire et ne change rien. *Vérifier à nouveau* récupère l’état actuel.

### Pile et radio

Sous *Pièce → Chauffage → Appareils*, chaque pile indique combien de temps elle devrait encore tenir – estimé d’après les dernières semaines (à partir de 7 jours de données), avec les commandes radio par jour. Sous 30 jours, le contrôle de santé signale « Pile bientôt vide ». Si un thermostat émet anormalement souvent (plus de 150 commandes par jour), c’est indiqué aussi.

## Toutes les pièces en un coup d'œil

La vue d'ensemble affiche chaque logement en tuiles : nom de la pièce, type, la consigne en grand, en
dessous l'abaissement et la température à partir de laquelle aérer est conseillé. De petites icônes
indiquent si la logique de fenêtre est active, si des notifications sont envoyées et si une limite
d'humidité est définie. Touchez pour ouvrir la pièce.

## Saisir des heures et des dates

Les heures ouvrent un sélecteur à deux roues – heures et quarts d'heure – à faire défiler ; les minutes
s'arrêtent par pas de 15 minutes. Dans le champ en dessous, vous pouvez aussi saisir l'heure directement.

Les champs de date (par exemple la saison de chauffe) ouvrent un calendrier. Seuls le jour et le mois
sont enregistrés – l'année n'a pas d'importance.

# Commande vocale

<!-- include: ../docs/fr/commande-vocale.md -->

## Nouveau en 1.1

- **Tableau de bord :** « Pièces » est la première vue ; l’énergie a son propre onglet, l’apprentissage est dans « Historique et apprentissage ».
- **Ombrage :** les volets bougent au soleil et la nuit – automatique, conseil seulement ou arrêt. Si une fenêtre ou porte de la pièce est ouverte, rien ne se ferme. Fermé pour le soleil, il ne rouvre que 1 K (dehors 2 K) sous les seuils.
- **Plancher chauffant :** régulation propre, lente, avec départ/retour et alerte de débit.
- **Modèle d’apprentissage 2.0 :** apprend la vitesse de montée, la perte de chaleur et l’apport solaire ; s’arrête plus tôt avant la consigne.
- **Commande directe de vanne :** pour les thermostats avec actionneur `number`, p. ex. SONOFF TRVZB.
- **Climatisation :** refroidit et chauffe avec des consignes séparées et une protection anti-cycle ; source la moins chère selon COP/prix du gaz. Si le compteur mesure le gaz ou le réseau de chaleur, saisir le prix de l’électricité sous *Énergie & tarifs* – sinon pas de comparaison.
- **Demande de chaleur :** le capteur `sensor.raumklima_allgemein_warmeanforderung` agrège toutes les pièces.
- **Tarifs dynamiques/PV :** source de prix avec réserves, coûts heure par heure, PV et batterie via consommation et soutirage.
- **Commande manuelle :** bouton « Reprendre le programme » ou « Reprendre la température souhaitée » sur la carte de pièce.

# Questions fréquentes

<!-- include: ../docs/fr/faq.md -->

# Glossaire

| Terme | Explication |
|---|---|
| **Thermostat (TRV)** | Le régulateur directement sur le radiateur. |
| **Sonde** | Un petit appareil qui mesure la température (et souvent l’humidité) dans la pièce. |
| **Décalage (Abgleich)** | Correction entre la sonde de pièce et le thermostat. Raumklima l'apprend et l'applique à la consigne pour que la pièce atteigne vraiment la cible. |
| **Particules fines (PM2,5)** | Poussières fines en µg/m³. Dès 35, aérer est utile. |
| **Zone** | Une zone sur la carte dans Home Assistant, par ex. votre maison. |
| **Abaissement** | Abaisser légèrement la température pour économiser l’énergie. |
| **Limite de chauffage** | Au-dessus de cette température extérieure (moyenne journalière), le bâtiment n’a pas besoin de chauffage. |
| **Point de rosée** | À cette température, l’humidité se transforme en eau – par ex. sur les murs froids. |
| **Degrés-jours de chauffage** | Une mesure de la froideur qu’il a fait dehors. |
| **Heures calmes** | Période pendant laquelle les messages arrivent en silence. |
| **Marketplace** (anciennement HACS) | Le « magasin d’applications » pour les extensions dans Home Assistant. |

# Obtenir de l’aide

- **Manuel détaillé :** github.com/Goldi5/Raumklima-2 → Documentation
- **Signaler un bug ou proposer une idée :** github.com/Goldi5/Raumklima-2/issues
- **Fichier de diagnostic pour un rapport :** **⋮ → Diagnostic** dans les réglages ou
  *Réglages → Appareils et services → Raumklima → Pièce → ⋮ → Télécharger le diagnostic*

## En cas de problème : le diagnostic

**Diagnostic** dans le menu **⋮** des réglages télécharge un seul fichier contenant tout ce
qu'il faut pour trouver la panne : les versions, vos réglages, les valeurs de chaque pièce, les données
brutes des appareils concernés avec leurs attributs, les dernières décisions avec leur motif et les
dernières lignes de journal de l'intégration. Le même contenu se trouve sous *Réglages → Appareils →
Raumklima → Télécharger le diagnostic*. Les identifiants, mots de passe et coordonnées sont masqués –
le fichier peut être joint tel quel à un ticket. Il couvre les dernières 24 heures (changements de présence : 72 heures) et contient un court historique des personnes – seulement « à la maison » ou « absent », sans lieux – et des thermostats. Il est le plus utile s’il est téléchargé peu après le problème ; les lignes de journal survivent aussi à un redémarrage.
