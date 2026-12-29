[Click Open to live Dashboard](https://uzair-ahmad-khan.github.io/Global-Wildlife-Conservation-Analytics/wildlife-dashboard.html)
# Global Wildlife Conservation Analytics
National animals of 24 countries: IUCN status, trends and sourced population estimates.

**Stack:** Python, Pandas, Excel (openpyxl), MySQL, HTML/CSS/JavaScript

## Run
    pip install -r requirements.txt
    python pipeline.py            # add --gbif for GBIF occurrence counts
    mysql -u root -p < sql/wildlife.sql
Then open `dashboard/index.html`.

## Process
1. **Collect:** record each figure in `data/` with year, area and source link.
2. **Clean and validate:** `pipeline.py` removes duplicates and rejects unsourced rows.
3. **Explore:** `reports/wildlife_report.xlsx` has the data, category counts and a chart.
4. **Query:** `sql/wildlife.sql` builds the database and answers three questions.
5. **Visualise:** the dashboard filters by category, trend and name.

## Add a country
Add a row to `data/species.csv`, add its estimates to `data/population.csv`, rerun.

## Limitations
- Estimates differ in method, year and area. Do not total or rank across species.
- Some figures come from secondary reports; verify against the original survey.
- IUCN categories are global, while most counts are national or local.
- Nine countries have no verified estimate yet, and their IUCN statuses need checking.
- Recheck every IUCN status at iucnredlist.org before publishing (tiger and bald eagle especially).
- GBIF occurrence records are not population counts.
