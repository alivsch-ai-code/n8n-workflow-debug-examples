# Case 05: Social content pipeline with LLM choice and human approval

This flagship example connects content creation, user choice, LLM generation,
platform-specific publishing, and two-way communication.

## End-to-end flow

1. **Capture an idea**
   - Slack command or modal
   - WhatsApp or Telegram message
   - Web form
   - RSS feed, trend source, product update, or manual editorial calendar

2. **Select and score**
   - Deduplicate against recent topics
   - Score relevance, timeliness, audience fit, and production effort
   - Flag legal, brand-safety, or factual-check requirements
   - Let the user select, edit, postpone, or reject the idea

3. **User chooses generation settings**
   - LLM provider: OpenAI, Anthropic Claude, Google Gemini, or local Ollama
   - Model profile: fast/cheap, balanced, or highest quality
   - Tone, language, target audience, campaign goal, and call to action
   - Optional image or short-video generation

4. **Generate platform variants**
   - Long-form article or LinkedIn post
   - Short X/Threads/Bluesky/Mastodon variants
   - Instagram/Facebook caption and carousel outline
   - TikTok/YouTube Shorts script and hook
   - Pinterest title/description
   - Reddit community-specific draft
   - WhatsApp/Telegram/Discord/Slack announcement

5. **Human approval**
   - Preview in Slack, WhatsApp, Telegram, or email
   - Buttons: approve, edit, regenerate, change LLM, schedule, reject
   - No public post is published without approval unless the user explicitly
     enables an auto-approve rule for a low-risk channel

6. **Publish or schedule**
   - One adapter job per platform
   - Platform-specific media size, caption, hashtags, links, and UTM parameters
   - Idempotency key per campaign/platform to prevent double posting
   - Retry with backoff and a clear partial-failure report

7. **Interact after publishing**
   - Collect comments, mentions, and direct messages where the platform API
     and account permissions allow it
   - Classify questions, leads, complaints, spam, and urgent issues
   - Draft replies with the selected LLM
   - Human approval before sensitive replies
   - Escalate to Slack/WhatsApp when a person must take over

8. **Learn from results**
   - Store reach, engagement, clicks, leads, and production cost
   - Compare LLM, tone, format, platform, and posting time
   - Feed the results into the next idea score

## Platforms covered

Instagram, Facebook, Threads, WhatsApp, Messenger, TikTok, YouTube, LinkedIn,
X, Pinterest, Reddit, Telegram, Discord, Slack, Bluesky, Mastodon, Twitch,
and Snapchat.

“Covered” does not mean every action is available through every API. Some
platforms require a business account, app review, paid API access, a verified
phone number, or manual posting. See `platform-matrix.md` for the honest
capability and access notes.

## Files

- `social-content-pipeline.workflow.json`: importable n8n workflow skeleton
- `platform-matrix.md`: formats, interaction, access, and automation level
- `architecture.md`: components, data model, security, and failure handling
- `payloads.json`: example idea, user choice, approval, and publish result

## Important boundary

This is a production-shaped example, not a promise that one generic workflow
can post everywhere without platform accounts, API approvals, tokens, media
rights, and policy checks. Each platform adapter must be configured and tested
with the customer's own account.
