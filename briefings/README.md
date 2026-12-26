# Project Daily Webzines (public editorial, not private project access)

Homepage hub: https://seniorlifebusiness.vercel.app/briefings/index.html .
Existing project cards, gated project routes, member edition, original PDFs and reports are unchanged.

Every issue has immutable date-specific public HTML, absolute OG 1200x630 JPG, copy/share controls, source links and optional existing **public** full issue/PDF. Inputs must explicitly say public_editorial:true. Never copy private PDFs, member or customer data, internal plans, private file URLs, credentials or working notes. Region, cleaning (management, platform, residential and public blog guide) are separate public-source editorial; golf reads only public news, not The Pine member edition. CAREBRIDGE branding stays independent; public CTA only to the branded carebridge site. No third-party sending; provide links to owner. Public editorial may be shared by the user.

After drafting or publishing original daily report, create sanitized normalized JSON:
```json
{"public_editorial":true,"date":"YYYYMMDD","question":"issue headline","lead":"short issue overview","items":[{"title":"specific news headline","summary":"concise source-grounded fact","detail":"","insight":"","source":"publisher","date":"source date or checked date","category":"optional category","url":"https://direct-public-source"}]}
```
For trustacademy include exact numeric issue no as `"issue":6`. Use up to 10 verified items normally; actual count (not invented); 3 life tips or trust sections when appropriate. Preserve public facts and source/date/event status. Never claim today's publication merely from an older source. Publish latest only after original public full issue/PDF exists if configured. When the original archive is private, use public editorial alone; no link to original private files. For cleaning, management, domestic cleaning platform, residential cleaning (their own daily webzine), and blog editing room (3 independent public customer tips). The legacy combined carebridge-cleaning is archive-only; do not update it. Keep internal tasks and original files separate.

Project slugs: see projects.json. In a fresh checkout of this repo current main, save the safe JSON OUTSIDE the checkout (never raw protected source). Run:
```sh
python scripts/render_webzine.py --root . --project <slug> --input /tmp/public-issue.json
```
Requires Pillow and Korean NotoSansCJK regular/bold fonts (cloud installed). The output is exactly five project-owned files: briefings/<slug>/<YYYYMMDD>.html, .jpg, .json, manifest.json, index.html. Publish these five files together via GitHub connector create_blob/create_tree/create_commit/update_ref with expected current head; if conflict refetch current main/manifest, regenerate and retry, do not overwrite concurrent changes. Do not modify global index or other project paths. The hub automatically loads each project manifest on entry (dated link and matching image). First published date-specific URL must stay stable and old issues must remain readable; manifest newest-first, no rolling URL in share. If a correction to an already shared day's meaningful image is necessary, use a uniquely dated revision URL and verify rather than relying on messaging-app cache; do not silently change old public facts.
Verify production HTML OG title/image/date, actual distinct JPG dimensions/access, page count vs source, clickable sources, no private URLs or materials. Include verified date-specific share URL in existing morning message and retain original PDF delivery. No need to create extra scheduled tasks. If share image or page not published, report that separately (do not send dead link). User explicitly wants to forward their own messages; never send to their customers without authorization.
