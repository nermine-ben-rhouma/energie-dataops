with jours as (
    select distinct cast(heure_utc as date) as date_jour
    from {{ ref('int_eco2mix_regional_horaire') }}
)

select
    date_jour,
    year(date_jour)             as annee,
    month(date_jour)            as mois,
    day(date_jour)              as jour,
    isodow(date_jour)           as jour_semaine,
    isodow(date_jour) in (6, 7) as est_weekend,
    case
        when month(date_jour) in (12, 1, 2) then 'hiver'
        when month(date_jour) in (3, 4, 5) then 'printemps'
        when month(date_jour) in (6, 7, 8) then 'ete'
        else 'automne'
    end                         as saison
from jours