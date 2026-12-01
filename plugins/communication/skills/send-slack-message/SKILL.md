---
name: send-slack-message
description: >
  Draft and send Slack messages: review asks, status updates, questions to a
  teammate, and ticket links posted into a thread. Use when asked to message a
  person, post in a channel or thread, or draft a Slack message.
---

1. Resolve every target before writing. Look up the channel id with a channel search and each person's user id with a user search. Never post to a channel name you have not resolved, and ask if a search returns more than one match.
2. For a thread, read the whole thread first, not just the linked message.
3. Write the text. When the user or the calling skill gives the exact text, use it word for word. Otherwise, invoke the `brief` skill for it, capped at 1 to 3 sentences plus links. Then apply the Slack specifics:
   - links over prose: a review ask is the PR or ticket links and one line of ask
   - mention people with `<@user-id>` and user groups with `<!subteam^group-id>`
4. Send it. Invoking this skill is the go-ahead. When the user or the calling skill asks only for a draft, save it in Slack with the Slack connector's draft tool instead, in the DM, channel, or thread it's for, and send nothing. Slack keeps one draft per conversation, so when one is already there, tell the user instead of replacing it. With no draft tool, show the text with its destination.
5. Reply with the message's link, or with the draft's text and a link to its conversation.
