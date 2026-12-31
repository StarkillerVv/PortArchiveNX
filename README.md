# PortArchiveNX

The preservation archive behind [Switch Ports Daily](https://github.com/StarkillerVv/switch-ports-daily).

Every repository linked in the Switch Ports Daily catalogue gets a true mirror, never a fork, held under the archive-only [switch-ports-daily](https://github.com/switch-ports-daily) GitHub account: full git history, plus the latest release only. If an original repo is renamed, taken down or deleted, the port does not disappear with it.

This repo is the public index of that archive. The mirrors themselves stay private. All credit goes to the original port authors.

## What the archive holds, December 30, 2026

- **1,388** private mirror repos, **56.3 GB** in total
- **1,371** fully archived, full history and latest release
- **8** file archives, for build-only or file-only projects, kept as files with porter credit
- **7** parked, listed openly below
- **2** pending fill, mirrors created and filling now

The full list, repo by repo: [ARCHIVE.md](ARCHIVE.md), or machine readable in [archive.json](archive.json). Every entry carries its PID, the port's permanent ID in the Switch Ports Daily catalogue registry, the same ID the catalogue uses, so an archive copy and its catalogue card can always be matched. 1,356 of the 1,388 mirrors carry a PID; the rest are file archives and the catalogue's own self-mirror, which have no registry entry of their own.

## Parked, and why

- 3 giant repos (MM-Reloaded, OoT-Reloaded, CLANNAD-remake-Switch), parked by owner decision. Their caches are kept offsite and they resume on the owner's word.
- 4 repos whose source uses the SHA-256 git object format (OlympusPort, ra3-nx, REDriver2NX, Fable-Anniversary-NX). A SHA-1 mirror on GitHub refuses the push, so they wait for a route that can hold them.

## Already saved once

At least one catalogue repo has already vanished from GitHub and survives only here: the jvsulista ports (Cosmic-NX, Bully-NX, Vilgax-NX), whose author's account is gone. That is the whole point of this archive.

If a repo you need is gone from GitHub and the archive holds a copy from before its deletion, ask. Requests are handled case by case by the owner.

## How it stays current

New catalogue ports join the mirror queue in the daily intake, after the morning and evening catalogue scans. Updated ports get re-synced, with the latest release replacing the old one. The index in this repo is regenerated from the archive's own records at each update.
