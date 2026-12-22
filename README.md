# Germany Solar Power Dashboard (Power BI)

A one-page Power BI report on German solar power, electricity demand and wholesale prices, built on two years of hourly public data (2024 and 2025). Personal portfolio project.

![Dashboard](images/dashboard.png)

## Questions
Solar output in Germany changes by hour and season. This report helps an energy analyst answer four questions:

1. How did solar generation change from 2024 to 2025?
2. What share of electricity demand did solar cover?
3. Which months and hours are strongest and weakest?
4. Are prices lower, or negative, when solar output is high?

## Findings
1. **Solar grew strongly in 2025.** Generation rose by 16.8%, from 63.1 to 73.8 million MWh, and its share of electricity demand rose from 13.6% to 15.8%. March to June brought 72% of the growth. Growth was not the same every month: July was 2.7% lower than in 2024.
2. **Solar depends heavily on the season.** In June 2025 solar covered 29.9% of demand, but only 3.6% in December. June generation was about seven times higher than December, so other sources are needed in winter.
3. **Prices were much lower in hours with high solar output.** In 2025, hours with at least 20,000 MWh of solar had an average price of 31 €/MWh, compared with more than 100 €/MWh in the other hours. These hours were 19% of the year but had 82% of all negative price hours. This shows a link, not proof of cause, because demand and wind also affect prices.

| | 2024 | 2025 |
|---|---|---|
| Solar generation (MWh) | 63,148,433 | 73,783,830 |
| Consumption (MWh) | 465,502,858 | 465,817,683 |
| Solar share of consumption | 13.57% | 15.84% |
| Average price (€/MWh) | 78.51 | 89.32 |
| Hours with a negative price | 457 | 573 |

## Data
- **Source:** Bundesnetzagentur | SMARD.de, licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [SMARD data use page](https://www.smard.de/en/datennutzung).
- **Period:** 1 January 2024 to 31 December 2025, hourly (17,544 hours).
- **Files:** actual generation by source, actual consumption (grid load), and day-ahead wholesale prices for Germany/Luxembourg.

## Data model
A star schema with three fact tables and two dimension tables.

![Data model](images/data_model.png)

| Table | Content |
|---|---|
| FactGeneration | MWh per hour and energy source (193,692 rows) |
| FactConsumption | MWh per hour (17,544 rows) |
| FactPrice | Price in €/MWh per hour (17,544 rows) |
| DimDateTime | One row per hour, with date, year, month and hour |
| DimSource | 12 energy sources with a category |

**Why HourID and not the timestamp?** When the clocks change in October, one hour appears twice, so the time is not unique. HourID runs from 1 to 17,544 and always is.

## Cleaning steps (Power Query)
- Replaced the missing-value sign `-` with null.
- Set dates and numbers with the German locale. The automatic US setting read `43,06` as `4306` and swapped day and month.
- Unpivoted the 12 source columns into rows.
- Added HourID to each table, then moved all date columns to DimDateTime.

## Main measures (DAX)
```DAX
Solar MWh =
CALCULATE ( SUM ( FactGeneration[MWh] ), DimSource[Source] = "Photovoltaik" )

Solar Share % = DIVIDE ( [Solar MWh], [Consumption MWh] )

Solar MWh PY =
VAR y = SELECTEDVALUE ( DimDateTime[Year] )
RETURN CALCULATE ( [Solar MWh], DimDateTime[Year] = y - 1 )

Solar YoY % =
IF ( NOT ISBLANK ( [Solar MWh PY] ),
     DIVIDE ( [Solar MWh] - [Solar MWh PY], [Solar MWh PY] ) )

Negative Price Hours =
COUNTROWS ( FILTER ( FactPrice, FactPrice[PriceEUR] < 0 ) )
```

## Quality checks
- Each file has 17,544 rows, and start times are in the same order in all three files.
- Yearly totals in Power BI match a separate Python check (`scripts/check_data.py`).
- Clock changes are correct: 23 hours in March and 25 in October, in both years.
- Nuclear power (Kernenergie) has 16,836 missing hours and 708 hours with the value 0.

## Limits
- SMARD generation covers electricity fed into the public grid. It leaves out industrial networks and the railway network, and solar power that households use directly is not visible.
- Part of the solar data is based on estimates and forecasts, not only on measurements.
- 2024 was a leap year, so it has one more day than 2025.
- High solar and low prices happen together, but this alone does not prove cause.

## How to open it
1. Download this repository and open the `germany_solar` file in `report/` with Power BI Desktop (free, Windows).
2. If you refresh the data, first change the file paths under **Transform data > Data source settings** to your own `data/raw` folder.
3. Optional check: `pip install pandas`, then `python scripts/check_data.py`.
