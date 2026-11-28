select
    date_heure                      as horodatage_utc,
    code_insee_region               as code_region,
    libelle_region                  as nom_region,
    nature,
    consommation                    as consommation_mw,
    thermique                       as thermique_mw,
    nucleaire                       as nucleaire_mw,
    eolien                          as eolien_mw,
    solaire                         as solaire_mw,
    hydraulique                     as hydraulique_mw,
    pompage                         as pompage_mw,
    bioenergies                     as bioenergies_mw,
    ech_physiques                   as echanges_physiques_mw,
    _dlt_load_id                    as chargement_id
from {{ source('raw', 'eco2mix_regional') }}