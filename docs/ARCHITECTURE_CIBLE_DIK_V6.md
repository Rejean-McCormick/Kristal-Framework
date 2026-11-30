# Kristal-Framework — architecture multilingue

**Guide de développement — système cible achevé.** Ce document spécifie le fonctionnement de ce dépôt, indépendamment du niveau d’implémentation actuel. Le registre [CODE_A_METTRE_A_JOUR_MULTILINGUE.md](CODE_A_METTRE_A_JOUR_MULTILINGUE.md) sépare les travaux et vérifications; les preuves et contrats historiques restent valides dans leur périmètre. Référence inter-dépôts : kOA Digital Ecosystem, `docs/2-Technical-Reference/40-integration/multilingual/ARCHITECTURE_MULTILINGUE_REFERENCE.md`.

## Rôle et frontières

**Autorité des contrats.** Définit identité complète, assertions, états de valeurs et contrat lexical; spécifie l'alignement numérique Q/P dans namespace réservé, sans confondre anciennes identités ni L/S/F. Les graphes sont indépendants de la langue.

Interfaces et partenaires : Kristals, Kit, diK, Manager, IK. Ces liens sont logiques; aucun couplage réseau ou appel direct à tous les systèmes n’est imposé. Les contrats propriétaires, épinglés et adaptés explicitement, régissent les échanges.

## Contrat d’identité

L’espace réservé d’alignement conserve le numéro Q/P; la référence complète reste namespacée. KA/KS et valeurs structurées restent sous autorité du Framework. Toute migration explicite conserve crosswalk, références historiques, révisions et possibilité de retour arrière. Les contrats propriétaires gouvernent les données et les adaptateurs; aucune fusion canonique par texte, numéro seul ou préférence de langue.

## Contrat multilingue commun

**La langue est une représentation, pas une identité.** Les objets, assertions, rôles, règles, références et autorisations gardent les mêmes identifiants et révisions lors d’un changement de langue. Les applications distinguent : (1) locale d’interface et messages, (2) langue des connaissances et termes (diK), (3) langue des textes sources, (4) langue de réalisation grammaticale ou éditoriale (SemantiK/GF/Spek). Ces quatre dimensions peuvent différer. Les libellés d'interface propres à un produit restent dans ses ressources i18n, non dans un dictionnaire sémantique concurrent.

Les profils sont **6 langues** (`fr en es it fi de`), **14 langues** (les six + `nl sv da no nn et af pt`), **80 langues** (sélection configurable) et **Toutes les langues**. Les profils applicatifs sont des engagements explicites par surface, pas des plafonds techniques. Une application peut consommer plus de langues si son contrat, ses ressources et ses gates le permettent. Les profils de compilation de diK ne portent pas les noms des applications. `mul` est hors quota, `nb` est un code auxiliaire de `no` et `nn` reste distinct. Les variantes et systèmes d'écriture sont conservés; le code source exact et la locale normalisée autorisée restent traçables. UTF-8, BCP 47 pour les locales applicatives, gestion du sens d'écriture, formatage des nombres/dates/unités, tri et recherche adaptés; ne jamais utiliser la forme normalisée comme preuve d'identité.

Pour une référence sémantique, l'adaptateur diK résout : libellé exact préféré selon la politique de provenance → variante autorisée (dont `no`→`nb`, `mul` uniquement si générique applicable) → `en` en italique dans un affichage non anglais → absence explicite. Le résultat conserve identité complète, révision, langue demandée, langue effective, mode, type de valeur, provenance, statut et droits. La présence d'un alias ou d'une description ne vaut pas libellé préférentiel. L'anglais de repli n'est jamais stocké comme traduction locale. Une ressource non compilée, un accès refusé, une indisponibilité E/S et une véritable lacune ne sont pas synonymes. Les valeurs structurées (dates, mesures, coordonnées, références, identifiants, `novalue`/`somevalue`) ont leur propre rendu; on ne leur invente pas des mots. Le repli lexical ne s'applique pas aux phrases ou documents entiers : une réalisation absente bloque sa publication ou apparaît explicitement indisponible.

Les textes attestés, curatés, reconstruits, candidats et générés restent distincts; liens exacts de même sens réutilisables sans revue répétitive, homographes non assimilés. Les clés de cache et manifests épinglent identité, révisions, langue, politique, périmètre et version du dictionnaire. En mode public ou hors ligne, utiliser une projection autorisée, minimale, immuable; aucun accès direct à une base privée et aucune publication implicite. Les identifiants d'erreur, les décisions de sécurité et les calculs sont indépendants de leur formulation humaine.

## Critères d’acceptation du dépôt

Tester collisions d'IDs, crosswalk, redirections, migrations réversibles, rendu typé et invariance sémantique.

Les ressources et tests de qualification de chaque langue sont indépendants; les tests de contrat ne certifient pas à eux seuls une langue ni une release.

## Documents propriétaires à lire

- `AGENTS.md`
- `README.md`
- `docs/ai/AI_CONTEXT.md`
- `docs/ai/INDEX.md`
- `docs/02_ARCHITECTURE.md`
- `docs/ARCHITECTURE_CIBLE_DIK_V6.md`
- `docs/DIK_FEDERATION_V02_BOUNDARY.md`
- `spec/v10/Architecture.md`
- `spec/v11/Dictionary-Management.md`
- `spec/v11/Identity-and-Wikidata.md`
- `spec/v7/Architecture.md`
