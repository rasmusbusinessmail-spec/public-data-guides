# How to check a list of companies against the UK register of licensed sponsors

*Written with help from AI. Every number and code example was run and checked on 25 December 2026.*

A company needs a licence from the Home Office to sponsor a UK work visa. The [register of licensed sponsors](https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers) is a public CSV file. For one company, open it and search. For a list of 500 companies, a plain search gives wrong answers. This is why.

## What is in the file

The file from 24 December 2026 has 142,521 rows, but only 127,264 different names. A company gets one row for each visa route. 122,662 rows are for the Skilled Worker route and 10,368 are for Senior or Specialist Worker.

## Four reasons a sponsor looks like it is missing

**1. The register uses legal names.** "Google" is not there. "Google UK Limited" is.

**2. Ltd and Limited are mixed.** 46,450 names contain "Limited", and many others use "Ltd". Turn both into the same word before you compare.

**3. Trading names are hidden in the name.** 8,061 names look like "Legal Name Ltd T/A Shop Name". Split at "T/A" and look up both parts.

**4. There are extra spaces.** 7,528 names have a space too many. An exact match in Excel fails on every one of them.

So "not found" means "not found under this name". Look up the legal name at [Companies House](https://find-and-update.company-information.service.gov.uk/) before you tell a candidate no.

## The script

[sponsors.py](code/sponsors.py) downloads the newest file and handles all four. It needs Python 3.9 and no packages.

```
python sponsors.py "Monzo Bank Limited" "Google" "Google UK Limited"
```

```
Monzo Bank Limited -> Global Business Mobility: Senior or Specialist Worker, Skilled Worker
Google -> not found under this name
Google UK Limited -> Global Business Mobility: Senior or Specialist Worker, Skilled Worker
```

## What a licence does not tell you

A licence means that the company may sponsor someone. It does not mean that it has an open job, or that it will sponsor you. This guide is not legal advice.

## When a script is not enough

I made a hosted version, [UK Visa Sponsorship Checker](https://apify.com/rasmus_hovgaard/uk-visa-sponsorship-checker), for recruiters and job boards that check whole lists. It costs money per company found. It is not made or approved by the Home Office. For one or two companies, use the free file.

*Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).*
