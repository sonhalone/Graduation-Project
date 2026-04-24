"""
Circuit name normalisation.

FastF1 uses different circuit_id slugs across years:
  - Older sessions: track name (e.g. "monaco", "spa", "suzuka")
  - Newer sessions: official event name (e.g. "monaco_grand_prix", "belgian_grand_prix")

Without normalisation the same physical circuit appears as two distinct
entries, breaking circuit_base_time_s feature consistency.
"""

# Maps any known alias → canonical circuit_id (the official grand prix slug)
CIRCUIT_ALIASES: dict[str, str] = {
    # Abu Dhabi
    "yas_marina":                   "abu_dhabi_grand_prix",
    "yas_marina_circuit":           "abu_dhabi_grand_prix",
    # Australia
    "albert_park":                  "australian_grand_prix",
    "albert_park_grand_prix_circuit": "australian_grand_prix",
    # Austria
    "red_bull_ring":                "austrian_grand_prix",
    # Azerbaijan
    "baku":                         "azerbaijan_grand_prix",
    "baku_city_circuit":            "azerbaijan_grand_prix",
    # Bahrain
    "bahrain":                      "bahrain_grand_prix",
    "bahrain_international_circuit": "bahrain_grand_prix",
    "sakhir":                       "bahrain_grand_prix",
    # Belgium
    "spa":                          "belgian_grand_prix",
    "spa-francorchamps":            "belgian_grand_prix",
    "circuit_de_spa-francorchamps": "belgian_grand_prix",
    # Brazil
    "interlagos":                   "são_paulo_grand_prix",
    "são_paulo":                    "são_paulo_grand_prix",
    "sao_paulo":                    "são_paulo_grand_prix",
    "autodromo_jose_carlos_pace":   "são_paulo_grand_prix",
    # Canada
    "villeneuve":                   "canadian_grand_prix",
    "circuit_gilles_villeneuve":    "canadian_grand_prix",
    # China
    "shanghai":                     "chinese_grand_prix",
    "shanghai_international_circuit": "chinese_grand_prix",
    # France
    "ricard":                       "french_grand_prix",
    "circuit_paul_ricard":          "french_grand_prix",
    # Germany
    "hockenheimring":               "german_grand_prix",
    "nurburgring":                  "german_grand_prix",
    # Hungary
    "hungaroring":                  "hungarian_grand_prix",
    # Emilia Romagna / Imola
    "imola":                        "emilia_romagna_grand_prix",
    "autodromo_enzo_e_dino_ferrari": "emilia_romagna_grand_prix",
    # Italy
    "monza":                        "italian_grand_prix",
    "autodromo_nazionale_monza":    "italian_grand_prix",
    # Japan
    "suzuka":                       "japanese_grand_prix",
    "suzuka_international_racing_course": "japanese_grand_prix",
    # Las Vegas
    "vegas":                        "las_vegas_grand_prix",
    "las_vegas":                    "las_vegas_grand_prix",
    "las_vegas_street_circuit":     "las_vegas_grand_prix",
    # Mexico
    "rodriguez":                    "mexico_city_grand_prix",
    "autodromo_hermanos_rodriguez": "mexico_city_grand_prix",
    # Miami (miami_international_autodrome — circuit slug varied by year)
    "miami_grand_prix":             "miami",
    "miami_international_autodrome": "miami",
    # Monaco
    "monaco":                       "monaco_grand_prix",
    "circuit_de_monaco":            "monaco_grand_prix",
    # Netherlands
    "zandvoort":                    "dutch_grand_prix",
    "circuit_zandvoort":            "dutch_grand_prix",
    # Portugal
    "portimao":                     "portuguese_grand_prix",
    "autodromo_internacional_do_algarve": "portuguese_grand_prix",
    # Qatar
    "losail":                       "qatar_grand_prix",
    "lusail":                       "qatar_grand_prix",
    "losail_international_circuit": "qatar_grand_prix",
    # Russia
    "sochi":                        "russian_grand_prix",
    "sochi_autodrom":               "russian_grand_prix",
    # Saudi Arabia
    "jeddah":                       "saudi_arabian_grand_prix",
    "jeddah_corniche_circuit":      "saudi_arabian_grand_prix",
    # Singapore
    "marina_bay":                   "singapore_grand_prix",
    "marina_bay_street_circuit":    "singapore_grand_prix",
    # Spain
    "catalunya":                    "spanish_grand_prix",
    "circuit_de_barcelona-catalunya": "spanish_grand_prix",
    # Turkey
    "istanbul":                     "turkish_grand_prix",
    "istanbul_park":                "turkish_grand_prix",
    # UK / Great Britain
    "silverstone":                  "british_grand_prix",
    "silverstone_circuit":          "british_grand_prix",
    # USA (COTA)
    "americas":                     "united_states_grand_prix",
    "cota":                         "united_states_grand_prix",
    "circuit_of_the_americas":      "united_states_grand_prix",
    # Mugello (2020 Tuscany GP)
    "mugello":                      "tuscan_grand_prix",
}


def normalise_circuit(circuit_id: str) -> str:
    """Return the canonical circuit_id for any known alias, or the input unchanged."""
    return CIRCUIT_ALIASES.get(circuit_id.lower(), circuit_id.lower())
