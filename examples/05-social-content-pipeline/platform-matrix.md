# Platform matrix

Automation level means what is realistically possible with official APIs,
customer-owned business accounts, and human approval. It is not a guarantee
for a personal account or an unapproved app.

| Platform | Formats | Publishing | Interaction | Access / limits | Automation |
|---|---|---|---|---|---|
| Instagram | Feed, carousel, Reels, Stories | Business/Creator account via Meta Graph API | Comments, mentions, DMs with permissions | Meta app review, linked Facebook Page, media rules | High for feed/Reels, medium for Stories/DMs |
| Facebook | Page posts, photos, video, Reels, events | Page publishing via Graph API | Page comments and Messenger inbox | Page access token, app review for some features | High |
| Threads | Text, image, video, link posts | Threads API for authorized profiles | Replies and mentions where API allows | Meta developer app and user authorization | Medium-high |
| WhatsApp | Template messages, text, media, buttons, lists | WhatsApp Business Platform | Two-way customer conversations | Verified business number, opt-in, templates outside 24-hour window | High for opted-in service chats |
| Messenger | Text, media, buttons, quick replies | Page inbox via Messenger Platform | Customer DMs | Facebook Page, app permissions, messaging policy | High |
| TikTok | Short video, photo posts | Content Posting API for approved apps/accounts | Comments where API allows | App review, account authorization, content rules | Medium |
| YouTube | Long video, Shorts, community where eligible | YouTube Data API upload | Comments and moderation | Google OAuth, quota, upload verification | High for uploads |
| LinkedIn | Personal/company posts, articles, documents, video | LinkedIn API with approved product access | Comments and reactions | App/product approval, member vs organization permissions | Medium |
| X | Posts, threads, media, polls | X API | Mentions, replies, DMs depending on tier | Paid API tiers and rate limits | Medium-high |
| Pinterest | Pins, idea/video pins | Pinterest API | Comments and saves analytics | Business account and app approval | High |
| Reddit | Community posts, comments | Reddit API/OAuth | Comments, modmail where permitted | Subreddit rules, OAuth, spam policy | Medium, community-sensitive |
| Telegram | Channel/group posts, media, polls, buttons | Bot API | Bot chats, inline buttons, group interaction | Bot must be admin/member | High |
| Discord | Channel messages, embeds, threads, polls | Bot API/webhooks | Slash commands, buttons, DMs | Bot permissions and server setup | High |
| Slack | Channel messages, modals, buttons, canvases/files | Slack Web API | Approvals, threads, DMs, commands | Workspace app installation | High |
| Bluesky | Posts, threads, images, video | AT Protocol API | Replies, mentions, DMs where supported | App password/OAuth, rate limits | High |
| Mastodon | Posts, media, polls | Instance API | Replies, mentions, DMs | Instance rules and account token | High |
| Twitch | Stream announcements, clips, schedule, chat | Twitch API | Chat, whispers where permitted | Broadcaster authorization, chat rules | Medium |
| Snapchat | Stories, Spotlight, ads | Limited business/creative and ads APIs | Limited organic interaction | Partner/business access, manual steps often required | Low-medium |

## Adapter rule

Every platform gets its own adapter with:

- account and token reference, never a token in the workflow export
- supported formats and media dimensions
- caption and hashtag limits
- scheduling capability
- comment/DM capability
- rate limits and retry policy
- idempotency key
- manual fallback task when API publishing is unavailable
