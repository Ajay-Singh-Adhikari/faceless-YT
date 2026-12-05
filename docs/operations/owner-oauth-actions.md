# Owner OAuth Actions — the two things only you can do

These two one-time actions unblock the autonomous measurement + learning loop and true unattended running. No code can bypass them (they are account consent + app lifecycle). Everything else is already built or buildable without them.

---

## Action 1 — Authorize the Analytics scope (unblocks the whole data loop)

**Why:** `analytics`, `content-strategy`, `learning-optimizer`, and `weekly-reporter` all need real numbers (views, watch-time, retention, CTR). Without this scope they can only guess, so they're intentionally disabled in `pipeline/skills.registry.json`.

**One-time steps:**
1. **Enable the APIs** (Google Cloud Console → the project your `YT_CLIENT_ID` belongs to → *APIs & Services → Enabled APIs & services → + ENABLE APIS AND SERVICES*):
   - **YouTube Analytics API**
   - **YouTube Data API v3** (likely already enabled for uploads)
2. **Add yourself as a test user** (if the app is still in "Testing"): *OAuth consent screen → Test users → + ADD USERS →* your channel's Google account. (Skip if you do Action 2 first and publish the app.)
3. **Run the auth script** (I built it for this):
   ```bash
   cd /Users/ajay/Downloads/YT && python3 pipeline/auth_analytics.py
   ```
   A browser opens → log in with the **addy_creates** Google account → approve read-only analytics. It writes `YT_ANALYTICS_REFRESH_TOKEN` into `pipeline/.env`.
4. **Verify:** `grep -q YT_ANALYTICS_REFRESH_TOKEN pipeline/.env && echo ok`

**Result:** the analytics skill can be flipped to `enabled: true` and the measurement loop runs on real data.

> Note: the token is read-only (`yt-analytics.readonly` + `youtube.readonly`) — it can never upload or change anything, by design kept separate from the upload token.

---

## Action 2 — Publish the OAuth app to Production (ends the weekly token death)

**Why:** while the OAuth consent screen is in **"Testing"**, Google expires refresh tokens for external apps about every **7 days** (`invalid_grant`) — so any unattended run dies within a week (`yt-oauth-testing-expiry` memory). Publishing to Production removes that expiry.

**One-time steps:**
1. Google Cloud Console → **APIs & Services → OAuth consent screen**.
2. If *Publishing status* = **Testing**, click **PUBLISH APP** → confirm (**"Push to production"**).
3. User type **External** + non-sensitive scopes like these usually need **no Google verification/review** for your own channel; if a verification banner appears for a sensitive scope, you can still use it as the app owner/test user, but completing verification is cleanest for long-term unattended use.
4. **Re-mint the tokens once** after publishing so they're issued under the Production app (they then stop expiring weekly):
   ```bash
   cd /Users/ajay/Downloads/YT
   python3 pipeline/auth_youtube.py       # re-auth upload token
   python3 pipeline/auth_analytics.py     # re-auth analytics token (after Action 1)
   ```

**Result:** refresh tokens survive beyond 7 days → the brain can run unattended (cloud cron) without weekly re-auth.

---

## After both actions
Tell me they're done and I will:
1. Flip `analytics` to `enabled` in the registry + build `pipeline/analytics_pull.py` (writes `state/metrics/<date>.json`).
2. Wire `content-strategy` to run on real metrics (it un-blocks automatically once `analytics` is enabled).
3. Proceed to the learning/optimizer + weekly-reporter, then the cloud split (Phase 5) so your Mac can be off.

Until then, publishing stays OFF (`publish_enabled=false`) and only the safe, non-publishing Stage-1 skills run.
