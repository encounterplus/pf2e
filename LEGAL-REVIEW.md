# Publication and licensing review

**Review status**

No separate agreement is assumed. Use [Paizo's Community Use terms](https://paizo.com/licenses/communityuse)
only after checking the actual distributor, monetization, access and notice
requirements. The [compatibility FAQ](https://paizo.com/licenses/compatibility/faq)
also matters for the banner. An existing notice alone does not settle eligibility.

Run `python tools/review_licenses.py` to inventory the current builder inputs in
`generated/license-review/inventory.csv`. The accompanying `components.zip`
contains only matched third-party files and [their notices](licenses/README.md).
It has no installer metadata. The system builder also includes these notices
and their index. Release inspection checks the archived notices and verifies
the covered files against [their recorded hashes](licenses/inventory.json).
Review new versions before updating this inventory.

Community volunteers maintain this free system independently of the app.
The app offers paid features including map editing and remote play. [QBIT, s.r.o.](https://www.encounter.plus/terms/)
operates the app. Confirm the package distributor and its eligibility
under [Community Use requirements 1 and 6](https://downloads.paizo.com/CommunityUsePolicy.pdf).
The README and installer provide a [system issue tracker](https://github.com/encounterplus/pf2e/issues)
and separate [app support](https://www.encounter.plus/support/).
Release inspection checks the packaged Community Use notice against the source.

Before preparing a release

- Review the publisher’s use of names, marks and the banner separately.
- The PF2e lead confirmed the system assets and fonts. The review did
  not independently verify each asset license. Keep the banner and marks
  separate from that confirmation.
- Keep existing language codes readable as mechanical labels. Azlanti and
  Nagaji are also needed for restored creature lists. The content review
  traced [Orvian](https://2e.aonprd.com/Languages.aspx?ID=120) to *Rage of
  Elements* and [Rasu](https://2e.aonprd.com/Languages.aspx?ID=82) to
  *The Mwangi Expanse* p. 107. Neither entry ships in the Remaster module.
  Keep both selectable as plain text. The labels are descriptive references
  under review, outside the grant claimed for adapted mechanics.
- Apply the same notice checks to any replacement assets.

## Rules carried by the system

The system and the compendium can be installed separately. The system
packages its own [ORC notice](ORC-NOTICE.md). It credits the following
printed sources using the author lists from their ORC notices.

- Player Core p. 95 and Player Core 2 p. 57 show the proficiency wording
  used in `views/class.json`.
- GM Core pp. 75–76 and 99 cover the budget, party size, creature XP and
  hazard XP calculations in `scripts/xp-calculator.js`.
- Monster Core pp. 6–7 cover the elite and weak adjustments used as
  encounter inputs.

The release check compares the archived notice with the source file.
The notice addresses the game mechanics only. Code rights, names, fonts,
images and distribution terms remain separate checks.

## System code and distribution

The community adaptation builds on the [upstream system](https://github.com/encounterplus/pf2e/tree/832d839211c5d0354c8af2e85d7d9f938c1ff0dc).
The source review through [43ea8a6](https://github.com/encounterplus/pf2e/tree/43ea8a6)
found no general license for the inherited system code. The PF2e lead
confirmed permission for this project’s use of that code. Keep the upstream
credits and notices. This confirmation grants no additional rights to
downstream projects. The rules and [component licenses](licenses/README.md)
cover only the material they identify.

The system has its own repository, release manifest and installer. A catalog
recommendation connects it to the separately maintained content download.
Neither that listing nor a contribution to the upstream project establishes
Paizo approval. Verify the distributor's own permissions for each release.
