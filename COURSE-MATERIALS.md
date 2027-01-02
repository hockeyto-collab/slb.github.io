# Student course material release
The education page shows the public cover and introduction. Full PNU student PDF delivery is through the fixed Vercel function `https://slb-course-access.vercel.app/api/pnu-course-material` only; the server checks the course code before returning PDF bytes.

- Store the password-protected final PDF in the existing private Vercel Blob store `slb-private-course-materials`, pathname `pnu-lifecare-2027/current.pdf`. Update the private object (allowOverwrite) using authorized storage credentials. Verify bytes/hash and password restriction. Never include PDFs in this public repository or expose an object URL, Blob token or student access code in HTML, scripts, or committed source.
- For new editions, update only the public cover, edition, and page-count text, while preserving the auth form/action. Update the private PDF before publishing changes to its public cover/page count.
- Test unauthenticated requests to the old static path on both hosting domains, wrong password, successful authenticated download, and no-store response headers.
- Historic encrypted copies in earlier public commits are not removed by this workflow.

The GitHub Pages and main Vercel site are static mirrors. Deploy the gate source (`api/pnu-course-material.js`, `package.json`, `package-lock.json`) to the dedicated existing Vercel project `slb-course-access` if the server handler needs updating; do not create a new project. The course code and Blob access are held in its environment variables.
