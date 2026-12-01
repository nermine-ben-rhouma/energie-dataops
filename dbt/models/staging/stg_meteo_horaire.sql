select
    heure                           as horodatage_utc,
    ville,
    temperature_2m                  as temperature_c,
    precipitation                   as precipitation_mm,
    wind_speed_10m                  as vent_kmh,
    _dlt_load_id                    as chargement_id
from {{ source('raw', 'meteo_horaire') }}