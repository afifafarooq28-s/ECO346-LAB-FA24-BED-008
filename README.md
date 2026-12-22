# ECO346-LAB-FA24-BED-008

**Course:** ECO346 – Data Visualization  
**Student:** Afifa Farooq  
**Registration:** FA24-BED-008  
**Focus country:** Armenia (ARM)  
**Focus district:** D. I. Khan

## Part II: Code Extensions

### Q13. World change – W2 (Robinson projection)

I redrew my Assignment 3 map of 2023 remittances in Robinson (ESRI:54030) beside Equal Earth (EPSG:8857), with the same palette and colour scale. Antarctica is excluded.

| Result | Value |
|---|---:|
| Africa’s share of area in Robinson | 19.25% (Equal Earth: 22.18%) |
| Europe’s share of area in Robinson | 20.69% (Equal Earth: 17.08%) |
| Armenia’s area, Robinson / Equal Earth | 0.98 |

**Prediction vs result:** I predicted Africa’s share would fall. This was correct: it fell from 22.18% to 19.25%, because Robinson is not equal-area and enlarges higher latitudes. I predicted Armenia would be larger. This was wrong: the ratio is 0.98. Armenia is near 40°N, where Robinson changes area very little; strong enlargement occurs much farther north. The Chapter 7 idea is projection distortion: Robinson is a compromise projection that gives up equal area, while Equal Earth preserves it.

![Equal Earth and Robinson](figures/q13_equal_earth_vs_robinson.svg)

### Q14. District change – D2 (seven Fisher–Jenks classes)

I redrew my Assignment 4 map of foreign remittances (weighted shares) with seven classes beside the five-class version.

| Result | Value |
|---|---|
| Five-class breaks (upper bounds, %) | 2.75, 8.39, 15.84, 25.89, 37.68 |
| Seven-class breaks (upper bounds, %) | 1.46, 4.16, 9.57, 15.84, 23.79, 30.03, 37.68 |
| D. I. Khan’s share | 1.93% |
| D. I. Khan’s class | 1 of 5, 2 of 7 |

**Prediction vs result:** I predicted class 2 of 7, and D. I. Khan is in class 2. Its share stays 1.93%; only the breaks change. With five classes it was in class 1, but with seven, class 1 ends at 1.46%, so it moves to class 2. It remains near the bottom, as I reasoned. The Chapter 7 idea is classification: a district’s class and colour depend on the number of classes and their breaks, which Fisher–Jenks chooses to minimise variation within classes.

![Five and seven classes](figures/q14_jenks_5_vs_7.svg)

## Repository structure
- `code/`: `q13_world_w2.py` and `q14_district_d2.py`
- `figures/`: SVG maps
