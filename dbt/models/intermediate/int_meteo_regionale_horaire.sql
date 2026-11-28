select
    horodatage_utc      as heure_utc,
    case ville
        when 'Paris' then '11'
        when 'Lyon' then '84'
        when 'Marseille' then '93'
    end                 as code_region,
    ville,
    temperature_c,
    precipitation_mm,
    vent_kmh,
    chargement_id
from {{ ref('stg_meteo_horaire') }}