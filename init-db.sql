CREATE DATABASE db_utilisateurs;
CREATE DATABASE db_catalogue;
CREATE DATABASE db_commande;

\connect db_catalogue

DROP TABLE IF EXISTS articles;
 
CREATE TABLE articles (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(255)   NOT NULL,
    category    VARCHAR(100)   NOT NULL,
    price       NUMERIC(10, 2) NOT NULL CHECK (price >= 0),
    description TEXT,
    image_url   TEXT,
    photos      TEXT[]         DEFAULT '{}',
    extra_info  JSONB          DEFAULT '{}',
    featured    BOOLEAN        DEFAULT FALSE,
    created_at  TIMESTAMP      DEFAULT NOW()
);
 
CREATE INDEX idx_articles_name     ON articles (name);
CREATE INDEX idx_articles_price    ON articles (price);
CREATE INDEX idx_articles_category ON articles (category);
CREATE INDEX idx_articles_featured ON articles (featured);
 
 
-- Données de test (Mises à jour avec images locales)
 
INSERT INTO articles (name, category, price, description, image_url, photos, extra_info, featured)
VALUES
  (
    'Casque Audio Pro',
    'Électronique',
    89.99,
    'Casque audio haute fidélité avec réduction de bruit active.',
    '/images/casque-audio-1.jpg',
    ARRAY['/images/casque-audio-1.jpg', '/images/casque-audio-2.jpg'],
    '{"couleur": "Noir", "connectivite": "Bluetooth 5.0", "autonomie_h": 30}',
    TRUE
  ),
  (
    'Chaise de Bureau Ergonomique',
    'Mobilier',
    249.99,
    'Chaise réglable en hauteur avec support lombaire intégré.',
    '/images/chaise-de-bureau-ergonomique.jpg',
    ARRAY['/images/chaise-de-bureau-ergonomique.jpg'],
    '{"couleur": "Gris", "matiere": "Mesh", "poids_max_kg": 120}',
    TRUE
  ),
  (
    'Tapis de Yoga',
    'Sport',
    34.50,
    'Tapis antidérapant 6mm, idéal pour le yoga et le pilates.',
    '/images/tapis-de-yoga.jpg',
    ARRAY['/images/tapis-de-yoga.jpg'],
    '{"dimensions_cm": "183x61", "epaisseur_mm": 6, "couleur": "Violet"}',
    FALSE
  ),
  (
    'Bouteille Isotherme',
    'Cuisine',
    22.00,
    'Garde vos boissons froides 24h ou chaudes 12h.',
    '/images/bouteille-isotherme.jpg',
    ARRAY['/images/bouteille-isotherme.jpg'],
    '{"capacite_ml": 500, "matiere": "Inox", "couleur": "Bleu"}',
    TRUE
  ),
  (
    'Lampe de Bureau LED',
    'Électronique',
    45.00,
    'Lampe tactile avec 3 niveaux de luminosité et port USB.',
    '/images/lampe-de-bureau-led.jpg',
    ARRAY['/images/lampe-de-bureau-led.jpg'],
    '{"puissance_w": 12, "couleur_lumiere": "Blanc chaud/froid", "port_usb": true}',
    FALSE
  ),
  (
    'Smartphone X-Pro',
    'Électronique',
    899.00,
    'Le dernier smartphone avec un écran OLED 6.7 pouces et 256 Go de stockage.',
    '/images/smartphone.jpg',
    ARRAY['/images/smartphone.jpg'],
    '{"stockage_gb": 256, "ram_gb": 8, "os": "Android 14", "couleur": "Argent"}',
    TRUE
  ),
  (
    'Clavier Mécanique Gamer',
    'Électronique',
    129.99,
    'Clavier mécanique avec switches rouges et rétroéclairage RGB personnalisable.',
    '/images/clavier.jpg',
    ARRAY['/images/clavier.jpg'],
    '{"switches": "Red", "layout": "AZERTY", "rgb": true}',
    FALSE
  ),
  (
    'Bureau Assis-Debout',
    'Mobilier',
    399.00,
    'Bureau motorisé réglable en hauteur, plateau en bambou véritable.',
    '/images/bureau.jpg',
    ARRAY['/images/bureau.jpg'],
    '{"hauteur_max_cm": 125, "hauteur_min_cm": 72, "charge_max_kg": 80, "matiere": "Bambou"}',
    TRUE
  ),
  (
    'Machine à Café Automatique',
    'Cuisine',
    450.00,
    'Machine à expresso avec broyeur à grains intégré et buse vapeur.',
    '/images/machine-a-cafe.jpg',
    ARRAY['/images/machine-a-cafe.jpg'],
    '{"pression_bars": 15, "capacite_eau_l": 1.8, "couleur": "Noir mat"}',
    TRUE
  ),
  (
    'Set de Couteaux de Chef',
    'Cuisine',
    85.50,
    'Bloc en bois incluant 5 couteaux en acier inoxydable japonais.',
    '/images/couteau.jpg',
    ARRAY['/images/couteau.jpg'],
    '{"nombre_pieces": 6, "matiere_lame": "Acier Inoxydable", "lavage_main_recommande": true}',
    FALSE
  ),
  (
    'Haltères Réglables (Set)',
    'Sport',
    159.00,
    'Paire d''haltères ajustables de 2.5 kg à 24 kg d''un simple clic.',
    '/images/haltere.jpg',
    ARRAY['/images/haltere.jpg'],
    '{"poids_max_kg": 24, "poids_min_kg": 2.5, "vendu_par": "Paire"}',
    TRUE
  ),
  (
    'Montre Connectée Sport',
    'Électronique',
    199.99,
    'Montre GPS avec suivi du rythme cardiaque et de l''oxygène sanguin.',
    '/images/montre-connecte.jpg',
    ARRAY['/images/montre-connecte.jpg'],
    '{"etancheite_atm": 5, "autonomie_jours": 14, "gps_integre": true}',
    TRUE
  ),
  (
    'Baskets de Running Vitesse',
    'Vêtements',
    120.00,
    'Chaussures de course légères avec un excellent amorti pour le marathon.',
    '/images/chaussure.jpg',
    ARRAY['/images/chaussure.jpg'],
    '{"pointures_dispo": [40, 41, 42, 43, 44], "drop_mm": 8, "poids_g": 250}',
    FALSE
  ),
  (
    'T-shirt en Coton Bio',
    'Vêtements',
    19.99,
    'T-shirt basique et confortable, 100% coton issu de l''agriculture biologique.',
    '/images/t-shirt.jpg',
    ARRAY['/images/t-shirt.jpg'],
    '{"tailles_dispo": ["S", "M", "L", "XL"], "couleur": "Blanc", "matiere": "Coton Bio"}',
    FALSE
  ),
  (
    'Veste Imperméable Randonnée',
    'Vêtements',
    110.00,
    'Veste hardshell coupe-vent et imperméable pour vos sorties en montagne.',
    '/images/impermeable.jpg',
    ARRAY['/images/impermeable.jpg'],
    '{"impermeabilite_schmerber": 10000, "respirabilite": true, "couleur": "Khaki"}',
    TRUE
  ),
  (
    'Barbecue au Gaz 3 Brûleurs',
    'Jardin',
    349.00,
    'Barbecue avec grilles en fonte, thermomètre intégré et tablettes latérales.',
    '/images/bbq.png',
    ARRAY['/images/bbq.png'],
    '{"puissance_kw": 9.6, "surface_cuisson_cm": "60x45", "allumage_piezo": true}',
    TRUE
  ),
  (
    'Tondeuse Électrique Sans Fil',
    'Jardin',
    229.50,
    'Tondeuse à batterie 36V, largeur de coupe 38cm pour jardins moyens.',
    '/images/tondeuse.png',
    ARRAY['/images/tondeuse.png'],
    '{"largeur_coupe_cm": 38, "capacite_bac_l": 40, "batterie_incluse": true}',
    FALSE
  ),
  (
    'Canapé 3 Places Velours',
    'Mobilier',
    599.00,
    'Canapé confortable au design vintage avec revêtement en velours bleu nuit.',
    '/images/canape.png',
    ARRAY['/images/canape.png'],
    '{"places": 3, "matiere": "Velours", "couleur": "Bleu Nuit", "dimensions_cm": "210x90x85"}',
    TRUE
  ),
  (
    'Souris Ergonomique Verticale',
    'Électronique',
    39.99,
    'Souris sans fil conçue pour prévenir les TMS (Troubles Musculo-Squelettiques).',
    '/images/souris.png',
    ARRAY['/images/souris.png'],
    '{"dpi_max": 3200, "sans_fil": true, "gaucher": false}',
    FALSE
  ),
  (
    'Sac à Dos de Randonnée 50L',
    'Sport',
    95.00,
    'Sac à dos robuste avec armature légère, housse de pluie intégrée et multiples poches.',
    '/images/sac.jpg',
    ARRAY['/images/sac.jpg'],
    '{"volume_l": 50, "poids_vide_kg": 1.4, "housse_pluie": true}',
    FALSE
  ),
  (
    'Plante d''Intérieur Monstera',
    'Jardin',
    45.00,
    'Monstera Deliciosa en pot de 21cm, idéale pour décorer votre intérieur.',
    '/images/plante.png',
    ARRAY['/images/plante.png'],
    '{"hauteur_cm": 80, "lumiere": "Indirecte", "frequence_arrosage": "Hebdomadaire"}',
    FALSE
  ),
  (
    'Liseuse Numérique 8"',
    'Électronique',
    159.99,
    'Écran e-ink haute résolution avec éclairage chaud ajustable.',
    '/images/liseuse.jpg',
    ARRAY['/images/liseuse.jpg'],
    '{"stockage_gb": 32, "taille_ecran_pouces": 8, "etanche": true}',
    TRUE
  ),
  (
    'Poêle en Fonte Émaillée',
    'Cuisine',
    65.00,
    'Poêle robuste de 28cm de diamètre, compatible tous feux dont induction.',
    '/images/poele.png',
    ARRAY['/images/poele.png'],
    '{"diametre_cm": 28, "matiere": "Fonte Émaillée", "compatible_induction": true}',
    FALSE
  ),
  (
    'Écran PC Ultra-Wide 34"',
    'Électronique',
    499.00,
    'Écran incurvé au format 21:9, résolution WQHD pour une immersion totale.',
    '/images/ecran.jpg',
    ARRAY['/images/ecran.jpg'],
    '{"resolution": "3440x1440p", "taux_rafraichissement_hz": 144, "dalle": "VA"}',
    TRUE
  ),
  (
    'Corde à Sauter Connectée',
    'Sport',
    29.90,
    'Compte vos sauts et calories brûlées, se synchronise avec votre smartphone.',
    '/images/corde.jpg',
    ARRAY['/images/corde.jpg'],
    '{"longueur_reglable": true, "connexion": "Bluetooth", "batterie_rechargeable": true}',
    FALSE
  );