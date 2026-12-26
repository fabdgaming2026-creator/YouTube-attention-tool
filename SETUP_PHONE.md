# ফোনে সেটআপ (Chrome, "Desktop site" চালু রাখুন)

## ১. GitHub
1. নতুন **Private** repository বানান: `sufi-auto`
2. `auto.py` আপলোড করুন।
3. Add file → Create new file → নাম লিখুন `.github/workflows/daily.yml` → `daily.yml`-এর লেখা পেস্ট → Commit।
4. Create new file → `songs/readme.txt` বানান। তারপর songs ফোল্ডারে MP3 আপলোড করুন (নাম: 001.mp3, 002.mp3…)।
5. ইচ্ছা হলে একইভাবে `images` ফোল্ডারে ছবি দিন।

## ২. Google
1. aistudio.google.com থেকে API key নিন।
2. console.cloud.google.com: প্রজেক্ট → YouTube Data API v3 Enable।
3. Google Auth Platform: External → অ্যাপ **Publish (In production)** করুন, নইলে ৭ দিন পর টোকেন বাতিল হয়।
4. Create client → Web application → Redirect URI: `https://developers.google.com/oauthplayground`
5. developers.google.com/oauthplayground → গিয়ার আইকন → Use your own OAuth credentials → Client ID ও Secret দিন।
6. Scope লিখুন `https://www.googleapis.com/auth/youtube.upload` → Authorize → চ্যানেল বাছুন (সতর্কতা এলে Advanced → Continue) → Exchange code for tokens → **Refresh token** কপি করুন।

## ৩. গোপন তথ্য
repository → Settings → Secrets and variables → Actions → New repository secret:
`GEMINI_API_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`

## ৪. পরীক্ষা
Actions → daily-video → Run workflow। সবুজ টিক হলে YouTube Studio-তে তিনটি প্রাইভেট ভিডিও দেখুন।

## ৫. পুরো অটো
ভিডিও ঠিক থাকলে Variables ট্যাবে `PUBLISH_MODE` = `schedule` দিন।
প্রকাশ হবে: শর্ট ১২:০০, লং ১৮:০০, শর্ট ২১:০০ (auto.py-র TIMES-এ বদলানো যায়)।
