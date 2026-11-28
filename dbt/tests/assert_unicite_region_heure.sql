select code_region, heure_utc, count(*) as n
from {{ ref('fct_energie_horaire') }}
group by 1, 2
having count(*) > 1