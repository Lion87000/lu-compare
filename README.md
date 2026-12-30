# lu-compare
Comparateur responsive de PC portables, sans catalogue ni prix fictifs. Filtres : recherche, marque, prix, RAM, GPU, promo, stock, tri.

Local : `pip install -r requirements.txt` puis `uvicorn main:app --reload`; ouvrir http://127.0.0.1:8000.

FEED_URLS : URL CSV, JSON ou XML séparées par des virgules. CSV/JSON avec champs `id,store,brand,name,description,price,old_price,ram,gpu,gpu_type,in_stock,url`. Alias usuels pris en charge : title/product_name, merchant, product_url, memory_gb, availability.

Imports protégés par IMPORT_API_KEY et `Authorization: Bearer <clé>`. Refresh automatique au démarrage; refresh manuel via POST /api/import. Pour périodicité, utiliser un job cron externe. Les flux privés nécessitent autorisation du marchand/affilié. SQLite avec disque persistant dans le blueprint Render; envisager PostgreSQL pour montée en charge.
