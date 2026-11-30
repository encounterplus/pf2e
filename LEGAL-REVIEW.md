# Publication and licensing review

Status: **inherited system assets still on hold**. The ORC content review is in
the pf2e-content repository.

This document records a conservative publication boundary. It is not legal
advice. Policies and licenses can change, so their current text must be checked
again immediately before release.

## Package split

1. **This game system** — schemas, forms, views, styling, scripts and
   migrations. It contains no rules records.
2. **pf2e-content** (`encounterplus/pf2e-content`) — the reviewed ORC rules
   records, the Operations Center pages and the Encounter XP Planner record,
   with the complete ORC notice set. Its LEGAL-REVIEW.md covers the ORC
   review, reference sites and staging data.
3. **Rage of Elements (OGL 1.0a)** — maintained and distributed separately.
4. **Personal source modules** — content generated from purchased books,
   including extracted prose or art. These remain private and must not be
   committed or distributed.

## Current legal constraints

### Encounter+ upstream code

This work is derived from `https://github.com/encounterplus/pf2e` at commit
`832d839211c5d0354c8af2e85d7d9f938c1ff0dc`. No explicit license file was
present in that repository when this review was performed. Public visibility
does not by itself grant a general redistribution or relicensing right.

Before publishing binaries or a stand-alone copy, obtain clarification from
the Encounter+ maintainer about the license for the system code and assets.
Preserving the upstream Git history and attribution is required regardless.

### Paizo Community Use Policy

Paizo's Community Use Policy can cover freely available, non-commercial tools
and digital material that use Paizo intellectual property. A compliant project
must remain free and accessible without a paywall or unrelated access hurdles,
must carry Paizo's current required notice, must reproduce applicable author or
artist credits, and must provide visible up-to-date project contact
information. The policy also prohibits copying Paizo's trade dress.

The exact notice required by the policy as of the review date is:

> Pathfinder Second Edition Remaster system for Encounter+ uses trademarks
> and/or copyrights owned by Paizo Inc., used under Paizo's Community Use
> Policy (paizo.com/licenses/communityuse). We are expressly prohibited from
> charging you to use or access this content. Pathfinder Second Edition
> Remaster system for Encounter+ is not published, endorsed, or specifically
> approved by Paizo. For more information about Paizo Inc. and Paizo products,
> visit paizo.com.

The repository notice includes a monitored GitHub contact. Keep that contact
current, and do not claim Paizo or Encounter+ endorsement.

## Asset hold

The current base inherits fonts, textures, a banner, and icons from the
Encounter+ upstream repository. No asset-license inventory accompanied that
repository. In particular, font files named FF Good, Gin, Sabon, and Taroca
must not be assumed redistributable. Book-like backgrounds and borders also
need review against the Community Use Policy's trade-dress restriction.

Before a public release, either:

- obtain and document redistribution permission for each asset; or
- replace it with an original or clearly open-licensed equivalent and record
  its license and source in an asset manifest.

## Publication checklist

- [ ] Encounter+ upstream code license confirmed in writing or in-repository
- [ ] every bundled font and image has a documented redistribution license
- [ ] Paizo trade-dress review completed for inherited system assets
- [x] current Community Use notice included and visible
- [x] project contact method included
- [x] no claim of endorsement by Paizo, Encounter+, Foundry, or Archives of Nethys
- [x] clean-room archive inspection passes before uploading a release
