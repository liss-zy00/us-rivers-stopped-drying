# US rivers that stopped running dry: did the water stay?

**Mostly yes. In the United States, 93 river gauges ran dry in at least three years up to 1994 and never from 1995 to 2015. We checked the next ten years, which played no part in picking them. Of the 86 with enough new data, 75 did not run dry once from 2016 to 2025. They are more common in the north, below large dams and below large wastewater plants, so water that stays is not always a sign of a healthier river.**

![Share of rivers that ran dry each year](figures/rivers.png)

*The drop at 1995 comes from how the rivers were picked. The test is the blue line in the shaded years. "Dry" here means a day with less than 5 litres per second.*

Earlier work showed that the north of the country is getting wetter and the south drier. Here we follow the single rivers that crossed the line, and see in new data whether the change held.

## Findings

**1. The change held.** Share of years with at least one dry day:

| Rivers | Gauges | 1970-1994 | 1995-2015 | 2016-2025 |
|---|---|---|---|---|
| **Stopped running dry** | **86** | **26 %** | none (how they were picked) | **2 %** |
| Started to run dry | 46 | none (how they were picked) | 27 % | 23 % |
| Dry years in both periods | 273 | 57 % | 57 % | 55 % |

The rule was written before the download: the fall had to be at least twice as strong as in the rivers with dry years in both periods. It was about 11 times as strong (ratio 0.09, 95 % range 0.03 to 0.16).

**2. It is not that they were almost never dry before.** Rivers that used to be dry equally often:

| Dry years in 1970-1994 | Stopped: 2016-2025 | Both periods: 2016-2025 |
|---|---|---|
| 10 to 20 % | 2 % | 22 % |
| 20 to 40 % | 1 % | 30 % |
| 40 % or more | 6 % | 71 % |

**3. In most, it is not a trickle.** In a typical new year, the lowest day of the middle river carries 190 litres per second. Only one of the 86 is typically below 5.

**4. The other direction also held.** Of 46 rivers that had started to run dry, 31 ran dry again in the new years.

**5. What goes with it.** This part was done after seeing the result. It shows what comes together, not the cause.

| | Stopped | Both periods | Odds, all counted together |
|---|---|---|---|
| North of 43° N | 33 % | 11 % | **5.4 times** [2.6; 11.0] |
| Dams that hold 50,000 m³ per km² or more | 38 % | 21 % | **2.4 times** [1.3; 4.3] |
| Large wastewater plant upstream | 39 % | 17 % | **2.4 times** [1.3; 4.4] |
| Urban land 20 % or more | 13 % | 10 % | 2.6 times [0.9; 6.8] |
| Rain, for each 5 % more | | | 1.3 times [1.0; 1.7] |

27 of the 86 are in the northern plains, many of them in the Dakotas and Minnesota.

**If you use these rivers to show that rivers are recovering, check for dams and wastewater first.**

**6. The dates do not point to dams as the cause.** Added on 2 January 2027. If a dam ended the dry years, it should have been finished shortly before the last one. We looked at 113 gauges, from any decade since 1950, that used to run dry often and then did not for at least 12 years. In 50 of them the largest dam upstream can hold more than 10 % of a year's flow. That dam was finished between six years before and one year after the last dry year in 10 of the 50 (20 %). Shuffling the dates between rivers gives 14 %, and a gap that size comes up by chance 12 % of the time. The rule was written before seeing the dates. With only 50 rivers, a modest effect could be missed. The dam counts we built match the ones in GAGES-II (correlation 0.999).

### What did not come out clean

- **Eleven rivers ran dry again:** six of them in one year only, three in 2 of 10 years, the North Fork Kaukonahua in Hawaii in 3, and Cucamonga Creek in 5.
- **We changed the cut for "dry" after the first run.** GSIM is rounded to 0.01 m³/s, so its zero is anything under 0.005. At first we used a stricter zero, 0.02 ft³/s, in the new years. That was not a fair comparison. With that cut, 81 of the 86 had no zero.
- **Dams and wastewater are also common in the rivers that started to run dry** (31 % and 36 %). Rivers changed by people move both ways.
- **Outside the United States we cannot say.** In the world, 125 gauges stopped and 85 started. When the calendar of all the gauges is moved together, a difference that large comes up in 80 % of the positions. In the United States it is 93 against 47, and 15 %. So we do not claim that more rivers are stopping than starting.

## How it works

1. **Groups:** yearly minimum flow from GSIM, up to 2015. A year counts with 330 days or more, and a gauge with 12 or more good years on each side of 1995. "Stopped" has dry days in three or more years before and none after. "Started" is the reverse. "Both" has dry years on both sides, three or more in all; we drew 300 of 823.
2. **New years:** daily flow from the USGS, 2016 to 2025. A gauge counts with 7 or more good years.
3. **Dry:** at least one day with a mean flow under 0.005 m³/s (5 litres per second). That is what a zero means in GSIM, and we use the same cut in the USGS data.
4. **Ranges:** the gauges are drawn again in squares of 2 degrees, because close rivers share the weather.

**A second check**, with separate code, gives the same counts. At 104 gauges we also took the new years from two USGS services: they differ in 58 of 378,330 days. And at 33 gauges we compared GSIM with the USGS in the same years, 2006 to 2015: with the cut of 5 litres per second, dry and not dry agree in all 287 gauge-years.

## Find what you need

| You want | Go to |
|---|---|
| The gauges: place, group, dry years, flow | [`results/gauges.csv`](results/gauges.csv) |
| The test | [`results/test.txt`](results/test.txt) |
| Dams, wastewater, rain | [`results/drivers.txt`](results/drivers.txt) |
| Dates of dams against the last dry year | [`results/dam_years.txt`](results/dam_years.txt) |
| How much could be chance, by country | [`results/chance_shared.txt`](results/chance_shared.txt) |

## Reproduce

Put these in `data/`: `GSIM_metadata.zip` from [GSIM part 1](https://doi.org/10.1594/PANGAEA.887477), `GSIM_indices.zip` from [GSIM part 2](https://doi.org/10.1594/PANGAEA.887470) and `basinchar_and_report_sept_2011.zip` from [GAGES-II](https://doi.org/10.5066/P96CPHOT).

```bash
pip install numpy pandas matplotlib pyarrow
python code/s1_years.py
python code/s2_groups.py
python code/s3_download.py   # the service stops you after about 150 gauges: wait and run it again
python code/s4_test.py
python code/s5_drivers.py
python code/s6_figure.py
python code/second_check.py
```

## What was known before

- [Zipper et al. 2021](https://doi.org/10.1088/1748-9326/ac14ec) measured trends in dry days at 540 US gauges from 1979 to 2018. They found more drying in the south and fewer dry days in the northern plains. Dams and water use did not stand out as drivers there. They looked at trends in all rivers with dry days; we look only at rivers that crossed the line.
- [Carlson et al. 2024](https://doi.org/10.1002/fee.2737) looked for sudden changes in dry days in rivers without dams in Mediterranean climates, and mostly found drying.
- We searched the web, Crossref, Zenodo, arXiv and GitHub on 1 January 2027 and did not find a follow-up, in new years, of the gauges that stopped running dry.

## Limits

- Independent work, not peer reviewed.
- **The cause is still open.** The dates of dams gave no proof (finding 6), and we had no dates for wastewater plants. GAGES-II describes dams, wastewater and land up to about 2009, and rain up to 2009.
- The 93 were picked for 21 years without a dry day, so they are the clearest cases, not a sample of all rivers.
- One dry day is enough to mark a year, and 5 litres per second is not a dry bed. A zero can also come from ice, from a gate that was closed, or from the instrument.
- We used the daily means that the USGS gives on request. 22 of the 440 gauges have no good year of flow data in 2016-2025, and 13 more have fewer than 7.
- Gauges are mostly on larger rivers. Small creeks are missing.
- The newest USGS values can still be revised.

## Cite and reuse

See [`CITATION.cff`](CITATION.cff). Please also cite the data: [Do et al. 2018](https://doi.org/10.5194/essd-10-765-2018) and [Gudmundsson et al. 2018](https://doi.org/10.5194/essd-10-787-2018) for GSIM, the [USGS water data](https://waterdata.usgs.gov/), and [GAGES-II](https://doi.org/10.5066/P96CPHOT). The source files are not copied here. Code under the [MIT licence](LICENSE). This project is not connected to the USGS.
