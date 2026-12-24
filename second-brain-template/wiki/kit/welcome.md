---
tags: [kit, manual]
created: kit-1.124.157
updated: kit-1.124.157
sources: [docs/manual/welcome.md]
type: kit
status: current
---
<!-- langs -->
**Languages:** [English](../../README.md) &#183; [Italiano](../../i18n/it/README.md) &#183; [Espa&#241;ol](../../i18n/es-419/README.md) &#183; [Portugu&#234;s (BR)](../../i18n/pt-BR/README.md) &#183; [Fran&#231;ais](../../i18n/fr/README.md) &#183; [Deutsch](../../i18n/de/README.md) &#183; [&#26085;&#26412;&#35486;](../../i18n/ja/README.md) &#183; [&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;](../../i18n/ru/README.md) &#183; [&#31616;&#20307;&#20013;&#25991;](../../i18n/zh-Hans/README.md) &#183; [&#54620;&#44397;&#50612;](../../i18n/ko/README.md)
<!-- /langs -->

# What this kit is

A team of 35 AI agents for your UEFN maps, a console to watch them work, and a kit that learns from every map you build.

Dream Bot Team is a setup for [Claude Code](https://claude.com/claude-code) made for UEFN (Unreal Editor for Fortnite). Instead of one assistant doing everything, you get specialists with one narrow job each: one writes the Verse code, others check it, one keeps your plan and documents honest, one gives a go or no-go before a release. It was built by a creator juggling about 50 islands, to keep them from getting mixed up.

## What it does for you

- **Writes and fixes Verse code in a safe loop.** The coder agent follows a compile-and-fix cycle, and two independent reviewers check every task before it counts as done.
- **Keeps a plan.** Every change starts from a task in `Claude/docs/ROADMAP.md`. The agent that writes code never opens or closes tasks on its own say-so.
- **Finds regressions after every playtest,** automatically, and updates your documents.
- **Learns from your maps.** It reads your Verse code, your documents and your devices, and proposes lessons for your genre. You approve them. See [[skills-and-lessons|Skills and lessons]].
- **Shows you what is happening.** A local console lights up each agent while it works. See [[the-console|The console]].
- **Helps the map get found,** with eight growth skills for titles, thumbnails, trailers, launch plans and patch notes.

## What it does not do

- It does not replace UEFN or Claude Code. It runs inside Claude Code, in a terminal opened in your project's `Content/` folder.
- It does not send anything to anyone by itself. Sharing lessons with the community is on by default but nothing leaves until you press a button, and only lessons. See [[community|Community]].
- Every real change still goes through you. The console says it plainly: *every real change still waits on you*.

> **Note** The kit is free and open source under the MIT License. It is not affiliated with Epic Games.

## What you need

- UEFN installed, with the project you want to work on.
- Claude Code, signed in.
- Python 3, used by the console server and the learning scripts. Windows is the main platform; `.sh` versions of the hooks exist for macOS and Linux.

Ready? Go to the [[quick-start|quick start]].

## Related articles
- [[skills-and-lessons|Skills and lessons]]
- [[the-console|The console]]
- [[community|Community]]
- [[quick-start|Quick start]]

## Sources
- The kit manual, chapter "What this kit is" (docs/manual/welcome.md), kit v1.124.157. Rebuilt on every kit release: do not edit this page, edit the manual.
