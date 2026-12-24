<!-- i18n: lang=fr source=docs/manual/epic-ai-megajam.md reviewed=no srcsha=38138f06b6ff -->
<!-- langs -->
**Languages:** [English](../../../../README.md) &#183; [Italiano](../../../it/README.md) &#183; [Espa&#241;ol](../../../es-419/README.md) &#183; [Portugu&#234;s (BR)](../../../pt-BR/README.md) &#183; [Fran&#231;ais](../../README.md) &#183; [Deutsch](../../../de/README.md) &#183; [&#26085;&#26412;&#35486;](../../../ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../../ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../../zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../../ko/README.md)
<!-- /langs -->

<p><em>Traduction automatique : les corrections sont les bienvenues. Texte de référence en anglais : <a href="../../../../docs/manual/epic-ai-megajam.md">docs/manual/epic-ai-megajam.md</a>.</em></p>

# Epic AI MegaJam 2026

Comment le kit vous aide dans [l'Epic AI MegaJam 2026](https://itch.io/jam/2026-epic-ai-megajam), ce que nous y avons ajouté dans la version 1.108, et ce que les règles officielles d'Epic vous demandent. L'annonce d'Epic est sur [unrealengine.com](https://www.unrealengine.com/news/2026-epic-ai-megajam). Ce chapitre résume les règles officielles publiées le 22 octobre 2026 ; ce sont les règles elles-mêmes qui priment, lisez-les donc avant de commencer.

## Les dates, à votre heure locale

Le concours va de 00 h 00 (heure de l'Est) le 12 novembre 2026 à 20 h 59 (heure de l'Est) le 15 novembre 2026. À Rome, cela correspond au 12 novembre à 6 h 00 jusqu'au 16 novembre à 2 h 59. Le thème est annoncé au début, sur le direct d'Epic et sur X. La page **What's new** de la console affiche un compte à rebours en direct dans votre propre heure locale : d'abord jusqu'au début, puis jusqu'à la date limite. Les dates tiennent sur une seule ligne (`JAM`) en haut du script de cette page.

## Ce que disent les règles sur l'IA, et où le kit s'insère

L'IA est autorisée, à la fois pour construire le jeu et à l'intérieur du jeu. La ligne importante concerne le calendrier :

- **Autorisé avant la jam :** les outils IA, les configurations d'agents, les réglages MCP, les bibliothèques de prompts et les scripts. C'est exactement ce qu'est le kit : installez-le, apprenez-le et essayez-le sur une carte de test avant le 12 novembre.
- **Doit être fait pendant la jam :** tout le contenu du jeu, c'est-à-dire le gameplay, les niveaux et l'art (les assets sourcés, que vous déclarez, font exception). Epic peut demander vos matériaux IA préparés ou l'historique de vos versions pour le vérifier.
- **Une personne soumet.** La participation doit être envoyée par un participant, et non par un agent IA.
- **L'usage de l'IA ne change pas la note.** La quantité d'IA utilisée n'est lue qu'à titre de contexte.

Donc : commencez le jeu quand la jam commence. N'apportez pas une carte existante ni son gameplay.

## Ce que le kit aide à faire

- **Une équipe d'agents** qui planifient d'abord, écrivent le Verse, et passent deux revues avant qu'un changement compte comme terminé. Voir *Votre équipe*.
- **L'UEFN MCP, cartographié, avec des recettes éprouvées sur un UEFN antérieur** (aucune encore sur la version actuelle), avec une protection contre les appels qui sauvegardent ou suppriment trop. Voir *Le moteur UEFN MCP*.
- **`/verse-check`** compile le projet et indique clean, errors ou not analysed.
- **Une mémoire entre les sessions** dans `Claude/docs/`, et `/handoff` pour une session neuve.
- **Des skills** pour Verse, les appareils, l'interface, Niagara, les matériaux et la rétention. Voir *Catalogue des skills*.

## Ce que nous avons ajouté pour la jam (version 1.108)

| Quoi | Ce que cela fait pour vous |
|---|---|
| Nouvelle question à la création du projet | Un nouveau projet demande : carte ou produit Fab ? Une carte reçoit le kit en quelques clics. Voir *Un projet de carte UEFN* et *Un projet de produit Fab*. |
| En-têtes Verse sans historique | Chaque en-tête garde un résumé en anglais à jour, la vraie date et la version. Les modifications vont dans un journal. |
| `verse-changes.jsonl` | Une ligne par modification : fichier, résumé, raison, résultat. Il alimente le journal de développement et garde la trace de la croissance du jeu pendant la jam. |
| `/concept-card` | Note une idée selon les sept critères de jugement d'Epic plus la faisabilité et la portée. Voir plus bas. |
| `/devlog` | Construit le journal de développement à partir des journaux. C'est ce que demande le prix Glass Box. |
| `/jam-check` | Vérifie les en-têtes Verse, les noms d'assets, la longueur des chemins, le journal de développement et la fiche d'idée, puis liste ce que seul vous pouvez confirmer, tiré des règles. |
| Compte à rebours de la jam | Sur la page What's new, dans votre heure locale, avec un lien vers la page de la jam. |

## Comment les juges notent, et comment `/concept-card` le suit

Les participations qualifiées sont notées sur sept critères, jusqu'à 5 points chacun : Ambition and Innovation, Use of Contest Theme, Fun Factor, Gameplay, Visuals, Level Design et Audio. Ambition and Innovation est jugé sur la participation elle-même, et la quantité d'IA que vous avez déclarée ne le relève ni ne le baisse. En cas d'égalité, les participations à égalité sont notées de nouveau, avec le Fun Factor compté double.

`/concept-card` utilise les mêmes sept critères, chacun noté de 1 à 5, comme **70 de ses 100 points**. Notez ce que l'idée peut réellement atteindre, pas un rêve. Le thème est annoncé le 12 novembre, donc avant cela vous le laissez de côté : la fiche adapte l'échelle des six autres et indique que le thème n'est pas encore noté. Une note de 1 pour le thème signifie que l'idée ignore le thème, ce que les règles n'autorisent pas, donc le verdict est « choisissez une autre idée ».

Les **30 autres points sont nos deux propres contrôles**, 15 chacun : **faisabilité** (UEFN et Verse peuvent-ils vraiment le faire) et **portée** (5 signifie petit, facile à finir dans les jours restants). Les juges ne notent pas ces deux points, mais une idée qui ne peut pas être terminée ne rapporte rien. Un 1 dans l'un ou l'autre ne donne jamais un simple « construisez-le ». Verdict : 75 ou plus, construisez-le ; de 55 à 74, construisez-le seulement avec une portée plus petite ; en dessous de 55, choisissez une autre idée.

## Les prix que vous pouvez viser

Par catégorie, un prix principal et un prix modificateur par participation. Les prix principaux d'UEFN sont de 7 500 $, 5 000 $ et 2 500 $ pour les trois premières places. Les prix modificateurs de 2 500 $ chacun (Best Team : 5 000 $) comprennent **Solo Driver** (meilleur jeu d'un seul développeur), **Best Team** (deux personnes ou plus), **Render Royalty** (meilleurs visuels), **Pocket Powerhouse** (meilleur jeu mobile), **Glass Box** (meilleur journal de développement, soumis avec la participation) et **Walkie-Talkie** (meilleur jeu UEFN narratif avec des personnages propulsés par LLM, réalisé avec la fonction de conversations d'UEFN). Des subventions de poursuite de développement pouvant aller jusqu'à 50 000 $ peuvent être proposées ensuite, à la discrétion d'Epic, et ne sont pas des prix du concours. Les gagnants sont prévenus vers le 29 janvier 2027.

## Ce qu'il faut remettre, selon les règles

- Un **code de version privée** de votre île, créé pendant la période du concours : la version finale que vous voulez faire juger. Les codes d'île en direct et les codes de playtest ne sont pas acceptés, et les mises à jour ultérieures ne sont pas jugées.
- Une **vidéo** de 30 à 60 secondes de gameplay enregistré, en 1920x1080 ou plus.
- Tout en **anglais** : texte en jeu, audio, la vidéo et les informations de participation.
- Un jeu qui **utilise le thème**, adapté aux joueurs de 13 ans et plus (Teen), sans marques ni logos, sauf le logo Developed in Fortnite.
- Une **équipe de 1 à 5 personnes**, avec noms et adresses e-mail et un responsable d'équipe, et une seule participation par équipe. Les participants doivent avoir 18 ans ou plus, un compte Epic, et vivre dans un pays éligible.
- Des **assets sourcés (non originaux)** notés dans la soumission, avec des licences que vous avez vous-même obtenues. Ils ne sont pas notés, et un contenu généré par IA ne compte pas comme sourcé.

## Vos premières heures le jour du thème

Les étapes sont celles de *Une journée de travail*, section « Commencer un nouveau jeu : de l'idée », avec les règles propres à la jam par-dessus.

1. **Avant le 12 novembre** : installez le kit et essayez-le sur une carte de test jetable. Si vous créez le projet vide que vous utiliserez pour la jam, gardez-le vide : pas de gameplay, de niveau ni d'art, car tout le contenu du jeu doit être créé pendant le concours. En cas de doute, relisez les règles.
2. **Quand le thème est annoncé**, ouvrez le projet vide depuis son dossier `Content`, répondez **map** et laissez la configuration se terminer.
3. **Trouvez des idées** et donnez à Claude le thème avec elles : soit la vôtre (« un jeu de rythme à l'intérieur d'un musée vivant »), soit « donne-moi 5 idées qui utilisent le thème '...', assez petites pour une équipe de deux en trois jours ». Demandez des variantes jusqu'à ce que deux ou trois vous semblent justes.
4. **Notez-les** avec `/concept-card`. Maintenant le thème compte. Choisissez-en une qui obtient 75 ou plus, ou réduisez la meilleure jusqu'à y parvenir.
5. **Faites le plan** : demandez **project-bootstrap**, répondez à ses questions en quelques lignes, puis lisez `ROADMAP.md` et ne gardez que ce dont la première version jouable a besoin. Mettez le reste sous « out of scope ».
6. **Construisez**, avec `/verse-check` souvent. Ne passez pas plus d'une heure sur les étapes 3 à 5 : les jours dont vous disposez sont pour le jeu.

## Un parcours suggéré pendant la jam

1. **Avant le thème** (maintenant jusqu'au 11 novembre). Installez le kit, lancez `/kit-doctor`, essayez-le sur une carte de test jetable pour savoir comment les agents et la console se comportent. Ne commencez pas le jeu.
2. **Le jour du thème.** Lancez `/concept-card` sur deux ou trois idées, cette fois avec le thème noté, et choisissez-en une qui obtient 75 ou plus.
3. **Jours de construction.** Planifiez dans `ROADMAP`, construisez, lancez `/verse-check` souvent. Chaque modification entre dans le journal sans effort supplémentaire.
4. **Avant de soumettre.** Lancez `/devlog`, puis `/jam-check`, et parcourez vous-même la liste qu'il affiche.

## Ce que seul vous pouvez confirmer

Le kit vérifie ce qu'il peut voir dans vos fichiers. Il ne peut pas connaître le code de version privée, la vidéo, les licences ni savoir si votre idée respecte le thème ; `/jam-check` les liste donc pour vous, à partir des règles, pour que vous les cochiez. La partie « Comment l'IA a été utilisée » du journal de développement est votre propre récit de ce que vous avez décidé : le kit propose un brouillon et vous le corrigez.
