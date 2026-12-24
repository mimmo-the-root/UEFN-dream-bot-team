<!-- i18n: lang=fr source=docs/manual/the-console.md reviewed=no srcsha=24c4365efb60 -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../docs/manual/the-console.md">docs/manual/the-console.md</a>.</em></p>

# La console

Une page web locale qui montre ce que fait votre équipe, ce que le kit a appris et ce qui a changé.

La console tourne sur votre propre ordinateur. Elle démarre toute seule quand vous ouvrez une session dans un projet, à l'adresse `http://127.0.0.1:8765/`. Rien de ce qu'elle affiche n'est envoyé ailleurs. Sept pages partagent un même menu en haut.

> **Tip** Ouvrez-la à cette adresse web, et non comme un fichier de votre disque, et rechargez la page après une mise à jour du kit.

## Console

La vue en direct, dessinée comme un petit système solaire. Le chef d'état-major, c'est-à-dire votre session Claude principale, est le soleil. Six **planètes** gravitent autour, une par groupe : BUILD (coder), CONTROL (intent-reviewer), RELEASE (release-gate), MEMORY (le coffre Obsidian), UEFN MCP (le serveur MCP) et UEFN AREAS (les dix agents qui possèdent chacun un domaine des outils de l'éditeur, voir [Votre équipe](ch:your-team)). Les autres agents sont les **lunes** de leur planète : ils tournent autour dans le sens inverse et plus lentement. Un agent s'allume pendant qu'il travaille, et une pulsation passe de l'un à l'autre lors d'un passage de relais. Vous êtes la petite carte rouge près du soleil. Le serveur MCP pulse à chaque appel à l'éditeur, qu'il vienne d'une session ou d'un script qui passe par l'enveloppe du laboratoire (la pulsation porte le nom de l'appelant : le chef d'état-major, `cod`, ou un agent de domaine), et les lignes entre l'agent au travail, sa planète et le soleil bougent pendant qu'il travaille. Un agent qui attend votre réponse porte une pastille jaune.

- **Session running for** et **tokens this session** dans une seule rangée compacte en haut, pour que tout le système reste visible sans faire défiler. Le nombre de jetons est une approximation, additionnée à partir de la transcription de la session ; ses détails (entrée, sortie, cache) sont à côté du total. Quand un fournisseur de modèle n'envoie pas les compteurs de cache, le détail du cache indique « not reported by this provider » au lieu d'afficher un zéro trompeur.
- **Ligne de résumé** (1.114) : une ligne sous le menu indique où en est le travail (tâches terminées, ce que Claude construit, ce qui est construit et attend votre playtest, bugs ouverts) et, quand seul vous pouvez avancer, la phrase ambre « Your turn: play one round and tell Claude what you saw ». Elle est lue dans la feuille de route et la liste des bugs du projet, jamais saisie à la main.
- **Apparence et taille d'écran.** L'apparence par défaut est un indigo profond avec un accent violet ; les cubes Aura proposent toujours les cinq autres couleurs. Chaque page tient sur un téléphone (390 px) et une tablette (820 px) : l'en-tête revient à la ligne, la barre d'onglets défile dans elle-même et les tableaux défilent dans leur propre cadre.
- **Les chiffres du kit** (1.114) : dans la carte à côté des jetons, des badges pour **AI agents**, **skills**, **genre lessons** et **recipes proven on an earlier UEFN**, avec l'état des agents (idle, working, broken, waiting) dessous. Sous les cartes, une bande de badges affiche les **UEFN MCP tools mapped** et les badges publics du kit (licence, version, téléchargements, étoiles, UEFN, Verse, Claude Code, Fortnite maps). Les chiffres sont lus dans le kit, jamais saisis à la main : si la bande manque, rechargez la page après avoir redémarré le serveur de la console. Un badge avec une icône de cerveau indique le [second cerveau](ch:the-second-brain) : `off` en gris, ou son nombre de pages wiki, en ambre avec le nombre de sources brutes qui attendent encore d'être ingérées.
- La **barre des cinq étapes** suit la tâche en cours, de intent-gate à planner-docs.
- Le **journal d'activité** à droite liste ce que chaque agent a démarré et terminé.
- Un arc coloré autour de tout le système, un par groupe, d'une longueur égale aux jetons consommés par ce groupe (30 derniers jours). Les chiffres sur les arcs sont ces jetons.
- Une petite lumière sur chaque carte : grise quand l'agent est inactif, verte pendant qu'il travaille, jaune pendant qu'il attend un assistant, rouge quand il tourne depuis un temps suspect.

Sous les cartes, **Tokens per agent (last 30 days)** ouvre un tableau qui indique, pour chaque agent, combien de fois il a tourné, combien de jetons il a utilisés (entrée, sortie, lecture du cache, écriture du cache, total) et sur quel modèle. Il est lu dans les transcriptions que Claude Code conserve pour chaque assistant, il ne montre donc que ce qui existe sur cet ordinateur : si rien n'est trouvé, il indique « not available » au lieu de zéro. Il compte des jetons, pas de l'argent, car les prix changent, et il laisse de côté votre session principale, que la case ci-dessus montre déjà. La première ouverture peut prendre quelques secondes, le temps de lire les anciennes exécutions.

Sous la carte, une rangée de six interrupteurs ronds. Chacun affiche ou masque une chose, et le choix est retenu dans ce navigateur :

- **Token** : les arcs colorés autour du système.
- **Queue** : une étiquette rouge `⏳ n` sur un groupe quand certains de ses agents attendent un assistant.
- **Chain** : les numéros 1, 2, 3 sur les lignes des agents qui travaillent, dans l'ordre de leur démarrage.
- **Detail** : cliquez sur une carte pour voir ce qu'elle fait, combien de fois elle a tourné pendant la session et ses jetons, dans une carte sous la carte.
- **Pins** : appuyez sur Pin dans cette carte et l'agent reste dans une rangée de petites cartes sous la carte.
- **Needs you** : une ligne rouge sous la carte quand un agent attend votre approbation.

L'explication détaillée de chaque animation est repliée sous **How to read this page**.

**Pourquoi elle existe.** Pour répondre à une seule question sans lire un journal : mon équipe travaille-t-elle, sur quoi, et quelque chose est-il bloqué ? L'anneau montre qui est occupé, la barre montre où en est la tâche, et la lumière rouge signale un agent qui tourne depuis un temps suspect.

![The Console page while a task runs (demo data)](images/shot-console.png)
- **Profondeur de file** (1.124.60) : les cartes Cod et OpenCode affichent chacune combien de commandes attendent, combien tournent, combien sont prêtes à démarrer et combien sont terminées aujourd'hui. Quand des commandes attendent et que rien ne tourne, la carte indique aussi depuis quand, pour qu'une file bloquée se voie d'un coup d'œil.
- **Arriéré dans la ligne de résumé** (1.124.60) : quand le résumé compte tout le plan, les tâches déjà terminées qui restent dans l'Arriéré sont comptées comme `+N in Backlog` au lieu de disparaître du total.

## Stats

Des chiffres réels, tirés des données publiques d'Epic sur votre île : parties, joueurs uniques, minutes jouées, minutes par joueur, favoris, recommandations, pic de joueurs, et rétention du jour 1 et du jour 7, sur les 7 derniers jours. Chaque tuile a une petite puce avec la variation depuis la veille (`+26.3%`, vert pour la hausse, rouge pour la baisse). Cliquez sur une tuile pour voir son graphique : une barre épaisse en dégradé par jour, le meilleur jour plus clair. Un jour sans donnée d'Epic est un point, jamais une barre inventée.

Epic n'affiche en général les chiffres qu'une fois la carte publiée et visitée, donc une nouvelle carte affiche un seul message au lieu de tuiles vides. La page a besoin du code d'île enregistré dans le projet.

**Pourquoi elle existe.** Les chiffres d'Epic vous disent si les gens viennent, restent et reviennent. La rétention du jour 1 et du jour 7 est celle à surveiller : elles montrent si les premières minutes fonctionnent et si la carte mérite d'être revisitée. Le coach d'analytique travaille à partir des mêmes chiffres quand il propose des modifications.

![The Stats page (demo data)](images/shot-stats.png)

## Docs

Les documents propres au projet, lus dans `Claude/docs/` : l'idée de jeu, la spécification et le plan, la feuille de route, les bugs, l'état et la préparation à la version. C'est une vue en lecture seule de ce que les agents tiennent à jour. Le parcours complet d'un jeu est dans le chapitre *D'une idée à un jeu jouable*.

**Ce que vous voyez**

- Trois barres de progression en haut : **Roadmap progress**, **Bug fixing progress** et **Release status**.
- **Next action** (1.114) : la carte suit un ordre fixe : **Found** (où nous en sommes), **Advice** (ce que fait Claude), **Then**, et enfin, dans une case ambre, la **Question for you**. Elle a un bouton **Copy text** : rien ne s'exécute tout seul, vous collez le texte dans Claude Code et chaque modification attend toujours votre approbation. Une tâche construite qui n'attend que votre playtest s'affiche « Your turn », jamais « Claude is building ». Le nom du projet s'affiche à côté et dans la ligne de connexion (pour un projet UEFN, le nom du dossier situé au-dessus de `Content`).
- **La barre de boucle** (1.117) : sous les étapes Tasks à Play and confirm, une barre indique les tâches de la version en cours (par exemple `P1-R1: 6/11 tasks`). Ces étapes se répètent pour chaque version, elles ont donc leur propre couleur. Quand vous confirmez la version dans *Play and confirm*, la barre passe à la version suivante de la colonne Release de `ROADMAP.md` ; *Later* est l'arriéré et n'est pas compté. La même étape affiche un compteur de tâches terminées.
- **En cours signifie In progress** (1.124.117) : dès qu'un worker prend un paquet, chaque tâche qu'il couvre affiche **In progress** ; si le paquet est rendu, chaque tâche reprend son statut précédent.
- **Un interrupteur par tâche, par version complète ou par section, et Fix all** (1.124.116) : chaque version, ainsi que les sections Tasks, Bugs, Audit et Performance, ont **Put in pipeline** et **Take out**. Ils fonctionnent comme l'interrupteur, une fois par tâche, après une liste de ce qui sera mis en file et de ce qui sera ignoré (terminé, en attente de vous, déjà en file, en cours). **Fix all** déplace aussi dans la version active de `ROADMAP.md` les tâches qu'il active (la version la plus basse qui a une tâche en cours), en gardant une copie du fichier dans `Claude/backup`. Chaque ligne de tâche ouverte a un interrupteur, *in the pipeline* ou *off*. On demande d'abord, puis on met en file uniquement cette tâche : son paquet en attente est remis dans la file, ou une commande est créée à partir d'un texte fixe. Off ne retire une tâche que tant qu'elle n'a pas démarré : le paquet retourne en attente et les routines du planificateur l'y laissent, ou une commande créée par l'interrupteur est mise de côté dans `Claude/relay/withdrawn`. Une tâche en cours, ou mise en file dans une commande partagée avec d'autres tâches, a l'interrupteur verrouillé sur marche, avec la raison. La bannière et la colonne de statut affichent **Scheduled**, **In progress**, puis **Done**. L'onglet Audit montre, pour chaque constat, la tâche et la version qui le portent (la colonne Source de `ROADMAP.md` : `AUDIT #4`). Si aucune session Claude Code n'interroge la boîte aux lettres, la bannière affiche **Nobody is listening** ; depuis la 1.121.6, une nouvelle session lance `/relay` toute seule (désactivez-le avec un fichier vide `Claude/relay/NO-AUTOSTART`).
- **La colonne Pipeline** (1.124.119) : dans les tableaux de tâches, l'interrupteur a sa propre colonne juste après l'identifiant. Le mot à côté est l'état réel : **running** (un worker travaille sur la tâche maintenant), **blocked**, **no worker** (son paquet est réservé mais aucun worker n'est actif dessus), **shared command**, **in pipeline** (en file) ou **off**.
- **L'onglet Roadmap** (1.122) : les versions en cours ou en file sont dans une grille d'au plus quatre par ligne, les versions terminées sont une fine ligne chacune en dessous : pas de barre de défilement horizontale. Chaque travail est une tâche avec un *Kind* (feature, bug, audit, perf) et une *Source* (`B-033`, `AUDIT #7`, `PERF #2`).
- **Onglets Audit et Performance** (1.117) : dans la deuxième rangée d'onglets, à côté de Bugs, Status et Documents, *Audit* montre le dernier audit (bugs par gravité, ce qui a été vérifié et ce qui ne l'a pas été) et *Performance* montre `PERFORMANCE.md` (mesures par rapport au budget, mémoire en Mo, les pires zones). La deuxième rangée a le même aspect que le menu du haut.
- **Le circuit sous forme de flèches** (1.114) : Idea, Spec, Plan, Tasks, Environment, Build, Audit, Delivery. La flèche de l'étape en cours s'allume et pulse ; une étape terminée devient entièrement verte ; celles qui n'ont pas commencé sont grises. Quand une étape se termine, la page ouvre toute seule la suivante, donc pendant que Claude Code travaille vous n'avez pas à cliquer : Build fait s'allumer chaque ligne de tâche à mesure qu'elle change, Environment chaque ligne de décor. Après Delivery vient une neuvième étape, **Your turn** : tout ce qui reste pour vous (tâches bloquées sur vous, constats d'audit, ce que Claude ne peut pas faire). Une tâche bloquée sur quelque chose que seul vous pouvez faire fait passer la flèche Build au rouge, et le circuit s'arrête là jusqu'à ce que vous agissiez. Bugs, Status et Documents sont les petits onglets en dessous. Chaque étape affiche sa page même avant qu'il y ait des données (grisée, avec la commande qui la remplira), pour que vous voyiez ce qui vient.
- **Your turn et Play and confirm** (1.115) : deux étapes où seul vous agissez. L'étape 8 « Your turn » liste ce que la construction attend (un champ d'appareil que les outils ne peuvent pas remplir, un choix), chacun avec un bouton **Done** ; l'agent attend et continue tout seul quand tout est fait. La dernière étape liste les principales actions du joueur (issues de la boucle de jeu) ; vous jouez, et n'appuyez sur **Gameplay works: confirm** que si vous l'avez vu fonctionner. Ce que l'agent a vérifié tout seul pendant la construction s'affiche dans le panneau Build, on ne vous le redemande pas.
- **Idées** (étape Idea) : un onglet par idée, jusqu'à 5, chacun avec sa note, son verdict, ses points faibles et son historique de notes, et un onglet **Compare**. Avec `/spec --improve N` vous retravaillez une idée pour en augmenter la note ; `/spec --new-idea` en ajoute une autre. Si vous avez votre propre matière (notes, une spécification à moitié écrite), donnez-la à `/spec` : c'est le point de départ ; sans rien, Claude Code propose trois idées et travaille avec vous.
- **Une nouvelle carte** affiche volontairement autre chose : les trois cartes du haut deviennent le parcours (0 sur 8 étapes), les bugs à 0 et la version non commencée, et l'onglet Status n'offre que deux façons de commencer : votre propre jeu (`/spec`) ou la démo (`/demo`, `/demo --auto`), chacune avec un bouton de copie.
- **L'horloge de démo** est une case toujours visible à côté de la prochaine action : heures, minutes et secondes dans des tuiles, à 00:00:00 tant qu'aucune démo n'a démarré. Pendant qu'elle tourne, elle affiche la phase en cours ; une fois terminée, elle indique « Last demo finished in ... » avec la date, pour qu'une ancienne exécution ne soit jamais prise pour une exécution en cours.
- **Le même en-tête sur chaque page** : la bande de l'île (avec une note tant que la carte n'est pas publiée), puis le détail de la page. Les cartes session, jetons et projet restent sur la seule page Console, pour que les autres pages gardent leur place pour les données. Sous la bande, une ligne affiche les commandes utiles sur cette page, et le pied de page de chaque page renvoie à **All commands**, la liste de chaque commande du kit (chapitre `/commands`, écrit à partir des fichiers de commandes, il est donc toujours le vrai).
- **Démo pilote** (onglet Documents) : les deux boutons **Copy /demo** (interactif) et **Copy /demo --auto** (sans questions) lancent l'exemple complet Chicken Roundup dans un projet de test ; le **Demo timer** affiche le temps total en haut et, plus petit en dessous, la phase en cours avec son propre temps ; il s'arrête quand tout est prêt.
- **Fichiers mis de côté pour le nettoyage** (page What's new) : le kit ne supprime jamais vos fichiers ; ceux qui ont été remplacés ou sont anciens attendent dans le dossier `_to_delete` du projet. **Open the folder to inspect** l'affiche dans le gestionnaire de fichiers ; **Delete everything** ou **Delete this one** (un dossier mis de côté à la fois, avec un second clic de confirmation) le nettoient quand vous décidez. Les anciens projets sont migrés automatiquement à `/kit-update` : l'ancien dossier de copie de la démo y est déplacé.
- **Roadmap, tâches ouvertes par version** : ce qui reste à faire, regroupé par la version à laquelle cela appartient.
- **Bugs ouverts, triés par gravité** : les pires en premier, avec leur statut.
- **État récent** : les priorités et les actions qui attendent votre décision, tirées de `STATUS.md`.
- **Documentation** : une carte par document (`GAME-SPEC`, `CONSTITUTION`, `PLAN`, `STATUS`, `ROADMAP`, `SPEC`, `BUGS`, `RETENTION-NOTES`, `RELEASE-READINESS` ; les trois premiers portent un badge NEW). Cliquez sur un document pour le lire, rendu ou en texte brut. Un document qui n'existe pas encore affiche « not created yet » au lieu d'échouer à l'ouverture.
- **En direct, qui travaille maintenant** : les agents actifs à cet instant.

La page suit les fichiers : quand un agent enregistre un document, la page se redessine dans environ cinq secondes, vous pouvez donc garder l'onglet ouvert.

**Pourquoi elle existe.** Pour voir où en est le projet sans ouvrir de fichiers, et vérifier ce que les agents ont écrit. `planner-docs` est le seul à modifier la feuille de route et l'état ; vous lisez, et vous approuvez ce qui demande votre décision.

![The Docs page, Roadmap tab (demo data)](images/shot-docs-road.png)

![The Docs page, Idea tab](images/shot-docs-idea.png)

## Flow

Le pipeline sous forme de tableau en U : chaque station par laquelle passe une tâche, dans l'ordre. L'admission descend le côté gauche, la construction et la porte suivent le bas, la livraison remonte le côté droit.

**Ce que vous voyez**

- **Douze stations**, chacune avec une carte : son numéro, son nom, son état (terminé, en travail, en attente ou inactif), l'agent qui la fait tourner, deux chiffres et deux barres. L'icône de l'agent se trouve sur la piste à sa station, vous voyez donc qui est où. La station en travail porte une étiquette avec l'identifiant de la tâche.
- **Les deux chiffres** sont les jetons de l'agent et, pendant qu'il travaille, le temps qu'il y passe ; quand il ne travaille pas, son dernier verdict. Les barres montrent la part de l'agent dans l'ensemble des jetons des sous-agents (**tok**) et la part de ses verdicts réussis (**pass**).
- **Quatre barres en haut**, une par zone (admission, construction, porte, livraison), se remplissent à mesure que les stations sont terminées.
- **Au milieu**, la **Control Tower** (le chef d'état-major et la jauge de jetons, le même compte que sur la page Console) avec les **issues de porte** (pass, reject, halted et « asked you »), et dessous le **Pipeline pulse** : six anneaux pour le taux de réussite des portes, les jetons de session, le nombre de fois où l'équipe vous a sollicité, le niveau de modèle le plus utilisé, les exécutions d'agents et les décisions.
- **Sous le tableau** : le journal des décisions, les niveaux de modèles, le coût des sollicitations, la liste des agents et l'activité récente.

Certaines étapes (admission de la tâche, lecture du contexte, correspondance de skill, pré-contrôle, placement MCP, scellé) ne sont pas des agents et n'écrivent aucun événement. Elles n'affichent « done » que lorsqu'une station ultérieure travaille, et elles ne portent aucun chiffre. Un chiffre que le kit ne peut pas lire s'affiche comme un tiret, jamais inventé.

**Pourquoi elle existe.** Pour voir où en est une tâche, ce qu'elle coûte et pourquoi elle attend. Si les jetons s'accumulent à une station, c'est là que se trouve le coût. Un rejet à une porte explique pourquoi une tâche retourne au coder. L'anneau « asked you » compte combien de fois l'équipe a dû s'arrêter et attendre votre décision, c'est le chiffre à faire baisser.

![The Flow page (demo data)](images/shot-flow.png)

## Skills

Ce que le kit a appris, et ce qui attend votre décision. En haut, quatre cartes (ce qui attend votre décision, les leçons, les recettes, les projets dont le kit apprend), chacune avec un anneau, et un bloc **LEARN** avec un seul bouton : *Learn from this map* ou *Learn from this product*. Sous elles, les onglets :

- **To approve** : les leçons de votre travail, les lots de leçons et les recettes revenus de la communauté, et les leçons d'un produit Fab. Une seule liste, cinq par page, avec *Approve all*. Ce que vous approuvez quitte la liste.
- **To share** : tout ce qui peut quitter votre ordinateur (leçons, recettes, la preuve MCP d'UEFN) dans une seule liste, avec son état (collected, ready, shared, private) et un bouton **Keep private**. Sur l'ordinateur du mainteneur, les éléments prêts partent avec la prochaine version ; l'onglet Community a un interrupteur *View* (Maintainer / Contributor) pour voir ce que voit un utilisateur.
- **Lessons**, **Recipes**, **Skills** : tout ce que le kit connaît, avec des filtres et une recherche.
- **Maps & products** : chaque projet dont le kit apprend, avec une barre indiquant la part apprise.
- **This map** (ou **This product** dans un produit Fab) : le genre et le type, les étapes de l'apprentissage, le blueprint et les recettes du projet dans lequel vous êtes.
- **Editor tools** (avant la 43.00 : UEFN MCP) : l'ensemble des outils dans les cinq mêmes états, pour les outils et pour les recettes : **proven on this UEFN** (l'appel exact a fonctionné pendant un vrai travail, sur la version d'UEFN actuellement ouverte), **proven on an earlier UEFN, replay here** (il a fonctionné avant, sur la 43.00 ou antérieure, ou la version n'a pas été enregistrée (lignes antérieures à la 1.124.76) : non éprouvé ici tant qu'un appel de la même forme ne fonctionne pas sur cette version), **answered** (l'outil a répondu une fois), **not tried** et **to replay** (un appel qui a échoué, ou un outil qu'Epic a modifié, renommé dans ses arguments ou supprimé). La ligne *By area* est fermée par défaut (elle indique combien de domaines existent, combien ont un outil éprouvé, et les trois plus grands) ; ouvrez-la pour une barre avec les mêmes quatre couleurs par domaine, en deux colonnes. La page retient si vous l'avez laissée ouverte, et un nom de domaine long est raccourci avec une info-bulle qui affiche le nom complet. À côté, *Autodiscovery* montre ce qui a été trouvé tout seul (outils nouveaux, renommés, reformulés, supprimés ; dates de première détection ; skills d'Epic) et une liste compacte *Not in the kit yet*. Sous la ligne des recettes, *Checked against the editor tools* indique combien de recettes sont inchangées, renommées (nouveau nom), ont des arguments modifiés, ont leur outil disparu ou sont ambiguës, et combien utilisent un outil que le serveur marque en écriture ou en exécution. La ligne *Validation* compte chaque outil comme **ok** (il a répondu), **failed** (un appel qui a donné une erreur, en rouge, seulement quand il y en a une) ou **not tried** (personne ne l'a encore appelé, en gris) : un outil jamais appelé n'est jamais compté comme échoué. Les chiffres suivent le laboratoire : chaque appel répondu dans son registre fait passer un outil à *answered*. Elle se remplit toute seule, voir [Le moteur MCP](ch:mcp-engine).
- **Community** : l'interrupteur de partage, expliqué dans [Communauté](ch:community).

Dans un produit Fab, la console a aussi un onglet **Checklist** (voir [Un projet de produit Fab](ch:fab-product-project)).

Les onglets portent de petits compteurs avec de vrais chiffres, masqués à zéro : **Skills** affiche les leçons ou les mises à jour de lots qui attendent votre oui (plus un genre à confirmer), **Docs** affiche les tâches qui attendent votre décision (votre playtest ou votre choix). L'onglet courant est une pastille pleine avec un léger dégradé. Plus de détails dans [Skills et leçons](ch:skills-and-lessons).

**Pourquoi elle existe.** Le kit apprend de vos cartes, et vous décidez de ce qu'il garde. Cette page sert à approuver ou rejeter une leçon, à voir quelle part de l'ensemble d'outils d'UEFN le kit utilise réellement, et à choisir si vous partagez quelque chose avec la communauté.

![The Knowledge page (demo data)](images/shot-skills.png)

## What's new

La dernière version expliquée simplement, les skills qui se sont améliorés, les principaux contributeurs, les remerciements, et un lien pour signaler un problème sur GitHub. Juste sous les chiffres, une petite carte vous demande de mettre une étoile au dépôt et de suivre les mises à jour sur X. Elle montre aussi votre propre part : si le partage est activé, combien de leçons vous avez partagées, et si votre carte est publiée.

**Pourquoi elle existe.** Après une mise à jour, pour savoir ce qui a changé et si cela vous concerne, et pour voir la part de la communauté dans tout cela.

![The What's new page (demo data)](images/shot-news.png)

## Modèles

Le routage gratuit activé ou non, la façon dont Cod travaille (Free, Paid (plan), Mixed (plan then free), Safe), les clés de vos fournisseurs avec **Test keys**, le Keeper, les modèles utilisés ces 72 dernières heures et les dernières erreurs. Le routeur gratuit doit être lancé : voir [Modèles gratuits et 24/7](ch:free-models).

![La page Models (données de démonstration)](images/shot-models.png)

## Score

Où en est le projet par rapport à son propre plan, version par version. Un graphique montre le plan, ce qui est construit et ce qui est prouvé, avec une prévision au rythme actuel. En dessous, chaque critère a un feu tricolore (rouge agir maintenant, jaune surveiller, vert bien) et un chiffre indiquant où travailler en premier. Les critères principaux sont les critères de qualité de la jam ou du genre (70 points) ; les critères supplémentaires sont les nôtres (faisabilité, portée, rétention, préparation à la publication, documentation ; 30 points) ; une piste bonus est affichée mais non comptée.

Rien n'est saisi à la main. La page lit ROADMAP, BUGS et le verdict de préparation à la version du projet, donc fermer une tâche ou un bug dans les documents fait bouger le score tout seul. Les tâches que la page ne peut relier à aucun critère sont listées, et l'équipe les classe. Les nouveaux critères sont proposés sur la page Knowledge et demandent votre approbation.

**Readiness** (1.114) : sous les quatre tuiles, un chiffre honnête sur 100. Seul le travail prouvé compte (les bugs ouverts le font déjà baisser) ; un critère alimenté par une seule tâche compte pour moitié, car un petit échantillon prouve peu ; une tâche marquée Done sans preuve écrite après le mot compte pour moitié, et la page la nomme. Le critère **Scope** compare le plan au nombre de tâches au moment où le travail a commencé : tant que le plan est encore en rédaction, il ne compte pas comme dérive de portée.

**Pourquoi elle existe.** Pour voir d'un coup d'œil ce qui manque dans un projet avancé, et comparer une version à la précédente.

![The Score page (demo data)](images/shot-score.png)

## L'en-tête, sur chaque page

Logo, titre et version, le menu, puis une rangée sous le titre : **Aura** (six petits cubes qui changent la couleur d'accent), **Drift** (la couleur passe toute seule d'une à l'autre) et **Motion** (affiche toujours le mouvement, même quand les effets d'animation de votre système sont désactivés). Puis **♪ Music** et un petit curseur de volume : de la musique de fond pendant que vous travaillez (voir ci-dessous). Sous le menu, la bande de l'île : le projet, le code d'île (`0000-0000-0000` tant que la carte n'est pas publiée, pour que la bande ne bouge pas) et la pastille du genre.

## Musique de fond

**♪ Music** dans l'en-tête joue les fichiers audio de `Claude/music` de votre projet les uns après les autres, en boucle (mp3, m4a, mp4, ogg, wav ; ordre alphabétique, donc commencez les noms par `01 `, `02 `... pour choisir l'ordre). Le curseur à côté règle le volume. L'interrupteur, le volume, la piste et la position sont retenus par votre navigateur, donc une autre page de la console continue la musique ; après un changement de page, un navigateur peut demander un clic : le bouton indique alors **Resume**. Le kit livre une seule piste, `Nocturnal Focus.mp3`, une seule fois : supprimez-la ou ajoutez la vôtre, une mise à jour du kit ne touche plus jamais ce dossier. Les instructions se trouvent aussi dans `Claude/music/README.md`.

## Comment les pages se présentent et bougent (1.114)

Chaque page est construite avec les mêmes éléments : vous apprenez une page et les connaissez toutes.

- **La couleur indique l'état** : le vert est terminé et prouvé, l'ambre c'est à vous, le rouge est bloqué, le cyan est en cours, le gris n'a pas commencé. Une forme de point ou un mot accompagne toujours la couleur.
- **Le mouvement montre la vie, et ne coûte presque rien** : un anneau autour de ce qui tourne, une lente respiration sur ce qui attend, une lumière qui parcourt l'étape en cours. Rien ne bouge quand rien ne tourne. Si votre système demande une animation réduite, toutes les animations s'arrêtent.
- **Les chiffres s'alignent** dans les tableaux et les compteurs, et les lignes de texte restent assez courtes pour être lues.
- **Les panneaux respirent**, chacun à son propre rythme (3 à 6 secondes), la carte principale d'une page est un peu plus marquée. Une fine lumière traverse le haut de la page toutes les quelques secondes, les points « live » pulsent, et un chiffre qui change donne un petit tic.
- **Vague de pixels** : quand les données d'un panneau changent réellement, une courte vague de petits cubes translucides traverse le panneau, rapide ou lente, dans une direction au hasard. Au plus une vague par panneau toutes les 8 secondes. Pour la désactiver, exécutez `localStorage.setItem("kit-pixel-wave","off")` dans la console du navigateur de la page.
- **Aura** : six petits cubes sous le titre (Cyan, Blue, Violet, Magenta, Teal, Ice) changent la couleur d'accent de la lueur, de la vague de pixels et du titre. Les couleurs d'état (vert, ambre, rouge) ne sont jamais changées par le thème. Les cubes pulsent l'un après l'autre, chacun à sa vitesse. Votre choix est retenu dans ce navigateur.
- **Aura Auto** : le bouton `Drift` à côté des cubes laisse l'aura dériver toute seule, en faisant passer le dégradé d'une couleur à la suivante (3 à 8 secondes), puis en se reposant pendant une durée irrégulière (une ou deux secondes, ou jusqu'à 15). Cliquez sur un cube pour reprendre la main.
- **Barres et anneaux** : une barre de progression glisse vers sa nouvelle largeur (et part de zéro la première fois), une lumière court sur les barres pleines, les anneaux se remplissent avec une courbe douce et les pourcentages s'incrémentent.
- **Motion** : le bouton à côté de Drift. Éteint, il suit votre système ; allumé (en surbrillance), il affiche toujours le mouvement, même quand Windows a désactivé « Animation effects ».
- **Survol** : chaque case se soulève un peu quand la souris passe dessus et lance sa propre animation : une vague de cubes, des barres qui repoussent depuis zéro, des anneaux qui se remplissent de nouveau et des pourcentages qui s'incrémentent. Cela fonctionne de la même façon sur chaque page, y compris Skills.
- **Mouvement réduit** : si Windows a désactivé « Animation effects », la page arrête tout ce qui bouge (la lumière du haut, le tic, le soulèvement au survol) ; la respiration et les points, qui ne font que changer de luminosité, restent.
- **L'onglet sélectionné a un soulignement**, pas une barre colorée sur le côté.
- **Clavier** : chaque bouton et champ affiche un contour net quand vous l'atteignez avec la touche Tab.

Les règles et leurs raisons se trouvent dans [le design de la console](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/DESIGN.md), et à quoi sert chaque page dans [les notes produit de la console](https://github.com/mimmo-the-root/UEFN-dream-bot-team/blob/main/docs/console/PRODUCT.md). Si vous ajoutez ou modifiez une page, lancez `python Claude/hooks/ui_lint.py` : il doit afficher `ui_lint: ok`.

Quand votre ordinateur contient une version du kit plus récente que le projet dans lequel vous êtes, la console le dit. Lancez `/kit-update`, ouvrez une nouvelle session, et rechargez la page.

## Texte de la page dans votre langue

Le texte de page marqué pour traduction suit la langue de la console de la page Settings. Les pages en anglais sont servies telles quelles, et un texte sans traduction reste en anglais. La façon de marquer un texte est expliquée dans `i18n/README.md` du kit. L'écran de revue est la première page dont tout le texte, y compris celui que son script affiche, provient des fichiers de langue. Le contrôle `python tools/i18n_lint.py` liste les textes des pages de la console qui sont encore écrits en anglais sans marqueur ; il ne fait qu'avertir.

## L'interrupteur marche/arrêt du pipeline automatique

Les interrupteurs se trouvent sur la page Roadmap, à côté des flèches du déroulement.

Un seul interrupteur active et désactive le pipeline automatique. Sa position indique ce qui tourne réellement : **on**, **off**, ou **stopping** pendant que le cycle en cours se termine (cliquez à nouveau pour annuler l'arrêt). L'éteindre vous demande une confirmation.

L'interrupteur **Lock** à côté maintient volontairement le verrou du pipeline, pour qu'aucun nouveau ne démarre (un pipeline en cours continue de tourner). L'éteindre retire un verrou posé à la main ou laissé par un processus disparu. Pour un processus qui n'a pas terminé de cycle depuis plus de 30 minutes, il demande d'abord, et il ne tue jamais le processus. La ligne en dessous indique qui détient le verrou, son âge et le dossier du projet que la console lit.

Allumer l'interrupteur construit lui-même la commande du gardien (`python tools/pipeline_guardian.py supervise --lab <lab>`) à partir du Python utilisé et du vrai dossier du laboratoire. Un fichier `plan/START-KIT-GUARDIAN-LOOP.cmd` écrit à la main est ignoré. Si aucun gardien n'apparaît dans les 8 secondes, le bouton affiche la raison (la dernière ligne du journal du gardien) au lieu de rester rouge. `/kit-doctor` liste un ancien fichier de lancement qui pointe vers un dossier absent.

Pour lancer le pipeline sans ouvrir la console, double-cliquez sur `Claude/start-pipeline.cmd` (Windows). Il démarre le pipeline et le routeur de modèles gratuits en arrière-plan : aucune page de console, aucun navigateur, aucun UEFN. Le lancer deux fois garde un seul pipeline par projet. Avec l'interrupteur **Lock** activé, il ne démarre aucun pipeline et indique comment le déverrouiller.

## Le kit se nettoie lui-même

Après des jours ou des semaines d'absence, les anciens restes ne doivent pas bloquer le pipeline. À chaque démarrage du kit, et une fois par jour pendant que le pipeline tourne, le kit range le projet :

- les baux expirés, et les paquets dont la tâche est déjà Done ou Out of scope, sont mis de côté ;
- un verrou dont le propriétaire a disparu est retiré (un verrou posé à la main ne l'est jamais) ;
- un frein pour un worker (`relay/STOP-cod`) qui attend une version que vous avez déjà publiée est mis de côté ;
- une tâche laissée **In progress** sans personne qui y travaille repasse à **To do** ;
- un `after:` qui pointe vers une tâche terminée compte comme satisfait.

Rien de ce qui est à vous n'est supprimé. Les fichiers déplacés restent dans `Claude/relay/archive/self-clean/` pendant 30 jours (réglage `pipeline.archive_retention_days`, 0 les garde pour toujours), puis seuls les fichiers que le nettoyage y a mis sont supprimés. La page Problems montre ce que le dernier nettoyage a fait. `Claude/logs/self-clean.log` dit ce qui s'est passé. Vos propres fichiers `STOP` ne sont jamais touchés. Pour voir ce qu'il ferait sans rien changer : `python tools/cleanup.py --self-clean --lab <lab>`.

Les journaux sont archivés une fois par jour, et au démarrage du kit quand un jour a été manqué. Les lignes des jours passés sortent de chaque journal vers `logs/archive/` sous forme de fichiers `.gz` compressés, un par journal et par jour. Les archives des journaux texte (`*.log`) de plus de 7 jours sont supprimées (réglage `logs.keep_days`). Les archives des registres `.jsonl` ne sont jamais supprimées : la console les lit avec le fichier courant, ses chiffres ne changent donc pas. Cela couvre `Claude/logs` du projet, les journaux du kit et ceux du routeur. Les fichiers de données (registre des jetons, santé des modèles, recettes, carte MCP) ne sont jamais touchés. Un journal tenu ouvert par un autre programme est réessayé puis laissé à la prochaine exécution.

La page Settings a aussi l'interrupteur « Sub-agents » (activé par défaut) et le nombre « Max sub-agents » (1 à 5) : les workers payants peuvent lancer des aides sur un paquet ; les modèles gratuits n'en lancent jamais.

Le pipeline ne s'arrête plus non plus tout seul : une erreur dans un cycle est signalée et le cycle suivant tourne, et après une mise à jour du kit il démarre tout seul sa nouvelle version.

## Réglages

Settings, dernier du menu, ouvre les réglages du kit par thème, avec une zone de recherche, **reset** et **undo** pour les changements et **Export debug bundle**. Un réglage risqué demande une confirmation.

![Settings](images/shot-settings.png)

## La page Problems

La page ne liste que ce qui n'est pas encore réglé. Les messages identiques forment une seule ligne ; les lignes avec le plus d'événements viennent en premier, une page à la fois, avec **Previous** et **Next**.

Rien n'a besoin d'être coché. À chaque cycle du pipeline, un problème résolu est retiré : le paquet est terminé, la branche bloquée est fusionnée, le fichier manquant est revenu, le worker est reparti. Un paquet mis en attente reste jusqu'à ce que vous le découpiez, le corrigiez ou l'abandonniez. Les messages que le kit ne peut pas vérifier sont retirés après 7 jours (`console.problems_retention_days` dans les réglages).

Un paquet qui attend simplement son tour n'est pas signalé comme un problème.

![La page Problems (données de démonstration)](images/shot-problems.png)

## Quel worker le pipeline automatique lance

Le pipeline automatique lance un programme worker pour chaque paquet en attente. Il en existe deux, et aucun n'est obligatoire : **Cod** (Claude Code exécuté en mode headless, `claude -p`, à travers le même routeur et les mêmes modèles gratuits que le Cod avec lequel vous parlez) et **OpenCode**. Le réglage est `pipeline.worker` dans `Claude/config/kit-settings.json` :

- `auto` (par défaut) utilise ce qui est installé. Un paquet va au worker nommé dans sa ligne d'en-tête `worker:` (sans ligne, c'est Cod). Avec seulement Claude Code installé, les paquets OpenCode attendent simplement.
- `cod` ou `opencode` force un worker.

Le kit construit la commande à partir du programme qu'il trouve, il n'y a donc aucun chemin à écrire à la main. Un worker qui n'est pas installé n'est jamais une erreur de tout le pipeline : c'est dit une fois dans `logs/watchdog.log` et dans la case du pipeline (« opencode: not installed, 0 packages affected », « cod: ready »), et seuls ses propres paquets attendent. Quand aucun des deux programmes n'est trouvé, la case indique « No worker program found: install Claude Code or set pipeline.worker ». `pipeline.max_parallel` (par défaut 5) limite le nombre de paquets Cod qui tournent en même temps. Le watchdog traite votre session interactive, le pipeline et OpenCode comme trois voies séparées (T-838) : une activité récente d'une session interactive n'empêche plus le pipeline de lancer son paquet suivant ; il attend toujours quand chaque emplacement contient un paquet dans `relay/running`, ou après une limite d'usage ou un blocage récent.

Le kit ne touche que les projets UEFN et seulement sa propre console. Un dossier avec la même organisation `Claude/` mais sans fichier `.uefnproject` (à côté ou au-dessus de lui) et sans marqueur d'installateur est laissé intact par la synchronisation. Redémarrer la console n'arrête que le serveur lancé par ce projet, vérifié par son projet, son identifiant de kit, son numéro de processus et sa ligne de commande ; un programme qui ne fait que tenir le port de la console, ou la console d'un autre projet, n'est jamais arrêté.
