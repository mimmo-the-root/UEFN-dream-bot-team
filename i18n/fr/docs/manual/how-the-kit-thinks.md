<!-- i18n: lang=fr source=docs/manual/how-the-kit-thinks.md reviewed=no srcsha=8ed073c6872a -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/how-the-kit-thinks.md">docs/manual/how-the-kit-thinks.md</a>.</em></p>

# Comment le kit raisonne

**Ne rendez pas la question meilleure. Rendez meilleur l'environnement qui l'entoure.**

![Tell it your dream](images/01-tell-it-your-dream.png)

*Hacking*, dans son premier et meilleur sens, c'est améliorer un système, encore et encore, jusqu'à ce qu'il soit discrètement parfait. Vous trouvez le petit changement astucieux qui fait disparaître toute une famille de problèmes. Dream Bot Team est cela, appliqué à une seule question :

**Comment une IA peut-elle construire une vraie carte Fortnite, et qu'on puisse lui faire confiance ?**

Cette page est la réponse complète. Vous pouvez la lire en cinq minutes.

---

## 1. Quatre étapes, du souhait à un atelier qui apprend

La plupart des configurations d'IA dites « autonomes » cachent un secret : **c'est vous qui êtes la boucle.** Elle écrit, vous lisez. Elle dit « terminé », vous vérifiez. Elle casse quelque chose, vous expliquez. Puis vous tapez à nouveau.

Le kit déplace ce travail, étape par étape, de vous vers le système. Il y a quatre étapes, et chacune existe parce que la précédente se casse de façon prévisible.

| Étape | Ce qu'elle apporte | Ce qui casse, donc il faut l'étape suivante |
|---|---|---|
| 1. Prompt | Un seul essai : vous demandez, elle répond. Vous êtes tout le programme | Vous êtes le goulot d'étranglement : vous lisez, vous vérifiez, vous expliquez |
| 2. Loop | Essayer, vérifier, réessayer. Un test qui peut échouer, écrit avant le travail ; et un retour qui dit « je m'attendais à ceci, j'ai vu cela, ceci a déjà été essayé » | Chaque vérification est juste, mais l'assistant n'a nulle part de sûr où travailler ni rien à retenir |
| 3. Harness | Le système autour de l'assistant. **Des mains** (chaque outil de l'éditeur), **une mémoire** (plan, notes et décisions sont des fichiers, plus un **second cerveau** : un wiki partagé par chaque projet, avec ce qui a fonctionné, les leçons et les connaissances propres au kit), **des murs** (des limites qui tiennent même quand l'assistant se trompe), **une forme** (le travail sous forme de chemin avec des morceaux côte à côte) et **des portes** (le travail validé est gelé ; vous n'intervenez que là où l'annulation est impossible) | La même erreur revient la semaine suivante |
| 4. Il apprend | Une erreur devient une règle, à la bonne étape. Ce qui a fonctionné est écrit une fois dans le second cerveau. La même erreur ne revient jamais | Rien : c'est l'étape qui garde les trois autres honnêtes |

En dessous, une personne fait discrètement trois tâches que le système devrait faire : *lui donner un endroit où travailler* (le harness), *lui dire si elle a raison* (la boucle) et *décider de ce qui vient ensuite* (le graphe). Dans l'image, la troisième étape porte l'endroit où travailler et ce qui vient après.

Un souhait est « s'il te plaît, ne touche pas à ce fichier ». Un **mur** est une permission que l'assistant n'a pas. Nous construisons des murs.

Le contrôle est l'idée la plus forte de l'étape Loop. Classez chaque preuve selon la difficulté de la falsifier : un build qui passe et une valeur relue depuis l'éditeur sont fortes ; « je suis sûr » est la plus faible. Et un contrôle qui passe déjà avant le travail ne prouve rien : vous devez le voir échouer une fois. Si vous ne pouvez pas dire ce que « vert » signifie, l'écrire *est* la spécification.

![Four steps to magic](images/06-four-steps-to-magic.png)

### Où se situe Dream Bot Team, honnêtement

- **1. Prompt :** là où commence chaque carte, jamais là où elle s'arrête. `/spec` transforme un simple souhait en spécification, et rien de ce qui suit ne dépend de nouveau de votre saisie.
- **2. Loop :** solide sur les contrôles (build, relecture depuis l'éditeur, analyses, deux relecteurs). En progrès sur le retour : un échec doit dire ce qui était attendu, ce qui a été vu et ce qui a déjà été essayé, et le même échec deux fois signifie s'arrêter et vous demander. Les deux relecteurs lisent `REVIEW.md` quand le projet en a un, et `tools/learn_from_runs.py` (dans le dépôt du kit lui-même) rédige des propositions à partir des échecs qui se répètent, sans modifier aucune règle.
- **3. Harness :** solide. Chaque outil de l'éditeur est cartographié ; le plan, les notes et les décisions sont des fichiers ; rien n'est jamais supprimé ; une boîte aux lettres sépare le planificateur du worker ; le chemin de l'idée à la livraison est déjà un graphe avec une seule porte humaine. Ensuite : davantage de travail côte à côte, et des portes dimensionnées selon le prix de l'annulation (voir plus bas).
- **4. Il apprend :** les leçons sont proposées, approuvées par vous et conservées. Ensuite : chaque leçon indique quelle étape elle corrige.

**Une nouvelle question ne change qu'un essai. Un meilleur atelier change chaque essai.**

---

## 2. D'où cela vient : la boucle Lean UX des startups

Les startups ont un problème que nous connaissons bien : personne ne sait encore vraiment ce que les gens veulent. Au fil des années, quatre idées ont été superposées pour y répondre. Chacune répond à une question, et ensemble elles forment une boucle.

- **Comprendre (Design Thinking).** Partir d'une vraie personne et d'une vraie douleur, avant toute solution. Demander, observer, noter ce qui gêne. *Pour qui est-ce ? Qu'est-ce qui les dérange ?*
- **Essayer petit (Lean UX et Lean Startup).** Traiter chaque idée comme une hypothèse. Construire la plus petite chose qui peut prouver qu'elle est juste ou fausse (le *minimum viable product*, le MVP), la mettre devant de vraies personnes et regarder ce qu'elles font, et non ce qu'elles disent. Eric Ries parle de *build, measure, learn* ; Jeff Gothelf et Josh Seiden parlent de *think, make, check*. Si la réponse est « non », changer de direction (un *pivot*) au lieu de défendre l'idée.
- **Étapes courtes (Agile).** Travailler par cycles courts, pour qu'il existe toujours quelque chose d'utilisable et que chaque cycle soit un peu meilleur que le précédent.
- **Croître (Growth hacking).** Quand cela marche, observer comment les gens le trouvent, l'essaient, reviennent, le soutiennent et en parlent à leurs amis (les « pirate metrics », AARRR), et améliorer ces chiffres un par un.

![The loop we borrowed](images/11-the-loop-we-borrowed.png)

Voilà la boucle. Ce n'est pas une ligne droite : elle repart, à chaque fois avec quelque chose d'appris.

### Ce que nous en avons fait

Nous n'avons pas copié une méthode. Pendant quatre mois, nous avons lu, étudié et comparé d'autres projets et méthodes, essayé les idées sur de vraies cartes, mesuré ce qui se passait, jeté ce qui ne marchait pas et adapté ce qui marchait. Beaucoup d'éléments viennent du bon travail d'autres personnes ; quand nous avons adapté directement quelque chose, les mentions tierces le disent. Ce qui est à nous, c'est l'adaptation : la boucle ci-dessus, reconstruite pour un travail très précis, **construire une carte Fortnite avec l'IA et pouvoir lui faire confiance**. Chaque étape de la boucle a un outil, un contrôle et un endroit où vous dites oui. À notre connaissance, rien d'autre ne rassemble toute la boucle au même endroit pour les cartes UEFN.

---

## 3. Ce que le kit vous apporte, de l'idée au MVP et au-delà

![What the kit gives you](images/12-from-idea-to-mvp-and-beyond.png)

| Étape | Ce que fait le kit | Ce que vous faites |
|---|---|---|
| **1. Idée** (comprendre) | `/spec` propose trois idées (ou part de la vôtre), les note, pose le minimum, écrit la boucle du jeu en cinq lignes et les critères mesurables. Les leçons de genre des cartes précédentes, et votre second cerveau si vous en tenez un, façonnent les questions. | Choisir l'idée, confirmer le genre, une approbation |
| **2. Plan** (essayer petit, sur le papier) | `/game-plan` écrit les principes et le plan, `/task-list` le découpe en petites tâches qui portent chacune un contrôle, `/consistency` trouve les contradictions avant même qu'il existe du code. | Une approbation |
| **3. Construction** (essayer petit, pour de vrai) | Un assistant écrit le code, deux essaient de le casser. Chaque outil de l'éditeur est cartographié et les recettes ont été éprouvées sur un éditeur en marche d'un UEFN antérieur ; aucune n'est encore éprouvée sur la version actuelle, elles sont donc rejouées ici. `/environment` construit le décor et liste ce que seule une personne peut faire. | Relier les quelques éléments que les outils ne peuvent pas atteindre |
| **4. Jouer : le MVP** (contrôler) | `/demo` fait tout le parcours sur un jeu pilote. La liste de contrôle du playtest vient de votre propre spécification, avec une partie « Break the game » (personne dans la manche, un joueur qui part, une égalité, la dernière seconde). `/delivery` est la dernière porte. | Jouer une manche, dire ce que vous avez vu, cocher la porte vous-même |
| **5. Améliorer** (petits pas, encore et encore) | `/audit` corrige seul les petits bugs et vous apporte les graves. La page Score compare le jeu à son propre plan et se termine par un chiffre honnête, Readiness. `/kit-doctor` vérifie les cinq besoins du projet. Chaque erreur devient une leçon que vous approuvez, et ce qui a fonctionné va dans le second cerveau. | Décider des constats graves, approuver les leçons |
| **6. Croître** | Des skills pour ce qui vient après le lancement : analytics, rétention et game design, concurrents, titres et descriptions, miniatures, notes de mise à jour, bandes-annonces, plan de lancement. La page Stats lit les données publiques une fois la carte publiée. Un mode Fab contrôle et documente les produits que vous vendez. | Publier, et décider de ce qui change ensuite |

Les étapes 1 à 4 mènent au MVP. Les étapes 5 et 6 sont la boucle qui repart, autant de fois que le jeu le mérite.

> **C'est la première étape, pas la fin.** Aujourd'hui, le kit mène une idée jusqu'à un MVP jouable et vous donne ce qu'il faut pour continuer à l'améliorer. Nous ne nous arrêtons pas là : chaque carte apprend quelque chose au kit, chaque version dit ce qui a réellement tourné dans un éditeur en marche et ce qui n'a été vérifié que hors ligne, et nous continuons à l'améliorer.

---

## 4. L'idée entière en une image

1. **Vous** apportez le rêve, les choix et ce que seule une personne peut faire.
2. **Le plan** dit ce que « terminé » signifie, écrit en premier.
3. **L'équipe** de 35 assistants fait le travail, chacun avec une seule mission.
4. **L'éditeur** est l'endroit où chaque outil est connu et où chaque astuce a été essayée pour de vrai.
5. **La preuve** vient de l'éditeur : construit, relu, contrôlé, joué.
6. **Votre oui** : vous seul cochez la case.
7. **Les leçons** sont gardées pour la carte suivante, et le plan suivant part de là.

En une phrase : **vous dites ce que « terminé » veut dire, l'équipe construit, l'éditeur le prouve, vous dites oui, et le kit se souvient.**

![Meet your dream team](images/02-meet-your-dream-team.png)

---

## 5. Les choix, et pourquoi chacun est simple

Chaque choix ci-dessous supprime un problème. Il ne fait pas que le gérer.

### « Terminé » doit être montré, pas affirmé

Un assistant peut dire « fini » et se tromper. Donc rien ne compte comme terminé tant que l'éditeur lui-même ne le montre pas : le code compile, la valeur est relue, le contrôle ne trouve rien d'anormal. L'équipe propose. L'éditeur décide.

![Done is not proof](images/08-done-is-not-proof.png)

### Celui qui construit ne contrôle jamais

L'assistant qui écrit le travail ne le relit jamais. Deux autres tentent de trouver ce qui ne va pas. Contrôler, c'est une tentative honnête de casser le travail, pas un second regard amical.

### Vous gardez la main, uniquement là où cela compte

La porte dépend du **prix de l'annulation**, et non de la confiance que l'assistant a en lui-même. Lire ne coûte rien. Modifier vous est montré. Publier exige votre oui. Supprimer n'arrive jamais : les choses sont mises de côté dans un dossier sûr, et vous décidez. Le tableau est la règle :

| Prix de l'annulation | Condition de livraison | Preuve |
|---|---|---|
| Un clic | les contrôles verts suffisent | acceptance PASS et relecture du fichier modifié |
| Nettoyage nécessaire | contrôles verts plus trace et second avis | attendu / vu / impasses, empreinte de l'artefact gelé, PASS d'un relecteur indépendant |
| Pas d'annulation (publier, supprimer, envoyer, argent) | décision du propriétaire seulement | oui explicite enregistré dans DECISIONS.md ou dans la boîte de sortie du relais |

Vous êtes la partie la plus lente et la plus précieuse du système, donc nous ne vous plaçons que là où une erreur ne peut pas être reprise.

![You stay in charge](images/09-you-stay-in-charge.png)

### Tout est un fichier

Le plan, les notes, la liste de contrôle, les décisions sont des fichiers texte brut. Vous pouvez ouvrir chacun d'eux. Il n'y a pas de mémoire cachée, et rien d'important ne vit seulement dans un chat. Ce que l'équipe sait, vous pouvez le lire. Ce que vous cochez, l'équipe le lit.

![Everything is a file](images/07-everything-is-a-file.png)

### Une boîte aux lettres entre deux lieux

Le planificateur peut être très loin. Le worker est à côté de l'éditeur. Entre les deux il y a un dossier, comme une boîte aux lettres : un côté dépose une lettre, l'autre répond. C'est la chose la plus simple qui fonctionne à travers un réseau, un ordinateur portable et un téléphone.

![A mailbox between two worlds](images/10-a-mailbox-between-two-worlds.png)

### La même erreur, jamais deux fois

Quand quelque chose se passe mal, le kit propose une leçon. Vous l'approuvez. Elle reste privée par défaut. Une réponse corrigée aide une seule exécution. Un système corrigé aide chaque exécution.

![It grows with you](images/05-it-grows-with-you.png)

### Le second cerveau : là où le kit garde ce qu'il sait

Chaque nouvelle conversation commence vierge. La réponse du kit est un **second cerveau** : un dossier de fichiers texte brut, en dehors de tout projet, que les assistants lisent et aussi écrivent. La session suivante, et la carte suivante, commencent là où la précédente s'est arrêtée.

![The second brain](images/13-the-second-brain.png)

Il contient ce qui a fonctionné (un ramassage, un minuteur de manche, un panneau de score en Verse), ce qui n'a pas fonctionné (gardé comme preuve contraire), les leçons de chaque carte et **les connaissances propres au kit**, de sorte que le second cerveau que Cod lit connaît déjà le fonctionnement du kit. Un hook place le court cache `wiki/hot.md` devant les assistants au démarrage d'une session ; ils lisent dans un ordre fixe (hot, index, sujet, page) et jamais pour une simple question de code ; et des scripts simples, qui ne coûtent aucun jeton, contrôlent chaque page : liens cassés, sources modifiées après leur ingestion, et chaque citation doit exister mot pour mot dans sa source. Ces contrôles prouvent qu'une page recopie sa source, pas que la source a raison, donc les désaccords sont notés au lieu d'être lissés. Il est désactivé tant que vous ne lui donnez pas de dossier, et le kit fonctionne sans lui. L'histoire complète, avec les cinq étapes pour l'activer et les contrôles gratuits, se trouve dans [Le second cerveau](ch:the-second-brain).

### L'écran est vivant

Un écran immobile ne peut pas vous dire si le système fonctionne ou s'il est bloqué. Alors les écrans *pulsent*. Chaque assistant s'allume pendant qu'il travaille, les flèches respirent, une étape terminée devient verte toute seule. On fait confiance à ce qu'on voit vivre. La pulsation est légère et douce : pour quiconque demande moins de mouvement, tout ce qui bouge s'arrête et seule la lumière reste, et un interrupteur dans l'en-tête rétablit le mouvement.

![A system that breathes](images/03-a-system-that-breathes.png)

---

## 6. La façon dont nous travaillons

Nous ne rédigeons pas un énorme plan pour construire pendant des mois. Nous travaillons par courtes boucles sur une vraie carte, et nous laissons la carte apprendre au kit.

1. **Le lancer sur une vraie carte.** La carte de la ferme est notre expérience.
2. **Observer où ça fait mal.** Si le propriétaire ne sait pas comment jouer, le jeu a un défaut. Si le propriétaire lit un mot qu'il ne comprend pas, le kit a un défaut.
3. **Corriger l'atelier, pas le symptôme.** La correction devient une règle, un contrôle ou une leçon, pour qu'elle ne puisse pas revenir.
4. **Garder petit.** Ce qui ne mérite plus sa place disparaît. Le meilleur atelier est le plus petit qui comble l'écart entre ce que vous vouliez dire et ce qui a été prouvé.

C'est du *lean*, un niveau plus haut. Lean Startup construit, mesure et apprend sur le **produit**. Ici, la même boucle tourne sur **l'usine qui construit le produit** : chaque carte est une expérience sur l'atelier. De la chaîne de Toyota, nous gardons l'habitude de s'arrêter au premier défaut et d'intégrer la qualité, au lieu de contrôler à la fin. De l'univers des hackers, nous gardons le goût : une bonne correction est petite, claire, et tue toute une famille de problèmes.

Une démo est la plus petite preuve honnête : un passage propre à travers chaque phase, sans rien à réparer pour vous.

---

### Un contrôle qui n'a pas pu regarder n'est pas un succès

Chaque porte, chaque score et chaque revue du kit a une troisième réponse à côté de « réussi » et « échoué » : **non évalué**. Cela signifie que le contrôle n'a pas pu tourner (pas d'analyse, pas d'entrée, rien ne le mesure), et cela compte plus qu'un succès, car une partie que personne n'a regardée n'a pas été montrée comme bonne. Une étape sautée le dit dans la sortie, une valeur manquante ne devient jamais la valeur confortable, et une affirmation que le kit ne peut pas sourcer est écrite comme une lacune et non remplie de mémoire. La même idée se trouve derrière « Done is not proof » et « built, not played ».

## 7. Ce que nous sommes, et ce que nous ne sommes pas

D'autres ont pris une tranche de cette idée et l'ont explorée à fond : une couche qui écrit ses propres skills à partir de vraies sessions, une méthode qui mesure avant de simplifier une équipe d'agents, une bibliothèque de goût de design transformée en skills. Beau travail. Nous avons appris de tout cela.

Dream Bot Team est **la boucle entière, au même endroit, avec une personne dans la boucle** : se mettre d'accord sur ce que veut dire « terminé », construire, prouver, vous demander, apprendre. Pour les cartes Fortnite.

Nous sommes aussi honnêtes sur les limites. Il ne se note pas encore lui-même sur un ensemble fixe de tests. L'apprentissage demande votre approbation. Certains réglages de l'éditeur ne sont pas accessibles aux outils, donc une personne les règle à la main. Chaque version dit ce qui a réellement tourné dans un éditeur en marche et ce qui n'a été vérifié que hors ligne.

---

## 8. Où aller ensuite

- **Lire l'histoire :** [le manifeste](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/MANIFESTO.md).
- **Essayer en dix minutes :** [démarrage rapide](ch:quick-start).
- **D'une idée à un jeu jouable :** [le pas-à-pas](ch:from-idea-to-game).
- **Le voir fonctionner :** [la console](ch:the-console).
- **Comment il apprend :** [skills et leçons](ch:skills-and-lessons).
- **Pourquoi une règle existe :** [registres de décision](https://github.com/mimmo-the-root/UEFN-dream-bot-team/tree/main/docs/adr).

**C'est la première étape, pas la fin.** Le kit grandit avec chaque carte, et nous aussi. Nous continuons à l'améliorer.

Le but n'a jamais été un système qui n'a pas besoin de vous. C'est un système qui a besoin de vous une fois, au bon endroit.

*Le modèle apporte l'intelligence. L'atelier apporte la structure. Ensemble, ils construisent des cartes auxquelles vous pouvez faire confiance.*
