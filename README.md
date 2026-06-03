# Höganäs Skolmåltidsanalys 2025

Interaktiv BI-dashboard för Höganäs kommuns skolmåltidsanalys 2025.

## Innehåll

- **Översikt** — KPI-kort, svinnkarta, prioriterade åtgärder
- **Svinnanalys** — Svinn per enhet, tallrikssvinn per verksamhetstyp, datakvalitetsflaggor
- **Beställningsprecision** — Överbeställning per enhet med tröskellinjer
- **Inköp & ekonomi** — Svinnkostnadsscenario och inköpskoncentration
- **Avtalstrohet** — Andel inköp utanför avtal per enhet
- **Datakvalitet** — Kända dataproblem och källförteckning

## Kör lokalt

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Hosta på Streamlit Community Cloud

1. Forka eller klona detta repo
2. Gå till [share.streamlit.io](https://share.streamlit.io)
3. Välj detta repo och `app.py` som main file
4. Klicka Deploy

## Datakällor

Alla siffror baseras på verifierade analysdata från Höganäs kommuns interna Excel-underlag 2025.
Se sidan **Datakvalitet** i appen för fullständig källförteckning (D1–D9).

## Notering

Siffror markerade som *indikativa* eller *scenariobaserade* ska inte användas som beslutsunderlag
utan vidare verifiering. Se metodnoter i respektive diagram.
