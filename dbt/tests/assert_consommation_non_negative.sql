select code_region, heure_utc, consommation_mw
from {{ ref('fct_energie_horaire') }}
where consommation_mw < 0