select
    year(f.heure_utc)                   as annee,
    r.nom_region,
    round(sum(f.nucleaire_mw), 0)       as nucleaire,
    round(sum(f.thermique_mw), 0)       as thermique,
    round(sum(f.hydraulique_mw), 0)     as hydraulique,
    round(sum(f.eolien_mw), 0)          as eolien,
    round(sum(f.solaire_mw), 0)         as solaire,
    round(sum(f.bioenergies_mw), 0)     as bioenergies
from main_marts.fct_energie_horaire as f
join main_marts.dim_region as r using (code_region)
group by 1, 2
order by 1, 2