# CFS Designs US website (preview)

How the site is built and published is in `README.md`; the hand-off notes are in `docs/HANDOFF.md`. Read both before changing anything. Chat with the owner (Sergio) in Portuguese; everything on the site is in English.

## Golden rule: the way of working is kept current (owner, Nov 30 2026)

Owner: "deixe como regra de ouro, assim fica atualizado até as próximas atualizações". The same rule is in every project of the owner.

- This file holds only what a session cannot find out by reading the code: rules, decisions and their reasons. History goes to `docs/decisions-log.md`; the rules of one area go to `docs/rules/<area>.md`, listed in an index here. Keep this file under 35,000 characters.
- What can be undone (code) is changed directly, committed and pushed in small pieces. What cannot be undone (database changes, deleting, emails or documents to customers, licenses, publishing) is done only by the owner or with the owner's explicit OK, with a backup first.
- Every batch of changes is checked before it is called done: type check and tests; a real browser test where the test user can reach the screen; then a code review of the batch, and a security review when sign-in, permissions, server functions or the database changed. Important findings are fixed before the owner publishes. Say plainly what was NOT tested.
- Claude Code itself changes. Before relying on a command, a setting or a "best practice", read the official changelog (https://code.claude.com/docs/en/changelog) instead of memory. About once a month, or when the owner asks, run the health check (`/doctor` with the instruction audit) and bring this file up to date.
