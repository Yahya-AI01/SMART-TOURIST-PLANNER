# core/cost_function.py
"""
Fonction de coût globale du projet.
Combine distance, durée, budget et pénalité de préférences.
"""


def normalize(value, scale):
    """
    Ramène une valeur positive dans [0, 1] en la divisant par un maximum.

    Exemple : normalize(250, 2000) = 0.125
    """
    if scale <= 0:
        return 0.0
    return min(max(float(value) / scale, 0.0), 1.0)


def itinerary_cost(
    distance_km,
    duration_hours,
    budget_mad,
    preference_penalty=0,
    weights=(0.30, 0.25, 0.35, 0.10),
    scales=(2000, 40, 10000),
):
    """
    Calcule un coût pondéré entre 0 et 1.

    Paramètres
    ----------
    distance_km : float
        Distance totale du circuit.
    duration_hours : float
        Durée totale en heures.
    budget_mad : float
        Budget estimé en dirhams.
    preference_penalty : float
        Pénalité [0,1] pour préférences non respectées.
    weights : tuple
        Poids (distance, durée, budget, préférences). Doit sommer à 1.
    scales : tuple
        Maxima de normalisation (2000 km, 40 h, 10 000 MAD).

    Retour
    ------
    float
        Coût pondéré dans [0, 1].
    """
    # Vérification : les poids doivent sommer à 1
    if abs(sum(weights) - 1) > 1e-8:
        raise ValueError("Les poids doivent totaliser 1.")

    # Normalisation de chaque critère
    vals = (
        normalize(distance_km, scales[0]),
        normalize(duration_hours, scales[1]),
        normalize(budget_mad, scales[2]),
        min(max(preference_penalty, 0), 1),
    )

    # Somme pondérée
    return sum(w * v for w, v in zip(weights, vals))