{{ config(severity='warn') }}

-- 48 mesures attendues par jour et par région
select code_region, date_jour, sum(nb_mesures_consommation) as nb
from {{ ref('fct_energie_horaire') }}
group by 1, 2
having sum(nb_mesures_consommation) < 48