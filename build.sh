set -o errexit

echo "📦  Installation des dépendances..."
pip install -r requirements.txt

echo "🔧  Création des migrations..."
python manage.py makemigrations accounts
python manage.py makemigrations payments
python manage.py makemigrations rides


echo "🗄️  Application des migrations..."
python manage.py migrate

echo "📁  Collecte des fichiers statiques..."
python manage.py collectstatic --noinput --clear


echo "✅  Build terminé !"