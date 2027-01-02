---
title: Writing an AI use policy
summary: How to draft a short AI use policy from a staff check-in, decide who owns and signs it, and set how it is enforced and reviewed.
order: 4
kind: reading
section: Notes
tier: practitioner
wiki:
- nonprofit-ai-use-policy
origin: synthesis
sources:
- https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy
- https://academy.claude.com/tutorials/claude-for-nonprofits-in-action-ai-policy
- https://academy.claude.com/use-cases/generate-an-ai-policy
- https://claude.com/resources/webinars/claude-for-nonprofits-admin-guide-to-data-handling-ai-policy
- https://page.techsoup.org/ai-for-nonprofits
confidence: medium
cleaned: 2027-01-02
---

# Writing an AI use policy

Someone on your team is probably already using an AI tool, perhaps from a personal account you cannot see. A trustee asks what your rules are. You could forbid it and hope, or spend six months on a long document that nobody reads. There is a middle way. This chapter shows you how to ask staff what they actually do, turn their answers into a short policy, put a named person in charge, get it signed, and keep it true as things change.

**In plain words.** An AI use policy is like the rules for the office van. It says who may drive it, what it may carry, where it must not go, who holds the keys and who to ring when something is unclear. It does not rewrite the law of the road. It says how your organisation's existing promises apply to one new thing.

One warning about the evidence first. Apart from a short page from TechSoup (an organisation that supplies technology to nonprofits), the detailed advice here comes from one company, Anthropic, which makes the AI assistant Claude. Treat it as a well-worked starting point, not a sector standard. If you use another tool, keep the questions and check the product details again.

## Start short, and build on what you have

You are not starting from nothing. Anthropic's tutorial for nonprofit administrators says that your existing confidentiality rules still apply, and that the AI policy mostly says [how they carry over to the tool](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy). The same tutorial advises a short first version, treated as a living document. Start where the need is clearest, such as one team or one type of data, and add as staff bring new uses. Waiting for a complete policy is how organisations stall.

On length, the tutorial says most organisations with fewer than 50 staff [will not need more than one page](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy) (as captured on 2 January 2027). It says larger ones usually start from a template by NTEN, a nonprofit technology network. TechSoup also offers a guide and a downloadable Word template, and says they can [get you started in under an hour](https://page.techsoup.org/ai-for-nonprofits) (self-reported, as captured on 2 January 2027). We have not read the template, so we cannot tell you what is in it.

Anthropic also shows a [much longer version](https://academy.claude.com/use-cases/generate-an-ai-policy), for an example youth mental health organisation with 75 staff and 200 volunteers (as captured on 2 January 2027). It adds who approves new tools, how risk is assessed, when data is deleted and how bias is looked for. Choose by your risk as well as your headcount.

```text
Invented example used throughout this chapter: a food bank
with 12 staff and a pool of volunteers.

Existing rule                         What the AI policy adds
------------------------------------  -------------------------------------
Client details stay confidential      Which of them may go into an AI tool
Letters are checked before posting    AI drafts are checked the same way
Use work accounts for work            That includes AI accounts
New suppliers need approval           So does connecting an AI tool to a system
```

**What you still check.** Read your privacy notice, donor promises, handbook and funder conditions first. The AI policy must not permit what they forbid.

## Ask your staff before you draft

Leaders and staff often see AI use differently. The tutorial points to a 2026 report by NTEN and the Bridgespan Group as [describing that gap](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy). We have not read the report itself. The tutorial's remedy is an anonymous form, open for three to four days, with three questions: what do you already use AI for, what would you use it for if you knew it was allowed, and what kinds of data do you want to use with it?

Anonymity matters: few people will admit to a personal account under their own name.

The tutorial then has you paste the answers into Claude and ask it to draft the lists of allowed uses and approved tools. It also asks for a short "you said, we decided" note to send back to staff.

```text
Prompt, written for this chapter:

Below are anonymous answers from staff at a food bank to three
questions about AI use. Draft three lists for our AI use policy:
encouraged, ask first, and not permitted. Keep our staff's own
words where you can. Fixed rules, which you must not soften:
a person reviews anything before it leaves the organisation;
no personal AI accounts for work; no client health details.
Where an answer is unclear, list it as a question for me
instead of guessing. Then write three sentences starting
"You said, we decided".

[paste answers here]
```

**What you still check.** Read every answer yourself before pasting, and remove anything that identifies a colleague or a client. Then compare the draft with the answers. Has a use been dropped? Has something risky slid into "encouraged"? With a small team, writing style alone can reveal who said what, so summarise rather than quote if in doubt.

## Make six decisions

The tutorial boils the policy down to [six decisions](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy), each becoming a short section. Make them with the person who will sign.

```text
Decision      Question it answers                Food bank's first answer
------------  ---------------------------------  -------------------------------
1 Purpose     Why do we use AI?                  To give staff time back
2 Uses        What is encouraged, ask first,     Three short lists
              or not permitted?
3 Data        What happens to what we type in?   Lines from our supplier's terms
4 Checking    Who reviews the output?            A staff member, every time
5 Tools       Which account and connections?     Our account; shared drive only
6 Ownership   Who owns, signs and reviews?       Operations lead; director signs
```

Two terms need a word. A **connector** is a link that lets the AI tool read from another system, such as your shared drive or email, and sometimes act in it. **Memory** is a setting that lets the tool remember things from one conversation to the next. Your policy should say which connectors are on and whether memory is on.

[The previous chapter](03-what-data-may-go-into-an-ai-tool.md) covers which data may go in. For decision 3, say what plan you are on, whether conversations are used to train the model, who in your organisation can see or export them, and whether the feedback buttons are on. The last point is easy to miss: Anthropic says that when someone rates a reply, that conversation [is sent to the company and may be used to improve Claude](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy) (self-reported).

For decision 4, a plain sentence is enough: a staff member reviews anything AI produces before it is sent, published or used to decide something about a person. The tutorial's example policy also asks staff to complete Anthropic's AI Fluency course for nonprofits within 30 days of starting. Choose whatever training suits you.

**What you still check.** Every line under decision 3 must match your own contract and settings, not a summary you read elsewhere. Ask whoever manages the account to confirm each one.

## Sort uses into three tiers

This is the part staff will read most. The tiers below are adapted from the tutorial's [example for an invented organisation](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy). They are examples to change, not rules.

```text
                  Does a fixed hard line cover it?
                     |                     |
                    yes                    no
                     |                     |
              NOT PERMITTED     Is it higher stakes? (client identity,
                                children, HR, bulk export, new system,
                                filing to a regulator or auditor)
                                   |                    |
                                  yes                   no
                                   |                    |
                               ASK FIRST           ENCOURAGED
                          (owner decides and    (a person still checks
                           writes it down)       before it goes out)
```

**Encouraged** uses include drafting grant reports, appeals, newsletters and job adverts, summarising notes and survey results, translating, and budget spreadsheets. The example also places donor names, contact details and giving history here, inside the organisation's own account. Two standing rules apply: a person checks anything before it leaves the organisation, and names are left out when the task does not need them.

**Ask first** covers work that is legitimate but riskier. The policy owner agrees safeguards and writes the decision down, so the next person need not ask again.

**Not permitted** is a short list with no exceptions. The example includes using AI output as the final decision on a client's eligibility or services, impersonating a real person, and using personal accounts for covered work. It also bars client health and disability records unless the organisation has a particular health-compliant version of the product. Which health rules apply to you is a question for your legal adviser.

Lead with what is encouraged. The tutorial warns that a long list of limits reads as a warning, and staff stop using the "ask first" route. Some services treat the mere fact that a person is a client as sensitive. Your owner should decide once whether client names are "ask first" or "not permitted".

```text
Clause written for this chapter:

Ask first. Before you put in anything that identifies a client,
including names, case notes or anything about a child, speak to
the operations lead. We will agree safeguards and record the
answer. If you are not sure whether it identifies someone,
treat it as if it does.
```

**What you still check.** Test the lists against five real tasks from last week. If two colleagues would sort the same task differently, the wording needs work.

## Name who owns it and who signs it

The tutorial asks you to [name three things](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy): a policy owner, the person holding the top administrator role on the AI account, and a signer with the date, plus when you will review it.

The **policy owner** answers questions, decides "ask first" cases and keeps the record. The **account holder** controls the settings (Anthropic calls the top role Primary Owner, and that person can export all the organisation's conversations, self-reported). The **signer** is the head of the organisation.

The two Anthropic pages differ on the board. The short tutorial has the head of the organisation sign. The longer one says legal rules vary by place and that [counsel should review the draft before the board adopts it](https://academy.claude.com/use-cases/generate-an-ai-policy). Your own governing documents should settle which applies to you. Send your signer the draft with the facts behind it and ask for approval or comments by a set date. Anthropic's webinar on this says the policy can be [drafted and signed in a week](https://claude.com/resources/webinars/claude-for-nonprofits-admin-guide-to-data-handling-ai-policy) (self-reported).

```text
Ownership block, filled in for the invented food bank:

Policy owner:            Operations lead
Account holder:          Office manager
Deputy for questions:    Programme lead
Approved by:             Director, on [date]
Reported to the board:   At the next meeting, by the director
Next review:             90 days after approval
```

The deputy and board lines are suggestions added for this chapter. Neither page prescribes them.

**What you still check.** Ask each named person whether they accept the job and have time for it. If your work involves children or people at risk, ask whether the board should approve the policy, not just hear of it.

## Enforce it, tell people and review it

A signed page changes little until the account settings match it and people have heard about it. In Anthropic's product, the tutorial lists [a handful of settings](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy) (self-reported, as captured on 2 January 2027): limit the top roles to one or two named people, switch on only approved connectors, decide whether shared workspaces can be opened to the whole organisation, control sharing outside it, require review before staff-written add-ons are published to everyone, and set memory and feedback to match the policy. Ask your account holder to go through them with the policy beside them.

Then invite every staff member to the organisation's account. "Use our account, not personal ones" means nothing to someone with no account. Each invitation uses up a paid seat (self-reported), so check your numbers first. Announce the policy more than once, and save it where staff already look.

Staff can also ask the tool. Anthropic says its nonprofit add-on includes a feature that [answers "can I use Claude for this?"](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy) from your own document (self-reported; it depends on verification and certain features being on). Its made-up animal rescue story shows the reply [naming the relevant section](https://academy.claude.com/tutorials/claude-for-nonprofits-in-action-ai-policy), so the person can check it (self-reported). The policy owner, not the tool, has the final word.

For review, the sources disagree. The tutorial sets a revisit [after 90 days](https://academy.claude.com/tutorials/claude-for-nonprofits-data-handling-and-your-ai-use-policy), or sooner if the supplier changes how it handles data, you want to connect a system holding client or donor data, or staff keep asking something the policy does not answer. The longer example sets an [annual review with extra triggers](https://academy.claude.com/use-cases/generate-an-ai-policy): new tools, breaches, changes in regulation and sector guidance.

```text
Timeline for the food bank

Week 1     form open 3 to 4 days, then draft and decide
Week 2     signature, settings, invitations, announcement
Week 3     check who has accepted; resend invitations
Day 90     first review
Then       at least yearly, and sooner on any trigger
           (this chapter's suggestion, combining both sources)
```

**What you still check.** Settings cannot catch everything, such as a personal account on a personal phone. The sources say little about what happens when someone breaks the policy. Decide that yourself, using your normal staff procedures, and make it safe to own up to a mistake quickly.

## Pitfalls

- **Writing the perfect document first.** Sign a short version and add to it.
- **Drafting without asking staff.** You will miss what people already do, including the risky parts.
- **A wall of "no".** People stop asking and carry on out of sight. Keep the hard lines few and firm.
- **Copying another organisation's data statements.** Your plan, contract and settings may differ. Confirm each line.
- **Forgetting volunteers, trustees and contractors.** The short example speaks of staff. Say plainly who else the policy covers.
- **Signing and stopping there.** If the settings and invitations do not follow, the policy describes an organisation you do not run.
- **Letting the AI tool write and approve itself.** It can draft. Your signer reads, questions and decides.

## Try it

1. Write your own staff form. Add one sentence explaining why you are asking and how answers will be used.

<details><summary>Answer</summary>

For the food bank: "We are writing rules for using AI at work, and we want them to fit how you really work. Answers are anonymous and no one will be blamed for past use. What do you use AI for now? What would you use it for if you knew it was allowed? What information would you want to use with it?" Check that the form really does not record names or email addresses.

</details>

2. Sort these into the three tiers: drafting a thank-you letter, summarising a client's case notes, asking AI to decide who gets an emergency parcel, translating a public leaflet.

<details><summary>Answer</summary>

Thank-you letter: encouraged, checked before posting. Case notes: ask first, and health details stay out unless your legal position and product allow them. Deciding who gets a parcel: not permitted as the final decision, because a person must decide. Translating a public leaflet: encouraged, but have someone who reads the language check it before it goes out.

</details>

3. Fill in your ownership block and list your review triggers.

<details><summary>Answer</summary>

Owner: operations lead. Account holder: office manager. Signer: director, reporting to the board. Review: 90 days, then at least yearly. Sooner if the supplier changes its data terms, we want to connect the client database, something goes wrong, the law or sector guidance changes, or the same question keeps coming up.

</details>

## Interview checklist

These are questions a board member or funder may ask about your policy.

| Question | Short answer |
|---|---|
| Do we have an AI use policy? | Yes, a short signed one that says how our existing confidentiality rules apply to AI tools. |
| Were staff consulted? | We ran an anonymous check-in before drafting and told staff what we decided. |
| Who is responsible for it? | A named policy owner answers questions and records decisions, and the head of the organisation signs. |
| What is not allowed? | A short list of hard lines, such as AI making the final decision about a client or work done in personal accounts. |
| What about sensitive cases? | They are "ask first": the owner agrees safeguards and writes the decision down. |
| Does a person check what AI writes? | Yes, before it is sent, published or used to decide something about a person. |
| How is it enforced? | Through account settings, invitations to our own account, training and our normal staff procedures. |
| Can settings stop all misuse? | No. They reduce risk, but we also rely on staff understanding the rules and reporting mistakes. |
| When is it reviewed? | On a set date, and sooner if tools, data terms, connected systems or the law change. |
| Has a lawyer seen it? | Say yes or no honestly; get legal advice where health data, children or local regulation are involved. |

## Next

You can now turn staff habits into a short, signed policy with a named owner. With the rules in place, the next three chapters look at using AI in each part of your work, starting with [Fundraising and grants](05-fundraising-and-grants.md). If a technical colleague wants the wider regulatory background, point them to the optional chapter on [compliance and regulation](../../../ai-engineering/09-safety-and-security/notes/07-compliance-and-regulation.md).
