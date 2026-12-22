# CFS Designs US website (preview)

How the site is built and published is in `README.md`; the hand-off notes are in `docs/HANDOFF.md`. Read both before changing anything. Chat with the owner (Sergio) in Portuguese; everything on the site is in English.

## Golden rule: the way of working is kept current (owner, Nov 30 2026)

Owner: "deixe como regra de ouro, assim fica atualizado até as próximas atualizações". The same rule is in every project of the owner.

- This file holds only what a session cannot find out by reading the code: rules, decisions and their reasons. History goes to `docs/decisions-log.md`; the rules of one area go to `docs/rules/<area>.md`, listed in an index here. Keep this file under 35,000 characters.
- What can be undone (code) is changed directly, committed and pushed in small pieces. What cannot be undone (database changes, deleting, emails or documents to customers, licenses, publishing) is done only by the owner or with the owner's explicit OK, with a backup first.
- Every batch of changes is checked before it is called done: type check and tests; a real browser test where the test user can reach the screen; then a code review of the batch, and a security review when sign-in, permissions, server functions or the database changed. Important findings are fixed before the owner publishes. Say plainly what was NOT tested.
- Claude Code itself changes. Before relying on a command, a setting or a "best practice", read the official changelog (https://code.claude.com/docs/en/changelog) instead of memory. About once a month, or when the owner asks, run the health check (`/doctor` with the instruction audit) and bring this file up to date.

## Golden rule: the SQL to run is the last thing in the message (owner, Dec 22 2026)

Owner: "toda vez que você precisar escrever os SQL's, sempre deixar na última linha da mensagem, assim eu não preciso
ficar procurando no texto". Whenever the owner has to run SQL, the chat message ends with it: first the short
explanation and the expected result, then, as the very last thing, the SQL itself in one code block (and the approval
file is still sent). Nothing is written after the SQL. The same rule is in every project of the owner.

## Golden rule: short chat replies (owner, Dec 8 2026)

Owner: "melhor dar uma enxugada nas conversas, está rolando muita coisa". Replies in the chat are short: what was done, what
he does next (one step), what was not tested. No tables or lists unless he asked for a comparison. No repeating drafts
he can read in Outlook.

## Golden rule: company texts are written as the owner (owner, Dec 7 2026)

Owner: "o pessoal está reclamando que as mensagens parecem robôs falando e isso não pega bem pra mim". Every email,
message, announcement or note for people of the company, customers or suppliers is written in English as Sergio
himself would write it, in the first person, ready for him to send. The same rule is in every project of the owner.

- His way: formal, simple, specific, very polite. Short sentences in plain paragraphs, like a person typing an email.
  Examples of his own: "Could the person who placed this order please let me know the prices paid?", "Please proceed
  only with the 16G order. Thank you", "I felt it was important for them to see what was ordered, but I didn't think
  it was necessary to show the prices."
- Starts with "Hi Mark," / "Hi everyone,". Ends with "Thank you," or "Thank you." No signature typed in the draft: the tools cannot add his logo, so a typed one looks different from his standard one. Tell him to add his own with Insert > Signature before sending (owner, Dec 8 2026: "tudo tinha que ser padronizado").
- ONLY THE ESSENTIAL, NO EMBELLISHMENT (owner, Dec 8 2026: "só escrever o essencial, nada de floreamento"; the team
  complains emails are long): at most 3 to 5 short
  sentences between the greeting and "Thank you,". Only what the reader must know or do. No introductions, no
  background, no reasons he did not ask for. If it can be said in one line, it is one line.
- Says the exact thing: the screen, the button, the number, the date, who does what. One subject per message.
- No headings, no emoji, no long dashes; a list only for real steps in order, and short. A blank line between paragraphs (the draft tools lose paragraph spacing: use <br><br>). A comparison of two documents goes in a two-column table, never in sentences (owner, Dec 8 2026: "ser humano nenhum consegue entender desse jeito").
- None of the phrases that sound like a machine or an advertisement: "I hope this finds you well", "I'm excited to",
  "Please don't hesitate", "seamless", "streamline", "leverage", "robust", "key takeaways", "Here's what you need to
  know", and no summary at the end repeating what was said.
- Never promises what does not exist yet: a proposal is called a proposal.
- It goes to his Outlook Drafts (or the chat) for him to read and send; nothing is sent to the company without his OK.
- "Claude" never shows anywhere the company, customers or suppliers see (owner, Dec 8 2026): no claude.ai links, no
  name in files, PDFs, emails or pages. A page for the company is hosted on a CFS address (for example a file in
  `public/` of CFS Core: core.apps.cfsdesignsus.com/<name>.html), never as a claude.ai artifact.

## Golden rule: every change is seen before the owner publishes (owner, Dec 11 2026)

Owner: "eu achei que você sempre conferia as alterações" / "que isso valha para tudo". Nothing goes to the owner to
publish until the changed screen, dialog, PDF or email was seen working: in the browser as the test user, or, when the
test sign-in fails, the same component rendered on its own with made-up data and looked at (screenshot). Automated
tests alone are not proof. If neither is possible, say so BEFORE asking him to publish, never after.

## Golden rule: every fact in a message is checked before the owner sends it (owner, Dec 15 2026)

Owner: "sempre tarde demais, tudo isso tem que ser visto antes de eu mandar a mensagem". Before giving the owner a
message, email or answer that states a fact (who did what, when, how many), check it in EVERY place that records it:
the row itself AND the history / Activity Log / audit tables (pt_panel_history, pt_audit, inv movements, created_by /
updated_by names). An empty field is not "unknown" until the history was read. Never write "we don't know" or ask
someone a question the system can already answer.

## Golden rule: every question sent is followed up (owner, Dec 16 2026, 337=a)

Owner: "e quando é que você iria me lembrar disso?" (Forrest never answered the 2026-55-01 quantities question of Dec 8).
Every question the owner sends to someone (supplier, project manager, customer, employee) is checked 2 working days
later; if nobody answered, he is told, with a short follow-up text to send. The same rule is in every project of the owner.

- A scheduled task on his account runs this every weekday at 8:37 AM ET ("Unanswered questions (2 working days)"):
  it reads his Sent Items, looks for the answers and reports only what is still waiting. It only reads.
- When a session drafts a question for him or he says he sent one, it also says when it will be checked.
