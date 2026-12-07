# udata-front-kit-seo

Génère un `sitemap.xml` et un `robots.txt` pour un couple site (verticale) / environnement.

Utilise la configuration résolue du site/env, servie par le site lui-même sous `/site-config.json`, pour récupérer les urls à inclure dans le `sitemap.xml` et les règles du `robots.txt`.

Envoie les fichiers vers un bucket S3.

Genère toujours un `sitemap.xml` (peut être une liste vide) et un `robots.txt`, sauf en cas de crash du script.

## Configuration distante

Récupérée depuis `/site-config.json` sur le site déployé :

- `prod` : `https://{site}.data.gouv.fr/site-config.json`
- `preprod` : `https://{site}.preprod.data.gouv.fr/site-config.json`
- `demo` : `https://demo.{site}.data.gouv.fr/site-config.json`

La réponse doit être du JSON : si le site renvoie autre chose (par exemple sa page HTML de repli quand `/site-config.json` n'est pas encore déployé), le script échoue sans générer de fichiers.

Extrait de la configuration utilisée (présenté en YAML pour la lisibilité) :

```yaml
website:
  seo:
    canonical_url: https://site.data.gouv.fr
    meta:
      keywords: 'mots-clés, séparés, par, virgules'
      description: 'Description du site'
      robots: 'index, follow' # 'noindex, nofollow' pour demo/preprod
    robots_txt:
      disallow:
        - /admin
    sitemap_xml:
      topics_pages:
        - bouquets
      datasets_pages:
        - indicators
      dataservices_pages:
        - dataservices
```

## Variables d'environnement attendues

- `ENV` : environnement cible `(demo|preprod|prod)`
- `SITE` : site (verticale) cible, tel qu'il apparaît dans le nom d'hôte (ex. `ecologie`, `meteo`)
- `AWS_ACCESS_KEY_ID` : utilisateur S3
- `AWS_SECRET_ACCESS_KEY` : mot de passe S3
- `AWS_ENDPOINT_URL` : url S3
- `AWS_BUCKET` : bucket S3 cible (défaut `ufk`)
- `CONFIG_URL` (optionnel) : url de la configuration JSON, remplace l'url déduite de `SITE` et `ENV` (tests, hôte atypique)

## Stockage S3

Le stockage se fait sous cette forme :

```
ufk
└── ecologie
    ├── demo
    │   ├── robots.txt
    │   └── sitemap.xml
    └── prod
        ├── robots.txt
        └── sitemap.xml
```

## Exécution locale

Les dépendances sont gérées avec [uv](https://docs.astral.sh/uv/) :

```shell
uv sync
ENV=demo SITE=ecologie AWS_ENDPOINT_URL=https://s3.example.com AWS_ACCESS_KEY_ID=key AWS_SECRET_ACCESS_KEY=secret uv run generate.py
```

## Exécution avec docker

```shell
docker build -t udata-front-kit-seo .
docker run -e ENV=demo -e SITE=ecologie -e AWS_ENDPOINT_URL=https://s3.example.com -e AWS_ACCESS_KEY_ID=key -e AWS_SECRET_ACCESS_KEY=secret udata-front-kit-seo
```

## Déploiement

Le script et son environnement d'exécution sont déployés par data.gouv.fr.
