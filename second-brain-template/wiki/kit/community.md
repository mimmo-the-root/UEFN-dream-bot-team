---
tags: [kit, manual]
created: kit-1.128.31
updated: kit-1.128.31
sources: [docs/manual/community.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# Community

Share what your maps taught you, and receive what everyone's maps taught. Voluntary, on by default (nothing is sent until you press a button), lessons only.

## What is shared, and what never is

Shared, one lesson at a time and only after you press **Contribute**: the genre, the map type, the section, and the three lines of the lesson (statement, condition, action). Your GitHub name appears on the pull request.

Never shared: map names, Verse code, devices, blueprints, island codes, notes, evidence and task ids. They stay on your computer. The kit sends nothing by itself.

## Only lessons from a published map

A lesson can be shared only if it was learned on a **published** map. The kit checks that the project has an island code and that Epic has public data for it. A lesson from a map that is not published stays on your computer, and the Contribute button says why. When the map is published the lessons become shareable. The check is cached for a day and runs at the start of a session; the Knowledge page and the What's new page show the answer and the reason.

## How to contribute

1. On the Knowledge page, tab **Community**, check that *Contribute to the community* is on and save your GitHub name once (it goes into the file name, so you never rename anything).
2. Open the tab **To share** and press **Contribute** next to a lesson or a recipe that is *Ready*. You see the exact JSON that would leave your computer, and GitHub opens with the file name, the title and the description already filled in: you only click. Every item goes through the same states: *Collected* (waiting, the reason is shown) → *Ready* → *Shared*; **Keep private** takes it out at any time before it is shared (**Make shareable** brings it back).
3. Press **Open GitHub**. The new-file page opens with the lesson filled in. On GitHub press *Propose new file*. GitHub opens a pull request from your own account.

> **Note** By proposing the file you agree that the anonymized lesson becomes part of the kit under the repository license, and that your handle is credited.

## What happens next

An automatic check reads the pull request: only your lesson file, a valid format, and a screening against anything that tries to instruct an assistant. Nothing is deleted. A lesson moves through four levels: screened, hypothesis, confirmed, archived. A single lesson is published as a hypothesis, marked "to verify". Two different creators sending the same lesson, or the maintainer's decision, makes it confirmed. A curator agent prepares a weekly proposal, and the maintainer validates it before a release.

You receive community lessons and recipes with the kit updates. They wait in the tab **To approve** of your Knowledge page, like your own: nothing is used until you approve it, and an approved item leaves the list. A recipe contains Verse code written by other people, so read it before you approve it.

## Recipes

A **recipe** is how to rebuild something (a device, a mechanic, a map template, a material), step by step, with its Verse code. The kit prepares your recipes by itself from the Verse code of your maps and Fab products. A recipe goes into the kit by itself (public, with its code, under the repository license) unless you press **Keep private** in **To share**. A recipe you shared can be sent to the community the same way as a lesson, and one that arrives from the community is screened for links, secrets and anything that instructs an assistant.

## For the maintainer

The maintainer does not send his own lessons and recipes through GitHub. `publish.ps1` takes them straight from his profile: the recipes he did not keep private join the official recipes, and the lessons he did not keep private become community packs of the repo (`genre/<skill>/community/`). Both are privacy checked, and a file with findings is skipped and reported. A skill of yours that is not in the kit yet goes in whole at the release (the Knowledge tab marks it *new*); one that is already there gets only its lessons. After the release, users receive them in **To approve**. On the Lessons tab the *In the kit* column and the *Not in the kit yet* filter show what has already gone out.

## Reputation

Your handle is shown on your lessons. The score grows when your lessons are confirmed (3 points, and 1 more for each other creator who sent the same lesson) and drops when one is revoked (5 points). New handles start at zero and get the stricter checks. There are no levels or badges, only the score.

## Reporting a wrong lesson

Use **Submit an issue** on the What's new page, or the *Wrong community lesson* form on GitHub. A lesson that is wrong or unsafe is revoked and leaves everyone's skills at the next update.

## Fixing a translation

On the Skills page, section **Community**, **Fix a text** proposes a better wording for an interface label or a manual text, in any kit language. You see exactly what is sent, then you open GitHub with your own account; nothing leaves by itself and the maintainer approves it before it ships.

## Sources
- The kit manual, chapter "Community" (docs/manual/community.md), kit v1.128.31. Rebuilt on every kit release: do not edit this page, edit the manual.
