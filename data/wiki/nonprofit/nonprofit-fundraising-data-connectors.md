---
title: Nonprofit Fundraising Data Connectors
tags: [nonprofit, comparison]
summary: What Anthropic says its Candid, Benevity and Blackbaud connectors for Claude expose (funder and nonprofit research versus your own donor records), the questions each answers and their limits.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-using-the-candid-connector-in-c-3cfbe8a2.md
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-using-the-benevity-connector-in-7443bef4.md
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-using-the-blackbaud-connector-i-37460d60.md
  - data/raw/web/2027-01-02-academy-claude-com-tutorials-fundraising-with-claude-for-non-9fc83572.md
---

# Nonprofit Fundraising Data Connectors

Three remote connectors give Claude data for [[AI-Assisted Nonprofit Fundraising]]. Candid and Benevity look outward, at organisations in the sector; Blackbaud looks inward, at your own donors. All capabilities, prices and data-handling statements below come from Anthropic's Claude Academy tutorials (self-reported) and were not tested.

| | Candid | Benevity | Blackbaud |
|---|---|---|---|
| Data | Nonprofit and foundation profiles, knowledge base, sector classification | Nonprofit profiles | Your Raiser's Edge NXT records |
| Access | Paid Claude plans; basic search needs no Candid account, some advanced features may need authentication | All Claude plans, no Benevity account | Marketplace admin connects the environment and approves scopes; each user signs in with a Blackbaud ID |
| Freshness | Organisation data updated regularly (IRS filings, registrations, direct input); news continuously | Cached, refreshed regularly | Fetched live |
| Status | Beta | Not stated | Not stated |

## Candid

- Search nonprofits and foundations by name, mission, location, work area, transparency seal or leadership demographics.
- Link organisation names mentioned in conversation to Candid profiles.
- Search research reports, training materials, blog posts and curated news.
- Suggest terms from Candid's Philanthropy Classification System.

It answers questions such as which foundations in a state fund youth education, what the trends are in an area of philanthropy, or how to write a grant. Seals describe how much an organisation has disclosed, from Bronze (basic information) through Silver (programs), Gold (financials and demographics) to Platinum (including impact metrics). A seal is a disclosure level, and the tutorial does not present it as a quality rating.

**Limits and tips:** coverage is strongest for US 501(c)(3) organisations and US grantmaking foundations. Name specific places rather than large regions, describe the work rather than using keywords, and try an EIN or acronym when a search misses. Anthropic says only public nonprofit data is accessed and no personal user data is shared with Candid.

## Benevity

Keyword, cause and location search over nonprofits worldwide, returning mission, programs, geographic focus and a website link. It suits questions like which organisations serve a given population in a city, or what a named charity does before giving. Anthropic describes the entries as verified, without saying what verification involves. It is research only: no donations through Claude. The tutorial presents no funder or open-grant data.

## Blackbaud

- Donor (constituent) profiles with contact details, affiliations and giving history; search by full or partial name.
- Gift records with amounts, dates, donors and campaigns.
- Event search by name or keyword, with dates, locations and funds raised.
- Drafting thank-you notes that cite specific gifts.

**Limits and checks:** use full names, state the period for gift history (the tutorial says one to three years works well) and review drafts before sending, especially where sensitive donor data is involved. Claude sees only what the user's Blackbaud account authorises. Donor records are personal data; see [[Nonprofit Data Handling With AI]].

## Using them with fundraising skills

The grant tutorial's advice is to map where each record lives and then connect those tools where a connector exists: the map says where a record is, and the connector lets the model open it. Funder eligibility and deadlines are still confirmed on the funder's own website.

## See Also
- [[AI-Assisted Nonprofit Fundraising]] — related (the workflow these feed)
- [[Claude For Nonprofits Program]] — related
- [[Nonprofit Data Handling With AI]] — related
- [[MCP Protocol]] — related (a general protocol for model access to data sources)
