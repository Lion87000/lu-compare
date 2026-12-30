# Déploiement lu-compare
1. Décompresser le ZIP et déposer les fichiers dans un dépôt Git.
2. Dans Render, choisir New → Blueprint et connecter le dépôt; Render utilisera render.yaml.
3. Dans les variables du service, définir FEED_URLS avec des URL réelles de flux CSV/JSON/XML autorisés, séparées par des virgules.
4. Garder IMPORT_API_KEY secrète. Pour relancer les imports, POST /api/import avec l'en-tête Authorization: Bearer VOTRE_CLE.
5. Pour actualiser toutes les heures/journées, créer un Cron Job Render ou planificateur externe appelant cet endpoint.

Le site n'est pas publié automatiquement par ce pack. Aucun flux Fnac, Boulanger, LDLC ou autre n'est branché : certains feeds nécessitent un compte affilié/accord marchand. Les offres fictives sont désactivées et le comparateur n'affiche que les données réellement importées. Import au démarrage + endpoint de refresh; le cron régulier est à configurer sur l'hébergeur.
