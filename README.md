# Widget Google Scholar – Olivier Romain

Profil public : https://scholar.google.com/citations?user=InUPxwQAAAAJ&hl=fr

## Ce que contient le projet

- `site/index.html` : widget autonome, en français, responsive, sans CDN ni compte Google requis.
- `site/data.js` : relevé des indicateurs, initialement vide (aucune statistique inventée).
- `scripts/update_scholar.py` : collecte publique, validation et écriture atomique.
- `.github/workflows/scholar.yml` : mise à jour et publication GitHub Pages.
- `requirements.txt` : bibliothèque Python utilisée.
- `tests/test_update.py` : tests unitaires hors réseau.

Les trois indicateurs portent sur toutes les années. Le graphique affiche uniquement les années présentes dans les données Google Scholar, pas nécessairement l'ensemble de la carrière. Le sélecteur propose les dix dernières années de la série ou toutes les années disponibles. Survolez, touchez ou sélectionnez une barre au clavier pour afficher le nombre de citations. Le tableau sous le graphique rend les chiffres accessibles.

## 1. Essai sur votre Mac

Décompressez l'archive et ouvrez un terminal dans le dossier `google-scholar-widget`.

Vous pouvez ouvrir `site/index.html` directement dans Safari ou Chrome. Le fichier initial affiche des tirets, pas des zéros.

Avec Anaconda (recommandé pour votre environnement Spyder) :

```bash
conda create -n scholar-widget python=3.11 -y
conda activate scholar-widget
python -m pip install -r requirements.txt
python scripts/update_scholar.py
```

Le script essaie de récupérer les statistiques publiques avec `scholarly` puis écrit `site/data.js`. Actualisez la page HTML dans votre navigateur. Aucun fichier de clé ni compte de service n'est nécessaire.

Si vous utilisez Spyder, choisissez l'interpréteur de l'environnement `scholar-widget`, ouvrez `scripts/update_scholar.py` et exécutez-le sans arguments. Il retrouve le dossier de données quelle que soit votre position dans le terminal.

Pour lancer les tests locaux : `python -m unittest discover -s tests -v`.

## 2. Déploiement GitHub Pages

1. Connectez-vous sur https://github.com/new et créez un dépôt public nommé `google-scholar-widget`, sans README ni licence générés automatiquement. Les données collectées et le code seront publics.
2. Dans le terminal, depuis le dossier décompressé, exécutez les commandes suivantes en remplaçant VOTRE_COMPTE par votre nom GitHub :

```bash
git init -b main
git add .
git commit -m "Initialiser mon widget Google Scholar"
git remote add origin https://github.com/VOTRE_COMPTE/google-scholar-widget.git
git push -u origin main
```

Si Git demande votre identité (nom et e-mail), configurez-la avec `git config user.name "Olivier Romain"` et `git config user.email "VOTRE_EMAIL"`. Pour l'authentification GitHub, utilisez GitHub CLI, GitHub Desktop ou une méthode d'authentification Git autorisée. Ne placez jamais un jeton dans le code ni dans la commande de dépôt distant.

Autre possibilité : utiliser GitHub Desktop pour publier le dossier complet sur la branche main. Veillez à inclure le dossier caché `.github`.

3. Dans votre dépôt GitHub : Settings → Pages → Build and deployment → Source : **GitHub Actions**.
4. Si nécessaire, Settings → Actions → General : autorisez les workflows du dépôt et l'écriture par le GITHUB_TOKEN (Workflow permissions), si les règles de votre organisation le permettent. Le workflow doit pouvoir enregistrer le relevé sur main ; une protection imposant une pull request empêchera cette étape. Utilisez un dépôt dédié sans cette restriction plutôt que d'affaiblir un dépôt existant.
5. Ouvrez Actions → Google Scholar – actualisation et publication → Run workflow (branche main). Pour publier même avant collecte, décochez l'option « Collecter les données avant publication ». Une fois la publication réussie, relancez avec l'option cochée pour actualiser les données.
6. Retrouvez l'adresse réelle sous Settings → Pages → Visit site (ou dans le job deploy). Elle aura typiquement la forme :

```text
https://VOTRE_COMPTE.github.io/google-scholar-widget/
```

Le premier lancement automatique sur push peut échouer si Pages n'est pas encore activé ; relancez ensuite le workflow comme indiqué. La publication ne requiert pas de secrets personnalisés. Les actions déployées utilisent le jeton éphémère fourni par GitHub et les permissions configurées dans le workflow.

## 3. Intégration dans Google Sites

1. Ouvrez votre site en mode édition : https://sites.google.com/.
2. Choisissez l'endroit souhaité sur votre page personnelle.
3. Sélectionnez **Insérer → Intégrer → Par URL**.
4. Collez l'adresse complète de GitHub Pages, puis cliquez sur Insérer.
5. Élargissez le cadre et donnez-lui une hauteur d'environ 560 px pour commencer (plus si vous ouvrez le tableau des données). Le widget adapte sa largeur, mais Google Sites contrôle la hauteur de l'iframe ; un défilement interne peut apparaître.
6. Vérifiez l'aperçu ordinateur et mobile, puis publiez votre site Google Sites.

L'adresse ne change pas lors des collectes ; vous n'avez pas à réinsérer le widget. Un délai de publication ou de cache peut s'appliquer.

## 4. Actualisation hebdomadaire

Le workflow se lance le lundi à 07 h 17 UTC (08 h 17 en hiver / 09 h 17 en été en France). GitHub peut retarder l'exécution. Il tente une collecte, valide les valeurs, enregistre uniquement le nouveau relevé puis déploie le dossier site.

Si la collecte, la validation ou l'installation échoue, le workflow échoue sans déployer de données erronées : l'ancien site reste normalement disponible. La date affichée correspond à la dernière collecte réussie ; un avertissement apparaît après 15 jours sans relevé.

Consultez Actions pour vérifier les journaux. Les workflows planifiés des dépôts publics peuvent se désactiver après 60 jours d'inactivité ; réactivez-les si nécessaire.

## 5. Si Google Scholar bloque la collecte

Google Scholar n'offre pas d'API publique officielle pour ces indicateurs. scholarly est une bibliothèque non officielle ; les refus, changements de page, CAPTCHA ou limitations réseau peuvent faire échouer le script, surtout sur des serveurs cloud. Aucun proxy, contournement de CAPTCHA, identifiant Google ni mécanisme de contournement n'est configuré dans ce projet. Respectez les conditions de la source ; n'insistez pas si l'accès automatisé est refusé.

Option A : exécutez le script localement si l'accès est autorisé, puis publiez le fichier obtenu :

```bash
git pull --ff-only
python scripts/update_scholar.py
git add site/data.js
git commit -m "Actualiser mon profil Scholar"
git push
```

En cas de conflit, conservez la collecte la plus récente après vérification.

Option B : saisissez vos valeurs réelles depuis votre profil public, dans un fichier local `releve.json` au format suivant (gabarit volontairement vide, à compléter avec des entiers réels, et toutes les années disponibles) :

```json
{
  "citations": null,
  "h_index": null,
  "i10_index": null,
  "annual": {}
}
```

La clé annual contient les années sous forme de chaînes et leurs nombres de citations sous forme d'entiers. Remplacez les null et remplissez le dictionnaire avant de lancer :

```bash
git pull --ff-only
python scripts/update_scholar.py --manual releve.json
git add site/data.js
git commit -m "Actualiser les indicateurs relevés manuellement"
git push
```

Le push redéploie les données sans refaire de requête Scholar. Si les collectes automatisées échouent à répétition, désactivez la planification (supprimez le bloc schedule et son cron dans le workflow, puis poussez la modification) et conservez la publication sur push et le lancement manuel. OpenAlex constitue une alternative officielle, mais ses comptes de citations diffèrent de Google Scholar ; il faudrait adapter le script et renommer la source.

## 6. Personnalisation

Les couleurs, tailles et marges sont en tête de `site/index.html` dans le bloc style. Les indicateurs ne sont ni codés en dur ni calculés à partir d'une source différente. Les seules valeurs synthétiques du projet sont les fixtures des tests unitaires, jamais publiées par le workflow.

## Références officielles

- Google Sites : https://support.google.com/sites/answer/90569?hl=fr
- GitHub Pages : https://docs.github.com/fr/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- Workflows GitHub Pages : https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
- Déclencheurs GitHub Actions : https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- Bibliothèque Python : https://pypi.org/project/scholarly/1.7.11/

La collecte réelle et le déploiement dans un compte GitHub restent à effectuer. Le projet est conçu pour afficher explicitement l'absence de données plutôt que de présenter des chiffres non vérifiés.
# google-scholar-widget
