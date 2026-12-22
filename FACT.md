# Fact sheet (excluded from DataHub sync)
30,581 recalls, 1966-01-19 to 2026-12-18: 26,575 vehicle, 2,897 equipment, 792 tire, 253 child seat, 64 other. Vehicles covered by vehicle recalls 1966-2026: 1,009,678,925.
Peak: 50,032,376 (2014), 49,856,960 (2015), 50,196,715 (2016). Highest before 2014: 30,806,580 (2004), 30,410,012 (1981). 2017-2025: highest 38,597,266 (2019). 2025: 29,303,936. 2026 to 18 December: 38,903,840, of which Ford 15,414,623.
General Motors 26,561,655 in 2014, 53.1%. Vehicle recalls with an air bag component: 55.0% of vehicles in 2015, 62.5% in 2016 (19.8% in 2014).
2025: Ford 12,914,776 vehicles, 44.1%, 146 recalls; Toyota 3,223,256, 15 recalls (Ford is 4.0 times). Most vehicle recalls by one maker in a year before 2025: General Motors 77 (2014).
Camera in the subject line, or "Rearview Image", vehicle recalls 2025: 57 recalls, 9,477,941 vehicles, 32.3%.
Largest vehicle recall: 81V008000, Ford, 21,000,000 (12 January 1981). NHTSA's record: a "manufacturer's notice" that the parking gear may not be securely engaged; owners sent a self-sticking label to place inside the vehicle.

Checks, 23 December 2026.
Counting once: units, date, type and maker are the same on every line of every recall in the flat files (331,740 lines, 30,581 recalls); fetch.py stops if not. The portal's own one-row-per-recall list has the same units for all 30,570 recalls in both. It lacks the 11 X campaigns and has 4 (533 vehicles in all) that the flat files lack; those 4 are not added.
Against NHTSA's published yearly totals (2021 Recalls Annual Report, "Vehicle Recall Summary by Year"): recalls and vehicles are identical for 2001-2012, within 1 vehicle in 2013, and within 1% to 2021. The table was read in a copy at truedrivingcost.com/articles/vehicle-recall-statistics-by-year, because www.nhtsa.gov answers 403 to scripts. Published totals in the 2022 and 2023 reports, seen in search results: vehicle recalls 2002-2022 14,685 and 550,178,055 vehicles (14,684 and 550,361,488 here); 2003-2023 15,145 and 566,653,876 (15,144 and 566,725,868 here). Years before 2001 have no published figure to check against.
Ford 2025: 146 vehicle plus 7 equipment recalls = 153, the number reported in the press.
Choices: year = first two digits of the recall number, which reproduces NHTSA's yearly counts (report date gives 988 for 2021, not 987). I and X campaigns (53 and 11, 1995-2002) are left out of the vehicle totals: NHTSA's 2001 and 2002 counts only match without them. The largest X is Ford's replacement of 13 million Firestone tires in 2001 (01X001000), where NHTSA's text says it "is not a safety recall" but "a safety improvement campaign"; the portal's notes use the same phrase. RCL.txt does not define either letter.
Units of 0 (51 recalls) are left blank. Three small recalls give a repair rate over 100%; blanked. The same units figure repeats within some split recalls of 1966-67 (67V044: 14,667 three times) and in 96V172 (224,000 twice); kept as NHTSA has them. Mercedes-Benz includes Daimler Vans USA. Toyota's two independent distributors are separate.
Terms: portal metadata for 6axg-epim, licence "Public Domain U.S. Government" (https://www.usa.gov/government-works). www.nhtsa.gov's own policy page answers 403 to scripts and was not read.

```
python3 -c "
import csv
R=list(csv.DictReader(open('data/recalls.csv'))); Y={r['year']:r for r in csv.DictReader(open('data/by-year.csv'))}; M=list(csv.DictReader(open('data/by-maker.csv')))
V=[r for r in R if r['type']=='vehicle']; u=lambda q:sum(int(r['units'] or 0) for r in q); n=lambda y:int(Y[str(y)]['vehicles'])
print(len(R),'recalls; vehicles',u(V),'; latest',R[-1]['report_date'])
print('2014-16',n(2014),n(2015),n(2016),'before',sorted(((n(y),y) for y in range(1966,2014)))[-2:],'2017-25',max((n(y),y) for y in range(2017,2026)),'2025-26',n(2025),n(2026))
for y in ('2014','2025','2026'): print(y,[(r['maker'],r['vehicles'],r['vehicle_recalls'],round(100*int(r['vehicles'])/n(y),1)) for r in M if r['year']==y][:3])
print('most recalls in a year',sorted(((int(r['vehicle_recalls']),r['maker'],r['year']) for r in M if r['maker']!='All other makers'))[-3:])
for y in ('2014','2015','2016'): print(y,'air bag share',round(100*u([r for r in V if r['year']==y and 'Air bags' in r['component']])/n(y),1))
c=[r for r in V if r['year']=='2025' and ('camera' in r['subject'].lower() or 'rearview image' in r['subject'].lower())]; print('cameras 2025',len(c),u(c),round(100*u(c)/n(2025),1))
print([(r['recall_number'],r['maker'],r['units']) for r in sorted(V,key=lambda r:-int(r['units'] or 0))[:2]])
"
```
