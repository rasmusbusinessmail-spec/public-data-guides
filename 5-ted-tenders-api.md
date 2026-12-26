# How to search open EU tenders with the TED API

*Written with help from AI. Every number and code example was run and checked on 25 December 2026.*

TED is the EU's official journal for public tenders. It has a free search API that needs no key. The search is strong, but a few details give you old or missing tenders if you do not know them.

## A search that works

Send a POST request to `https://api.ted.europa.eu/v3/notices/search` with a query such as this one:

```
form-type = competition
AND classification-cpv = 72000000
AND buyer-country = DNK
AND deadline-receipt-tender-date-lot > 20261225
```

It finds open tenders in Denmark with at least one code for IT services. On 25 December 2026 there were 21. In the whole of TED there were 35,043 open tenders.

[tenders.py](code/tenders.py) does this for any code and country. It needs Python 3.9 and no packages.

```
python tenders.py 72000000 DNK
```

## Five details to know

**1. A main CPV code covers everything under it.** `72000000` and `72*` both gave 2,017 open tenders. You do not need to list the smaller codes.

**2. One tender can have many codes.** A search for IT services in Denmark also returned a tender for auditing, because IT was one of its codes. Read the title before you act on a match.

**3. "Open" can be very old.** Some notices from 2024 have a deadline in the year 2100, so they never close. Add a filter on the publication date, such as `publication-date > 20261026`.

**4. The first deadline is not always the right one.** A tender in several parts has one deadline for each part. Take the next one that has not passed.

**5. Words only match the language they are written in.** Buyers write in their own language. CPV codes are the same in every country, so start with codes and add words later.

## When a script is not enough

I made a hosted version, [TED Tenders API](https://apify.com/rasmus_hovgaard/ted-tenders-api), that handles these details, runs on a schedule and exports to Excel. It costs money per tender. It is not made or approved by the EU. Always check the deadline in the notice on TED before you send an offer.
