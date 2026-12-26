# How to read jobs from Greenhouse, Lever and Ashby with one script

*Written with help from AI. Every number and code example was run and checked on 25 December 2026.*

Many companies show their open jobs through one of three systems: Greenhouse, Lever or Ashby. All three have a public address that returns the jobs as JSON. You do not need a key or a login.

| System | Address |
|---|---|
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/{company}/jobs` |
| Lever | `https://api.lever.co/v0/postings/{company}?mode=json` |
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/{company}` |

`{company}` is the name in the link to the job board. For `jobs.lever.co/palantir` it is `palantir`.

## The script

[jobs.py](code/jobs.py) asks all three systems for each company and prints the jobs in one format. It needs Python 3.9 and no packages.

```
python jobs.py stripe ramp palantir
```

On 25 December 2026 it found 721 jobs at Stripe (Greenhouse), 315 at Palantir (Lever) and 179 under the name ramp.

## Four things that go wrong

**1. The same name can exist in two systems.** `ramp` gave a full board on Ashby, and also a board on Greenhouse with a single job called "Copy of Chief Legal Officer". If you stop at the first system that answers, you get the wrong list. Ask all three, then check which board the company's own career page links to.

**2. Dates come in different forms.** Greenhouse and Ashby send text such as `2026-12-19T06:47:34`. Lever sends milliseconds since 1970, such as `1797350658158`. Convert them before you sort.

**3. Greenhouse has two dates.** `first_published` is when the job went online. `updated_at` changes when someone edits it. Use the first one to find new jobs.

**4. A missing company is a 404, not an empty list.** Treat 404 as "not in this system" and go on. Do not hide other errors, or a server problem will look like a company with no jobs.

## Find only new jobs

Save the job links from each run. Next time, show only the links you have not seen. This also catches jobs that went online on a day when your script did not run.

## When a script is not enough

The script is enough for a few companies on your own computer. I also made a hosted version, [Greenhouse, Lever & Ashby Jobs API](https://apify.com/rasmus_hovgaard/greenhouse-lever-ashby-jobs-api), that also reads SmartRecruiters and Workable and can search 14,000+ companies by job title and place without a list. It runs on a schedule and exports to Excel or Google Sheets. It costs money per job. It is not made or approved by any of these companies.
