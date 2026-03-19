# 🏍 MotoRide Haiti — Application Web Django + Bootstrap

Application web complète de mobilité urbaine pour Haïti.
Backend **Django 5** · Frontend **Bootstrap 5** (dark theme) · Temps réel **WebSocket (Channels)**

---

## 📁 Structure du projet

```
motoride_django/
├── manage.py
├── requirements.txt
├── .env.example
│
├── motoride/               # Config Django principale
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py             # WebSocket (Channels)
│   └── wsgi.py
│
├── accounts/               # Authentification & Profils
│   ├── models.py           # User (custom) + DriverProfile
│   ├── views.py            # Login, Register, Dashboard, Profile
│   ├── forms.py
│   ├── admin.py
│   ├── urls.py
│   └── api_urls.py
│
├── rides/                  # Courses
│   ├── models.py           # RideOffer + RideRating
│   ├── views.py            # Offres, suivi GPS, accept/counter/complete
│   ├── forms.py
│   ├── admin.py
│   ├── consumers.py        # WebSocket consumers (GPS temps réel)
│   ├── routing.py
│   ├── urls.py
│   └── api_urls.py
│
├── payments/               # Crédits & Paiements
│   ├── models.py           # CreditPack + Transaction
│   ├── views.py            # Achat crédits (MonCash/NatCash/Dépôt)
│   ├── admin.py
│   ├── urls.py
│   └── api_urls.py
│
└── templates/
    ├── base.html                    # Layout + sidebar + navbar
    ├── 404.html
    ├── accounts/
    │   ├── landing.html             # Page d'accueil publique
    │   ├── login.html
    │   ├── register.html
    │   └── profile.html
    ├── client/
    │   ├── dashboard.html           # Carte + chauffeurs disponibles
    │   ├── new_offer.html           # Créer une offre de course
    │   └── track_ride.html          # Suivi GPS temps réel
    ├── driver/
    │   ├── dashboard.html           # Toggle dispo + liste offres
    │   ├── offer_detail.html        # Détail + accepter/négocier
    │   └── active_ride.html         # Course en cours
    └── shared/
        ├── ride_history.html
        ├── buy_credits.html         # MonCash / NatCash / Dépôt
        ├── rate_ride.html
        └── transactions.html
```

---

## 🚀 Installation

### 1. Cloner et préparer l'environnement

```bash
git clone <repo>
cd motoride_django

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Variables d'environnement

Créez un fichier `.env` :

```env
SECRET_KEY=votre-secret-key-tres-longue-et-aleatoire
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
REDIS_URL=redis://localhost:6379
```

### 3. Base de données

```bash
python manage.py migrate
python manage.py createsuperuser   # Compte admin
```

### 4. Lancer le serveur

```bash
# Développement simple (sans WebSocket)
python manage.py runserver

# Avec WebSocket (Channels + Redis)
# Démarrez Redis d'abord : redis-server
# Puis : 
daphne -b 0.0.0.0 -p 8000 motoride.asgi:application
```

Ouvrez **http://localhost:8000**

---

## ⚙️ Configuration Redis (WebSocket)

Pour le GPS temps réel et les notifications instantanées :

```bash
# macOS
brew install redis && brew services start redis

# Ubuntu
sudo apt install redis-server && sudo systemctl start redis

# Docker
docker run -d -p 6379:6379 redis:alpine
```

---

## 🗺️ Google Maps

1. Allez sur [Google Cloud Console](https://console.cloud.google.com)
2. Activez "Maps JavaScript API"
3. Créez une clé API
4. Ajoutez-la dans `.env` :
   ```
   GOOGLE_MAPS_KEY=AIza...
   ```
5. Passez-la dans le contexte Django via un context processor ou dans chaque vue

---

## 📱 Fonctionnalités

### Client
- [x] Page d'accueil marketing
- [x] Inscription / Connexion (numéro de téléphone)
- [x] Tableau de bord avec carte Google Maps
- [x] Affichage des chauffeurs disponibles en temps réel
- [x] Filtrage moto / voiture / tous
- [x] Création d'offre de course (départ, destination, prix, véhicule, planification)
- [x] Suggestions de prix rapides
- [x] Suivi GPS de la course (statuts + WebSocket)
- [x] Négociation de prix (accepter/refuser contre-offre)
- [x] Bouton SOS urgence
- [x] Évaluation post-course (1–5 étoiles)
- [x] Historique des courses
- [x] Achat de crédits (MonCash / NatCash / Dépôt physique)
- [x] Profil utilisateur + upload documents

### Chauffeur
- [x] Tableau de bord avec toggle disponibilité
- [x] GPS live envoyé au serveur toutes les 10 secondes
- [x] Liste des offres de course disponibles (auto-refresh 30s)
- [x] Détail d'une offre avec carte
- [x] Accepter l'offre au prix proposé
- [x] Envoyer une contre-offre (négociation)
- [x] Course active : démarrer → terminer
- [x] Bouton SOS
- [x] Profil avec documents (permis, véhicule, pièce d'identité)

### Admin (Django Admin)
- [x] Gestion des utilisateurs + profils chauffeurs
- [x] Gestion des courses avec action "marquer terminée"
- [x] Gestion des transactions avec action "approuver et créditer"
- [x] Gestion des packs crédits

---

## 🔌 API REST

| Méthode | URL | Description |
|---------|-----|-------------|
| POST | `/api/accounts/token/` | Obtenir un token JWT |
| GET  | `/api/accounts/me/` | Profil utilisateur |
| GET  | `/rides/api/nearby-drivers/` | Chauffeurs disponibles |
| POST | `/rides/api/toggle-availability/` | Toggle dispo chauffeur |
| POST | `/rides/api/update-location/` | Mise à jour GPS |
| POST | `/api/payments/initiate/` | Initier un paiement |
| GET  | `/api/payments/balance/` | Solde crédits |

---

## 🔌 WebSockets

| URL | Description |
|-----|-------------|
| `ws://host/ws/rides/<id>/` | Suivi temps réel d'une course |
| `ws://host/ws/driver/` | GPS chauffeur + nouvelles offres |

---

## 🎨 Design

- **Framework CSS** : Bootstrap 5.3 (dark theme)
- **Icônes** : Bootstrap Icons 1.11
- **Polices** : Syne (titres) + DM Sans (corps)
- **Palette** :
  - Primaire : `#E94560` (rouge MotoRide)
  - Secondaire : `#F5A623` (or — prix)
  - Fond : `#0D1117` (navy profond)

---

## 🚀 Déploiement production

```bash
# Collecte des fichiers statiques
python manage.py collectstatic

# Variables .env production
DEBUG=False
SECRET_KEY=<clé-très-longue>
ALLOWED_HOSTS=motoride.ht,www.motoride.ht
DATABASE_URL=postgres://user:pass@host/motoride

# Gunicorn + Nginx
gunicorn motoride.wsgi:application --workers 4 --bind 0.0.0.0:8000

# Ou avec Daphne pour WebSocket
daphne -b 0.0.0.0 -p 8000 motoride.asgi:application
```

---

## 📄 Licence

Propriétaire — MotoRide Haiti © 2025
