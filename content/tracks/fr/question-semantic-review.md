# Revue sémantique des questions FR

## Portée et méthode

Les 268 questions des quatre banques ont été incluses : compréhension écrite 83,
grammaire 100, vocabulaire 75 et production écrite 10. Le script
practice/scan_question_semantics.py compare les mots normalisés et les paires de mots
contigus dans un domaine (seuil 0,40) et entre domaines (seuil 0,35). Pour la
compréhension, il compare la dernière ligne qui porte la question plutôt que le
texte source répété; pour le vocabulaire, il compare la cible citée. Ces seuils
servent seulement à faire remonter des paires. Ils ne prouvent ni doublon ni
existence exhaustive des recouvrements sémantiques.

Résultat : huit paires candidates dans le même domaine et cinq entre domaines,
toutes relues avec stem, réponses et explications. Cinq paires du même domaine sont
des faux positifs ou des tâches distinctes; deux sont des exercices de contraste
avec une réponse ou une opération différente; une paire d’écriture reprend très
probablement la même tâche communicative. Les cinq paires entre domaines sont
distinctes malgré le vocabulaire ou le format partagé. Aucun YAML n’a été modifié
pendant cette revue.

## Décisions de revue

| Questions | ID | Décision | Motif |
|---|---|---|---|
| Compréhension 6 / 29 | `s_2ce11600f6bde4db` / `s_b5a98ff5d827ad7f` | Garder, faux positif | L’annonce d’appartement et les horaires/tarifs du musée portent des faits différents; la similarité vient de la consigne « quelles informations sont vraies ? ». |
| Compréhension 55 / 64 | `s_2656469918c1103d` / `s_9bfd62a9c1f819da` | Garder, compétences distinctes | La 55 calcule des frais fixes et vérifie la capacité; la 64 calcule une ligne variable par personne présente. |
| Compréhension 55 / 66 | `s_2656469918c1103d` / `s_e3dddb9ae45d1c4b` | Garder comme contraste, surveiller | La 55 calcule et sélectionne une offre faisable; la 66 reconnaît qu’aucune offre ne respecte les deux contraintes et formule une recommandation honnête. Même contexte de projet, mais décisions opposées et opération cognitive distincte. |
| Vocabulaire 5 / 11 | `s_ea9ddc45ab281f75` / `s_3a147b923f6937fd` | Garder, faux positif | L’une repère les membres de la famille; l’autre les boissons. Même format multi, catégories disjointes. |
| Grammaire 4 / 12 | `s_0c2deb61e571ed8d` / `s_fc50655753ed2538` | Garder, contraste grammatical | La 4 teste la portée de `jamais` (« ne… jamais »); la 12 teste l’article `de` après `ne… pas`. L’exemple est proche, mais l’objectif et la réponse ne sont pas interchangeables. |
| Vocabulaire 67 / 74 | `s_0af931bf99cf326a` / `s_c68bd2ca9d29e3f3` | Garder, fonctions différentes | La 67 reconnaît le sens de *compromis* dans une expression; la 74 le distingue de *concession* dans un argument. |
| Grammaire 7 / 8 | `s_bbbf110a572e5c81` / `s_1541da513290a01f` | Garder, tâches distinctes | La 7 accorde une forme précise de *partir* avec Marie; la 8 classe les auxiliaires de cinq verbes. |
| Production écrite 1 / 5 | `s_130ba78e9df20179` / `s_d38076486a021b1a` | Probable doublon; remplacement proposé, décision requise | Les deux demandent un courriel/une lettre A2 racontant un séjour passé, des activités et une appréciation. Changer seulement lieu et exemples ne crée pas une compétence communicative distincte. |

## Candidats entre domaines

| Questions | Décision | Motif |
|---|---|---|
| Compréhension 49 / vocabulaire 46 | Garder, mêmes données mais compétences distinctes | La compréhension vérifie la disponibilité, le créneau de salle et les 90 minutes demandées; le vocabulaire vérifie le sens de créneau et précise qu’une proposition ne prouve pas une réservation. |
| Grammaire 8 / vocabulaire 11 | Garder, faux positif | Le format multi « choisir tout » est identique; les auxiliaires et les boissons testés ne se recouvrent pas. |
| Grammaire 11 / vocabulaire 15 | Garder, tâches distinctes | La grammaire complète un adjectif après ma sœur; le vocabulaire identifie la tante à partir d’un lien familial. |
| Compréhension 13 / vocabulaire 2 | Garder, faux positif | L’une extrait le jour d’un cours du jeudi; l’autre vérifie l’ordre des jours de la semaine. |
| Compréhension 6 / vocabulaire 11 | Garder, faux positif | L’une lit les faits d’une annonce de location; l’autre classe des boissons. La similarité tient au format et à des mots génériques. |

## Proposition de remplacement en attente

Garder la question 1. Remplacer le stem de la question 5 par :

> Production écrite A2 (60 à 80 mots). Vous avez oublié votre sac dans un café hier. Écrivez un e-mail au café : décrivez le sac, indiquez à quelle heure vous étiez sur place et demandez s’il a été retrouvé.

Cette tâche cible une demande d’objet perdu, distincte du récit de voyage de la
question 1. ID proposé d’après la règle de seed :
`s_d38076486a021b1a` → `s_9f074050fc06af29`; le stem proposé ne collisionne pas avec
les dix stems actuels de la banque writing. Si approuvé, adapter le critère de
réponse de la rubrique aux trois informations demandées et l’explication à un plan
de courriel bref; garder le type essay, le niveau de difficulté 3 et les critères
généraux de langue/organisation. Ce changement n’est pas appliqué et ne peut être
considéré comme une approbation implicite.

La preuve du scan est `practice/runtime-evidence/question-semantic-candidates.json`.
L’exact-match zéro et ce scan lexical ne démontrent pas l’absence de toute autre
redondance sémantique; les questions qui emploient des formulations éloignées
nécessitent encore une revue par objectif pédagogique.
