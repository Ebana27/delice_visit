# DELICE VISIT

**Plus qu’une visite, une expérience.** Une vitrine statique en français pour présenter des idées d’excursions en République du Congo, les produits de démonstration Delice Visit et un contact WhatsApp.

## Aperçu local

Aucun outil JavaScript ni dépendance n’est nécessaire. Depuis la racine du projet :

```bash
python3 -m http.server 8000
```

Puis ouvrir `http://localhost:8000`.

## Vérifications et CI

Une GitHub Action se déclenche sur les pull requests vers `main`, les poussées vers `main` et les tags `v*`. Elle vérifie les liens, ancres et ressources locales, les formulaires de démonstration ainsi que l’absence de JavaScript. La même vérification peut être exécutée localement, sans dépendance externe :

```bash
python3 scripts/check_site.py
```

## Pages principales

- `index.html` — accueil, destinations en vedette, produits, cartes promotionnelles et appel au contact.
- `src/pages/destinations.html` — six sites touristiques avec liens vers des pages institutionnelles ou des gestionnaires.
- `src/pages/decouvrir.html` — présentation du Congo.
- `src/pages/contact.html` — formulaire de contact de démonstration, sans envoi ni stockage.
- `src/pages/form_payments.html` — demande d’article simulée. Aucun paiement ni aucune donnée bancaire ne sont collectés.
- `src/pages/contact-success.html` et `src/pages/order-success.html` — pages de confirmation de démonstration.

## À confirmer avant une mise en ligne commerciale

Les coordonnées WhatsApp `+242 06 775 60 84` ont été fournies par le propriétaire du projet. L’adresse `contact@delicevisit.cg`, les comptes sociaux, le coupon `CERISE10`, le pourcentage de remise, les produits et leurs prix sont des propositions à valider/remplacer. Les liens de profils sociaux sont des emplacements de démonstration.

Les cartes d’excursions ne promettent ni disponibilité ni réservation. Confirmer les ouvertures, transports, accès, horaires, tarifs et opérateurs directement avec les gestionnaires avant tout départ. Les photos et crédits locaux sont documentés dans `assets/images/tourism/credits.md`.

**JavaScript est volontairement absent du site.** Le formulaire de contact et le parcours produit vérifient les champs requis dans le navigateur, puis vont vers une page de confirmation; ils ne transmettent et n’enregistrent aucune donnée. Les formes ne doivent donc pas être présentées comme un service de contact ou de commande opérationnel.
