with regional as (
    select
        'eco2mix_regional'  as source,
        code_region         as cle,
        horodatage_utc,
        case
            when consommation_mw is null then 'consommation_manquante'
            when consommation_mw < 0 then 'consommation_negative'
        end                 as motif,
        chargement_id
    from {{ ref('stg_eco2mix_regional') }}
),

nationale as (
    select
        'eco2mix_national'  as source,
        'France'            as cle,
        horodatage_utc,
        case
            when consommation_mw is null then 'consommation_manquante'
            when consommation_mw < 0 then 'consommation_negative'
            when consommation_mw > 150000 then 'consommation_aberrante'
        end                 as motif,
        chargement_id
    from {{ ref('stg_eco2mix_national') }}
),

meteo as (
    select
        'meteo_horaire'     as source,
        ville               as cle,
        horodatage_utc,
        case
            when temperature_c is null then 'temperature_manquante'
            when temperature_c not between -40 and 55 then 'temperature_aberrante'
            when precipitation_mm < 0 then 'precipitation_negative'
            when vent_kmh < 0 then 'vent_negatif'
        end                 as motif,
        chargement_id
    from {{ ref('stg_meteo_horaire') }}
),

toutes as (
    select * from regional
    union all
    select * from nationale
    union all
    select * from meteo
)

select * from toutes
where motif is not null