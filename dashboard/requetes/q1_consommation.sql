select
    date_trunc('month', f.heure_utc)    as mois,
    r.nom_region,
    d.saison,
    round(avg(f.consommation_mw), 0)    as consommation_moyenne_mw
from main_marts.fct_energie_horaire as f
join main_marts.dim_region as r using (code_region)
join main_marts.dim_date as d using (date_jour)
group by 1, 2, 3
order by 1, 2