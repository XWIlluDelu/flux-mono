---
purpose: OFL obligations for the IBM-derived font and its aggregation inside MIT-licensed Inspire.
---

# Licensing

IBM Plex Mono 2.5.0 and IBM Plex Sans SC 1.1.0 both identify themselves as
OFL-1.1 packages from `ibm/plex`; exact metadata and hashes are fixed by
`sources/manifest.json`. Their license reserves only the name `Plex` and grants
permission to use, study, copy, merge, embed, modify, redistribute, and sell
modified or unmodified copies subject to the OFL conditions
(`sources/OFL-IBM-PLEX.txt`).

Flux Mono SC is therefore permitted when it observes four boundaries:

- keep IBM's copyright and `Plex` Reserved Font Name declaration;
- use no `Plex` primary family, menu, PostScript, or CSS identity;
- distribute every modified font component under OFL-1.1 with the license text;
- mention IBM only as factual upstream attribution, never endorsement.

The official OFL modification guide additionally recommends adding the
modifier's copyright, recording changes in `FONTLOG.txt`, and shipping the OFL
and FONTLOG with the result:
<https://openfontlicense.org/how-to-modify-ofl-fonts>.

Inspire's MIT license governs its application code. OFL aggregation does not
relicense the surrounding application: the OFL guidance says only portions based
on the Font Software remain OFL and explicitly permits bundling with differently
licensed software. Inspire must nevertheless ship the Flux copyright, notice,
and OFL text with every redistributed font copy:
<https://openfontlicense.org/how-to-use-ofl-fonts>.

No additional Reserved Font Name is declared for Flux Mono SC. This avoids
turning a personal derivative's name into a separate brand-control mechanism,
while IBM's inherited `Plex` reservation remains binding.
