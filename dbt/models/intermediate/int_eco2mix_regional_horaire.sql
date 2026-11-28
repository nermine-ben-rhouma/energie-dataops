with horaire as (
    select
        date_trunc('hour', horodatage_utc)  as heure_utc,
        code_region,
        max(nom_region)                     as nom_region,
        count(*)                            as nb_mesures,
        count(consommation_mw)              as nb_mesures_consommation,
        avg(consommation_mw)                as consommation_mw,
        avg(thermique_mw)                   as thermique_mw,
        avg(nucleaire_mw)                   as nucleaire_mw,
        avg(eolien_mw)                      as eolien_mw,
        avg(solaire_mw)                     as solaire_mw,
        avg(hydraulique_mw)                 as hydraulique_mw,
        avg(bioenergies_mw)                 as bioenergies_mw,
        avg(pompage_mw)                     as pompage_mw,
        avg(echanges_physiques_mw)          as echanges_physiques_mw,
        max(chargement_id)                  as chargement_id
        from {{ ref('stg_eco2mix_regional') }} as s
    where not exists (
        select 1
        from {{ ref('qua_mesures_rejetees') }} as q
        where q.source = 'eco2mix_regional'
            and q.cle = s.code_region
            and q.horodatage_utc = s.horodatage_utc
    )
        group by 1, 2
)

select
    *,
    -- null si aucune filière n'est renseignée ; le pompage est exclu
    case
        when coalesce(thermique_mw, nucleaire_mw, eolien_mw,
                      solaire_mw, hydraulique_mw, bioenergies_mw) is not null
        then coalesce(thermique_mw, 0) + coalesce(nucleaire_mw, 0)
           + coalesce(eolien_mw, 0) + coalesce(solaire_mw, 0)
           + coalesce(hydraulique_mw, 0) + coalesce(bioenergies_mw, 0)
    end as production_mw
from horaire