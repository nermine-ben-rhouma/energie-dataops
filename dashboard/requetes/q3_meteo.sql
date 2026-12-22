select
    r.ville_meteo,
    round(f.temperature_c, 0)           as temperature_c,
    count(*)                            as nb_heures,
    round(avg(f.consommation_mw), 0)    as consommation_moyenne_mw
from main_marts.fct_energie_horaire as f
join main_marts.dim_region as r using (code_region)
where f.temperature_c is not null
group by 1, 2
order by 1, 2