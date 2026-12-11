# India Fresher + Remote Job Search Guide

This guide is for final-year students and freshers in India who want India-based
roles **and** remote roles open to any country. The core `/setup`, `/scrape`,
`/rank`, `/apply` workflow is unchanged; only your profile, portals, and search
terms change.

## 1. Answer `/setup` like this

- **Location:** your city, e.g. `Bengaluru, India (open to remote)`
- **Work authorization:** `India: citizen, no sponsorship needed`
- **Status:** `Final-year student / fresher`
- **Target roles:** pick 3-8 titles, e.g. Software Engineer, Backend Developer,
  Frontend Developer, Data Analyst, ML Intern, QA Engineer.
- **Deal-breakers:** add `unpaid full-time roles`, `on-site only outside my city`,
  or anything that matters to you.
- **CV language:** English.
- **Salary:** optional; use INR/LPA if you have data.

## 2. India job platforms to add

The India and remote portal skills are already copied from the India community fork
[`ashutoshgh/ai-job-search-india`](https://github.com/ashutoshgh/ai-job-search-india)
into `.agents/skills/` and their Bun dependencies are installed. Installed boards:

- **India:** Apna, Hirist, IIMJobs, Instahyre, Indeed India, Randstad India,
  Cutshort, AIJobs, Foundit, ProtocolJobs
- **Remote/global:** Himalayas, RemoteOK, WeWorkRemotely, Y Combinator, Otta,
  LinkedIn, freehire

For fresher/internship-heavy boards with no CLI yet (Internshala, Unstop), use
WebSearch `site:` queries below, or add a portal with `/add-portal`.

To reinstall later:

```bash
python tools/install_portal_clis.py
```

`/scrape` auto-discovers every `*-search` skill under `.agents/skills/`.

## 3. Remote boards for any country

Add these as portal skills where available, otherwise use WebSearch:

- LinkedIn (remote filter), Wellfound, RemoteOK, WeWorkRemotely, Himalayas,
  Remotive, JustRemote, NoDesk, Welcome to the Jungle (ex-Otta)
- Y Combinator Work at a Startup

Remote roles often require timezone overlap. In `/setup --section search`, set
your location filter to `Remote (India-friendly timezone)` and add
`timezone overlap` as a preference, not a deal-breaker.

## 4. Ready-to-paste search terms (onsite + remote)

Use these as plain terms for portal CLIs and as quoted WebSearch queries.

### Onsite in India

```text
software engineer fresher
backend developer fresher
frontend developer fresher
data analyst fresher
ml intern
qa engineer fresher
internship final year
graduate trainee
```

WebSearch fallback examples:

```text
site:naukri.com "software engineer fresher" Bengaluru
site:internshala.com "final year" internship Bengaluru
site:unstop.com "fresher" "software" India
site:linkedin.com/jobs "software engineer" "fresher" India
site:hirist.tech "software engineer" "fresher"
```

### Remote (India-friendly / any country)

```text
remote software engineer fresher
remote backend developer
remote frontend developer
remote data analyst
remote internship
junior remote developer
timezone overlap india
```

WebSearch fallback examples:

```text
site:linkedin.com/jobs "software engineer" remote India
site:wellfound.com "junior developer" remote
site:remoteok.com "junior" "software engineer"
site:weworkremotely.com "junior" remote
site:himalayas.app "fresher" remote
site:ycombinator.com/jobs "junior" remote
```

### Both at once

In `/setup --section search`, set the location filter to include your city **and**
`Remote (India-friendly timezone)`. In `/scrape`, run your onsite city queries and
the remote queries in the same pass; `/rank` will score both.

## 5. Fresher-specific tips

- Keep the CV to **1 page** for internships/fresher roles; projects and
  coursework matter more than long experience.
- Put a **Projects** section above or beside education; `/apply` will tailor it.
- For remote roles, state `Open to remote (India timezone)` in your profile.
- Use `/rank` to batch-score scraped postings and `/upskill` to close repeated
  skill gaps.
