# Draft notes for the journal

Raw material for Hayden's dated README entries. Facts only; the voice and opinions are Hayden's to add.

## For 2026-12-06 (Session 1)

What was tried
- Started with web search for county imagery resolutions. It mostly found old PDFs, and every Albany County link it returned was dead (404) after a site move.
- Picked Ulster County first because its resolutions showed up in search. Then found its robots.txt blocks AI agents by name, so it was dropped.
- Switched to Albany County, which had moved its legislature to Legistar. Legistar has a free public API, so one query by title ("Aerial") returned the 2024 resolution with the cover letter, the request form and the draft state agreement attached.

What the sources showed
- Most county "imagery spending" in New York under the state program is a payment to the state (ITS), not to a vendor. The county signs an agreement with ITS, ITS orders the upgrade from its vendor (Sanborn since 2020, Axis before).
- Open Book has a filter that turns this into a list: ITS contracts of type "Revenue Generating" include every county upgrade agreement over $25,000. 17 agreements from 10 counties and New York City since 2016. New York City's latest is $1,681,300.
- Albany County asked for the same $41,000 ceiling in 2021 and 2024. In 2021 the Town of Bethlehem and the City of Albany chipped in; in 2024 the county paid it all.

What failed
- Search engine results were stale for Albany County.
- The CivicPlus agenda search for "imagery" on the City of Albany site found a resolution about murals.
- Actual payments: not found anywhere public so far.
- The 2017 resolution is a scanned PDF with no text layer.

Open questions worth a sentence
- FOIL is on hold (decided 2026-12-06). Payment records (L-001 to L-003) stay open leads until then.
- Is following the money to ITS enough, or does the map need the vendor too? (The vendor link is still an inference.)
- Search cost: one Legistar API call did what a dozen web searches could not. Worth testing whether other counties use Legistar.

What to change next
- Start from the Open Book list and the Legistar API before web search.
- Check robots.txt before the first request to any site.

## For 2026-12-06 (Session 2, first half)

What was tried
- Looked for a second county that publishes resolutions as plain files. Warren County does: one PDF per resolution, easy to fetch and read.
- Built the warehouse so every number has to carry a quote from its source, and the build stops if a quote isn't found in the document.

What the sources showed
- Warren County authorized $86,200 twice for state imagery, but the one contract in Open Book is $66,406.60. The resolution amounts are ceilings. The link between that contract and the 2022 resolution rests on matching dates, not on a document that names both.
- Eight other counties on the Open Book list were checked for a Legistar API (Ulster was not checked). None has one under its obvious name.

What failed
- The first City of Albany "negative" example was just a page of file names. Swapped for the murals resolution.

Open questions
- Should the map show authorization ceilings at all, or only contract amounts?

## For 2026-12-06 (Session 2, role comparison)

What was tried
- Ran the same 15 documents through one Sonnet pass and through a chain: Haiku pulls facts, Opus rechecks them against the documents, Sonnet groups them into procurements.

What the sources showed
- Every run found every dollar amount. None made one up.
- The hard part was what stage a number is at. Albany's 2021 resolution mentions $41,000 in a WHEREAS clause, but the RESOLVED clauses never authorize it. My own reference had that wrong; the Opus check caught it.

What failed
- Haiku split budget amendments into revenue and spending lines, so the same money showed up twice. It also left the buyer blank on Open Book rows.

Open questions
- The chain cost about three times the tokens of a single pass for 4 or 5 better stage calls. Is a cheaper targeted check on stage enough?

## For 2026-12-06 (Session 3, the map)

What was tried
- Built the map from the state's own boundary files, with no map library and no tiles, so it runs on a laptop with nothing to pay for.
- Kept three roles apart on every place: the government that bought, one that chipped in, and places the imagery covers.

What the sources showed
- Open Book's results page has a "Spending to Date" column that its CSV export leaves out. On the state's Sanborn contract it reads $7,576,195.10 of $7,580,000. That is the first real payment figure in the project, and it is the state paying the vendor, not a county paying the state.
- 76 villages sit in more than one town. A map that puts each village in one town would be wrong for them.

What failed
- Albany County's Legistar went down partway through the day (a database error on their side), so every Albany link failed the link check.

Open questions
- Should the map show the state's vendor payments next to each county's upgrade, even though no record ties a given county's upgrade to a given payment?

## For 2026-12-06 (bids and new counties)

What was tried
- Searched the state's bid site for imagery. Nothing open today. Two Rockland County bids closed this fall.
- Ran the extraction pipeline on a county I had never looked at (Erie).

What the sources showed
- Erie County buys straight from a vendor: up to $811,668 to EagleView for three flights over about 1,060 square miles. That is a different model from the counties that pay the state for upgrades.
- The county's own resolution gives two RFP numbers and two amounts $20 apart.

What failed
- Rockland County's websites refuse scripted downloads, so its documents can only be read by hand in a browser.

Open questions
- Is it fair to compare Erie's ceiling per square mile with the state program, when Erie's price includes a viewer and three flights?

## For 2026-12-21 (scans, New York City, batch 3, the northeast plan)

What was tried
- Retested the changed extraction prompt on the 15 fixed documents before using it. It lost one $9,100 fact; one added sentence got it back.
- Added a free scan reader. It found Chautauqua's 2016 state upgrade in a scanned journal.
- Searched five counties with no state imagery contract over $25,000.

What the sources showed
- Three of the five had bought imagery: Steuben and Niagara from EagleView, Chautauqua through the state.
- Chautauqua's upgrades cost $10,400 and $21,000. The state's contract database starts above $25,000, so it never showed them.
- New York City buys Nearmap through resellers.

What failed
- Monroe County's price is still missing after four budgets and 1,797 scanned pages.
- Broome: nothing found. Rensselaer: a Pictometry system named in the budgets, no price.
- 13 of 41 county sites refuse AI tools.

Open questions worth a sentence
- How many other counties have small upgrades the state database leaves out?
- Connecticut publishes each payment with its contract number. Is a whole state easier than one New York county?

## For 2026-12-22 (Connecticut, batch 4)

What was tried
- Rebuilt the map and database to hold several states, then added Connecticut as the second.
- Searched five more New York counties and three Connecticut places.

What the sources showed
- Connecticut pays one company to fly the whole state. Every payment is public, with its contract number.
- Wayne County printed both bids: EagleView $198,594 a flight, Nearmap $117,810 and $121,345. It took the higher one, for the dispatch software link and change detection.
- Six towns around Bridgeport share one EagleView flight every three years. The 2027 flight was on the council's agenda this same day.

What failed
- Oswego County stores its documents on a host that refuses AI tools.
- Putnam and Jefferson: nothing found in the minutes read.
- Two source numbers got reused. Nothing was lost.

Open questions worth a sentence
- Wayne County's account spent $72,549.46 in 2023 and again in 2024, one cent over the yearly cap, but the report never says to whom. When is that enough to call a payment?

## For 2026-12-23 (Massachusetts, batch 5)

What happened
- Massachusetts is the third state on the map. Five more New York counties and three Connecticut places were searched.

What the sources showed
- Massachusetts paid NV5 Geospatial $1,223,184.65 around its 2023 and 2025 flights. NV5 is also the apparent winner for 2027.
- Cattaraugus signed up with EagleView through 2034, for up to $368,010.
- Madison County has a budget account called Pictometry. It spent $61,460.66 in 2017 and $76,866 in 2025.
- Stamford asked for the same aerial photo proposals twice in 2024.

What failed
- Boston uses Nearmap, and no record shows the price.
- Orleans County's documents are on a host that refuses AI tools. Livingston's journals had nothing.
- Greater Bridgeport's 2027 price is still not posted.

Open questions worth a sentence
- No Massachusetts record puts the contract reference and the flight on the same page. Is a match by company, account and month enough to show, if it is labeled?

## For 2026-12-23 (New Jersey, batch 6)

What the sources showed
- Bergen County's Nearmap subscription went from $20,000 a year in 2020 to $27,326.30 in 2025.
- Springfield paid Nearmap $24,000, then $26,280, then $28,645.20.
- Orleans County agreed to nine years with EagleView at $39,140 a year. The county pays $10,000 and the towns pay the rest.
- Oswego County set aside $131,000 for photos in 2022 and 2023.

What failed
- The tool that reads each site's rules had a bug. It turned away sites that allow us and opened 23 pages that do not. None of those pages is behind a published record.
- New Jersey's statewide flights have no public price that I could find.
- Clinton, Otsego and Herkimer had nothing from 2016 on.

Open questions worth a sentence
- Two counties marked as closed to us were open all along. How many other "nothing found" entries are really a tool problem?

## For 2026-12-23 (Vermont, batch 7)

What the sources showed
- Vermont's map office asked for $125,000 a year for aerial photos from 2016 on. The bills I read stop naming the photos after fiscal 2023, and the payments go on.
- Vermont paid Sanborn $728,547.75 for lidar in 2023 and the same amount again in 2026. No document explains the second payment.
- Cape May County awarded EagleView $144,203 for six years on December 15, 2026. One company bid.
- Tioga County is using federal pandemic money for its photos. It must be spent by the end of 2026, when the agreement also ends.

What failed
- Six of the nine counties searched had no purchase to load: Burlington, Hunterdon and both Essex counties, Franklin and Schoharie.
- Vermont's map office and purchasing site refuse AI tools, so the contract itself has not been read.
- Greater Bridgeport's 2027 price is still not posted.

Open questions worth a sentence
- Burlington County's photos are bought by a regional commission that also covers Pennsylvania. Is that commission the better place to start Pennsylvania?

## For 2026-12-29 (Pennsylvania, batch 8)

What the sources showed
- Pennsylvania's emergency agency had photos of all 67 counties by July 2021, then kept going. The pages that described the contract are gone.
- Five counties and Philadelphia bought one Pictometry flight together in 2017.
- Gloucester County, New Jersey approved $36,190 for 2018 and the same for 2019. The agenda calls it software. The order form in the same packet shows $29,400 of it was for photos.
- Greater Bridgeport's council voted unanimously on December 22 for a 2027 flight. The planned total is $71,495.91.

What failed
- No price turned up for any of the three Pennsylvania purchases.
- The batch stopped before anyone but the session that wrote the facts had checked them. A second reader found the Gloucester mistake six days later.
- Gloucester's own archive search misses documents that contain the word being searched.

Open questions worth a sentence
- How many other purchases labeled as software are mostly photos?

## For 2026-12-29 (Pennsylvania counties, batch 9)

What the sources showed
- All five counties bought from the same company, Pictometry (EagleView).
- Adams County approved $432,245.25 in 2019 and $369,210 in 2025.
- Greene County planned to pay for its 2020 photos and elevation survey, $359,852.46, with federal CARES Act money. Blair County confirmed that federal rescue money could pay for its 2024 flight.
- Carbon County's budget shows $21,420 spent on aerial photography in each of 2024, 2025 and 2026, the yearly price in its 2023 agreement.
- Elk County approved $2,500 for a year of access to photos.

What failed
- The Carbon search was told to stay off a file host whose rules allow PDFs. It came back with nothing and had to go out again.
- Greene County's $83,769.90 a year, from a third-party report, is still not in any county record read.

Open questions worth a sentence
- How many counties used federal pandemic money for aerial photos?

## For 2026-12-29 (batch 10)

What the sources showed
- Perry County asked for bids on three years of photos and got one, from Pictometry (EagleView). It approved $157,337.01 for 550 square miles.
- Philadelphia has held four contracts with the same company. The prices swing from $81,715 to $693,676 a year, and the lists do not say why.
- Philadelphia's gas utility agreed to put money toward the city's photo contract in exchange for using the photos.
- Hudson County, New Jersey buys Nearmap through Dell. The price went from $22,660 in 2021 to $31,525.42 in 2026.

What failed
- Berks County clearly uses the photos, and no price turned up. Its minutes approve contracts from a list that names no company.
- Nobody's share of the shared 2017 flight has been found, in three places searched so far.
- The site said Pennsylvania had no payment records for a few hours after batch 9 had added some.

Open questions worth a sentence
- Why does a photo contract cost five times more in some years than in others?
