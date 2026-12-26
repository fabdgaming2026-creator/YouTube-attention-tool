# সেটআপ

## ফাইল
`auto.py`, `settings.json`, `.github/workflows/daily.yml` (নতুনগুলো দিয়ে পুরোনো বদলান)

## Secrets (Settings → Secrets and variables → Actions)
- GEMINI_API_KEY : aistudio.google.com
- ACEMUSIC_API_KEY : acemusic.ai/api-key
- YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN

## YouTube token
1. console.cloud.google.com → প্রজেক্ট → YouTube Data API v3 Enable
2. Google Auth Platform → External → Publish app (In production)
3. Create client → Web application → Redirect URI: https://developers.google.com/oauthplayground
4. developers.google.com/oauthplayground → গিয়ার → Use your own OAuth credentials
5. Scope ঘরে দুটি, মাঝে স্পেস দিয়ে:
   https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly
6. Authorize → **Farhad Sufi AI** বাছুন → Exchange code for tokens → Refresh token কপি করুন

## চালানো
Actions → daily-video → Run workflow

## সময় বদলানো
settings.json-এর times (২৪ ঘণ্টা, বাংলাদেশ সময়)। সময় ০২:০০-এর পরে রাখুন।
