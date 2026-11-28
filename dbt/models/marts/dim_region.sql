select
    code_region,
    max(nom_region)         as nom_region,
    case code_region
        when '11' then 'Paris'
        when '84' then 'Lyon'
        when '93' then 'Marseille'
    end                     as ville_meteo,
    code_region in ('11', '84', '93') as a_meteo
from {{ ref('int_eco2mix_regional_horaire') }}
group by code_region