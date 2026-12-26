# Project Daily Webzines

Public directory: https://seniorlifebusiness.vercel.app/briefings/index.html .
Owner-only share desk (ChatGPT owner account): https://senior-projects.hockeychoi.chatgpt.site/share-desk .
Existing project cards, protected project routes, private PDFs, member edition, original reports and credentials are distinct and unchanged by webzine publication.

Eight public project slugs: nadaum, agetech, seniorfinance, seniorcare, welldying, trustacademy, seniormice, dear-senior. Their issue has dated public HTML, 1200x630 JPG, copy/share controls, sources, public full issue/PDF. Public hub reads manifests only for these eight, and separately shows six locked project name-only placeholders linking solely to the authenticated owner desk. No private issue data, images, URLs, archives or manifest links appear in that list.

Six nonpublic-project editorial slugs: community, playpark, carebridge-management, carebridge-platform, carebridge-residential, carebridge-blog. These have **no public homepage index, predictable date page, archive or manifest**. The existing public PlayPark national magazine and news are maintained separately on their original site. The former combined cleaning webzine is discontinued. Never publish any of these slugs under the public repository's briefings directory, even if the input is public-source material. Publish via the protected project's writer API, generating random share links. Only the owner signs in to see all 14 links in the share desk. Readers with a particular unguessable link may read its curated, public-source editorial and forward that link; no link exposes internal data or the other private project issues. No recipient tracking or automatic external delivery.

Use this sanitized, public-source editorial input for either kind:
```json
{"public_editorial":true,"date":"YYYYMMDD","question":"issue headline","lead":"short issue overview","items":[{"title":"specific news headline","summary":"concise source-grounded fact","detail":"","insight":"","source":"publisher","date":"source date or checked date","category":"optional category","url":"https://direct-public-source"}]}
```
For trustacademy supply exact numeric issue number as issue. Use verified actual count; no invented content. Distinguish publication/event dates and facts/proposals. Confidential client data, private report PDFs, unpublished blog drafts, personal details, member content, access keys or links to internal routes are prohibited in all editorial inputs. CAREBRIDGE gets management, platform, residential as three separate reports and blog lifestyle tips as fourth distinct guide. Project-specific brand. Preserve all original report/club/private workflow.

PUBLIC PROJECT WORKFLOW:
python scripts/render_webzine.py --root . --project SLUG --input /tmp/public-issue.json
Requires Pillow and Noto Sans CJK. Commit exactly five public project-owned files: briefings/SLUG/YYYYMMDD.html, .jpg, .json, manifest.json, index.html. GitHub latest main tree, expected head, force=false; conflict: fetch current main and regenerate manifest preserving other work. Verify public URLs, date, source links and OG JPG 1200x630. Include day's verified URL in existing owner update alongside existing PDFs.

NONPUBLIC PROJECT SHARE WORKFLOW:
python scripts/render_webzine.py --root . --project SLUG --input /tmp/public-issue.json --private-output /tmp/unique-share-output
For nonpublic slugs renderer requires private-output outside the public repo; emits only sanitized JSON and JPEG. No GitHub commit of these inputs or output.
Get existing connected Site appgprj_6b296670f1ec8191a4cd8a19431149ea (owner, exact https://senior-projects.hockeychoi.chatgpt.site). Use its existing report writer service credentials from get_site: token t=siwc_bypass_bearer_token, OAI-Sites-Authorization: Bearer t and X-Report-Key: HMAC-SHA256(key=t UTF-8, message=reports-writer-v1 UTF-8) hex; only that origin, no redirects, no logging/saving tokens or sharing them with anyone. PUT /api/webzine-share with Content-Type: application/json, {project:SLUG,issue:<safe normalized JSON>,image_base64:<JPG base64>}. Same-day create-once result {project,date,title,count,url,image}; status 200 or 201. GET /api/webzine-share?project=SLUG&date=YYYYMMDD with same server credentials verifies or obtains existing share link. Verify anonymous GET returned url and image (no credentials on recipient requests): HTTP 200, date and OG image match, no private list or links, correct card dimensions, item count/source. The owner desk lists this link automatically; do not log it publicly or publish it in the public directory. Deliver only to the owner in ChatGPT with one-line intro, existing independent report/PDF unchanged. If registration fails, report failure and send original private material to owner only, never publish a dead or predictable public share URL. Do not message actual customers.

All updates preserve prior schedules, original PDF delivery, current access rules, and source materials. Date-specific links prevent moving-link/cached preview confusion. Messaging preview display depends on recipient client; do not claim actual preview verified unless tested.
