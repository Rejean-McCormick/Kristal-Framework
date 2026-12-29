# Fédération GitHub — un dépôt par Kristal (migration v2)

**Portée :** complément de contrat opérationnel, distinct des états/logiques v9/v10/v11. Ne remplace ni les schémas d'identité/qualification existants ni le profil GitHub 1.0. Ne constitue aucune activation ou autorisation de publication.

## Unité de routage et contrat de migration

Le registre de Manager `koa.manager.github-federation-registry/2.0` route chaque identité `<slug>` vers le seul dépôt `<owner>/kristal-<slug>`. L'hôte reste techniquement une collection d'un seul membre; ainsi les chemins `kristals/index.json`, `kristals/<slug>/` et les contrats `kristal.github-collection-index/1.0`, `kristal.github-sync-manifest/1.0` et `kristal.github-read-surface/1.0` demeurent inchangés. Le node_id du nouvel hôte n'est pas le state_ref du Kristal. Les surfaces et leur state_ref sont conservés byte-for-byte lors du transfert; le nouvel index et les métadonnées d'hôte peuvent changer.

Le registre est local, privé et scellé par un SHA-256 du JSON canonique (UTF-8, clés triées, aucun espace supplémentaire, en excluant `registry_digest`). Il référence l'ancre historique `source_repository`, `source_revision` et le registre parent `parent_registry_digest`. L'opération de migration doit prouver que les 127 identités de l'ancre historique sont exactement couvertes une fois, sans perte et sans doublon. Ce nombre spécifique est un garde-fou du Manager pour la présente migration; le contrat de structure n'est pas une limite générale du Framework.

Chaque hôte possède:

- `baseline_commit`, le SHA Git exact de sa référence d'adoption;
- `members`, un tableau associatif dont la seule clé est le slug de l'hôte, avec `tree`, `state_ref`, `surface_digest`;
- `visibility`, la classification GitHub explicitement enregistrée (`private` ou `public`), **jamais** à interpréter comme une preuve d'accès actuel ou une autorisation de publier;
- optionnellement, `provenance` indiquant le dépôt source et son commit et `categories`, une liste triée, unique, de catégories logiques. Les catégories ne déterminent jamais une ACL ni ne dupliquent les données.

La structure est validée par `schemas/kristal-github-federation-registry-v2.schema.json` et les relations/digests par `tools/validate_singleton_federation.py`. Le Manager vérifie également les identités historiques et les objets exacts. L'ancien registre v1 reste utilisable dans son périmètre et n'est pas écrasé.

## Catalogue destiné aux lecteurs (projection, pas nouveau canon)

Le contrat `kristal.github-reader-catalog/1.0` sépare deux audiences. **Le registre privé n'est jamais publié ni fourni au navigateur public.**

- `local-private`: projection de lecture locale, utilisant les objets Git commis et les classes de visibilité du registre, sans assertion sur la visibilité distante. Elle peut contenir des Kristals privés. Ne jamais la publier.
- `public`: projection des seules routes classées publiques, vérifiées comme réellement publiques sur GitHub et dont le commit `main` distant était identique au commit local observé. Elle ne contient ni les noms/quantités des Kristals privés/exclus, ni les empreintes du registre complet, les chemins locaux, les provenance privées ou les catégories non publiques. Les catégories publiques éventuelles sont issues exclusivement d'étiquettes publiques GitHub `kristal-category-<slug>` observées pour le dépôt. Les autres métadonnées proviennent de l'index Git commité public exact. Une vérification distante est une observation ponctuelle, à renouveler après changement de visibilité ou de HEAD.

Dans les deux cas, l'entrée fixe l'identité, le dépôt, le commit, l'arbre de membre, le digest de la surface, le chemin de lecture et le SHA-256 des octets de l'entrée de lecture. Le digest du catalogue est calculé comme celui du registre, en excluant `catalog_digest`; il ne signe ni n'autorise le contenu. Le lecteur distant doit utiliser une URL à commit fixé (jamais `main`) et vérifier l'empreinte avant de rendre les octets d'entrée. Les relations, liens, matériaux et permissions demeurent ceux des contrats natifs des Kristals; l'index n'est pas un verdict de qualification sémantique.

Une projection publique produite localement est **un candidat de catalogue**, pas un déploiement. L'éditeur/publicateur autorisé doit vérifier sa portée, la continuité et les preuves requises, et approuver chaque diffusion. Un dépôt rendu privé après exposition publique ne retire pas les informations déjà distribuées.

## Compatibilité et conservation

La création d'un nouveau dépôt n'autorise aucune bascule de visibilité ni suppression d'ancien hôte. Préserver les anciens dépôts, branches, tags et sauvegardes historiques; ne pas réécrire leurs historiques. Les nouveaux dépôts sont d'abord privés. Les clients de lecture ne doivent pas tenter une lecture du groupe historique comme repli automatique après adoption du registre v2.

Le registre n'est jamais une permission de push ou de modification d'hôte. Contrôles de qualification, consentement propriétaire, autorisation de publication publique et activation restent indépendants. Un propriétaire peut décider explicitement d'une opération privée selon sa politique adoptée, sans lui conférer le statut de publication/qualification publique.
