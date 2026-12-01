{{ config(
    materialized='incremental',
    incremental_strategy='delete+insert',
    unique_key=['code_region', 'heure_utc']
) }}

with jointure as (
    select
        e.code_region,
        e.heure_utc,
        cast(e.heure_utc as date)   as date_jour,
        e.nb_mesures,
        e.nb_mesures_consommation,
        e.consommation_mw,
        e.production_mw,
        e.thermique_mw,
        e.nucleaire_mw,
        e.eolien_mw,
        e.solaire_mw,
        e.hydraulique_mw,
        e.bioenergies_mw,
        e.pompage_mw,
        e.echanges_physiques_mw,
        m.temperature_c,
        m.precipitation_mm,
        m.vent_kmh,
        greatest(
            cast(e.chargement_id as double),
            coalesce(cast(m.chargement_id as double), 0)
        )                           as chargement_ts
    from {{ ref('int_eco2mix_regional_horaire') }} as e
    left join {{ ref('int_meteo_regionale_horaire') }} as m
        on e.code_region = m.code_region
        and e.heure_utc = m.heure_utc
)

select *
from jointure
{% if is_incremental() %}
-- uniquement les lignes issues d'un chargement plus récent
where chargement_ts > (select coalesce(max(chargement_ts), 0) from {{ this }})
{% endif %}