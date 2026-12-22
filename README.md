Safety recalls in the United States have covered about a billion cars, trucks and other vehicles since 1966, counting a vehicle again each time it is recalled. This dataset lists every recall held by the National Highway Traffic Safety Administration (NHTSA), about 30,600 of them, with the maker, the part at fault and the number of units.

Updated monthly from NHTSA's recall files.

## What stands out

- **The peak was 50 million vehicles a year, three years running.** That was 2014 to 2016; no earlier year had passed 31 million. General Motors made up more than half of the 2014 total. Air bag recalls made up more than half in 2015 and 2016.
- **Ford accounted for 44% of the vehicles recalled in 2025.** Its 146 recalls covered 12.9 million vehicles, four times as many as Toyota, the next largest. No maker had issued more than 77 vehicle recalls in a year before.
- **2026 has already passed 2025.** By 18 December recalls had covered 39 million vehicles, more than in any full year since 2016. Ford's share was 15 million.
- **Almost a third of the vehicles recalled in 2025 had a camera problem,** usually a rearview image that might not appear.
- **The largest vehicle recall came with a sticker.** In 1981 Ford warned the owners of 21 million vehicles that they might not be fully in park, and sent a label to put inside the car.

## Data

### data/recalls.csv

One row per recall.

- `recall_number`, `year`, `report_date`: NHTSA's number, the year in it, and the day the maker's report arrived. To look a recall up, add its number to `https://www.nhtsa.gov/recalls?nhtsaId=`.
- `type`: vehicle, equipment, tire, child seat, or other (64 campaigns NHTSA leaves out of its vehicle totals; it called some "safety improvement" campaigns, not recalls).
- `maker`, `manufacturer`: a tidy name for each large maker, and the company name as filed.
- `makes`, `model_year_from`, `model_year_to`: what was recalled.
- `units`: vehicles or items potentially affected.
- `component`, `subject`: the part, and NHTSA's one-line summary.
- `initiated_by`: the manufacturer or one of two NHTSA offices.
- `do_not_drive`, `park_outside`: warnings to owners.
- `repaired_percent`: share repaired, mostly for recalls since 2013.

### data/by-year.csv

Recalls and units a year, separately for vehicles, equipment, tires and child seats.

### data/by-maker.csv

Vehicle recalls and vehicles by maker and year. Makers that never recalled 100,000 vehicles in a year are added together.

## Caveats

- **Potentially affected, not faulty.** A recall covers every vehicle that might have the problem.
- **Don't add equipment to vehicles.** When a part such as an air bag is recalled, its supplier and the carmakers may each file a recall.
- **A vehicle recalled twice counts twice.** Of Ford's 146 recalls in 2025, 43 mention an earlier one.
- **Older reports give other totals for the peak.** Figures of 51 to 64 million were reported at the time for 2014 to 2016. The files now add up to about 50 million for each year.
- **Totals aren't adjusted for size.** Makers with more cars on the road have more to recall.
- **Makers are grouped by company.** Chrysler includes DaimlerChrysler, Fiat Chrysler and Stellantis, and NHTSA files old American Motors recalls under it. Volkswagen includes Audi; Porsche, Hyundai and Kia are separate.
- **Some early recalls are split.** Up to 2002 NHTSA sometimes gave one problem several numbers, one for each brand or company.

## Source and licence

Source: National Highway Traffic Safety Administration, recalls flat files [up to 2009](https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_PRE_2010.zip) and [since 2010](https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_POST_2010.zip). The subject line and repair rate come from [Recalls Data](https://datahub.transportation.gov/d/6axg-epim) on the US Department of Transportation's data portal. Retrieved 23 December 2026. The flat files repeat each recall for every model and year; here each counts once. Vehicle totals for 2001 to 2021 match NHTSA's 2021 annual report to within 1%, as read in [a copy of its table](https://truedrivingcost.com/articles/vehicle-recall-statistics-by-year), because NHTSA's own site blocks scripts.

Licence: US public domain. The portal lists the data as "Public Domain U.S. Government", and US law says "Copyright protection under this title is not available for any work of the United States Government" ([17 U.S.C. 105](https://www.law.cornell.edu/uscode/text/17/105)). Please credit NHTSA. Reshaped by DataHub; NHTSA does not endorse this copy.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/us-vehicle-recalls/blob/main/.github/workflows/update.yml) downloads the files on the 6th of each month. The build stops if the columns change, a recall's lines disagree, or the totals drift from NHTSA's. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
