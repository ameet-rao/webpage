# Setting up Daily Dump

About 15 minutes, done once. Everything is free and stays in your own Google account.

## 1. Backend (Google Apps Script)

1. Go to <https://script.google.com> and click **New project**. Name it "Daily Dump".
2. Replace the contents of `Code.gs` with [`apps-script/Code.gs`](apps-script/Code.gs).
3. Open **Project Settings** (gear icon), turn on **Show "appsscript.json"**, and replace that file with [`apps-script/appsscript.json`](apps-script/appsscript.json).
4. Pick `setup` in the function dropdown and click **Run**. Approve the permissions (Drive, Sheets, Docs, triggers).
   The log shows your **secret key** and the **outbox folder ID**. Copy both.
   This step creates a `Daily Dump/` folder in Drive containing the `Daily Dump DB` sheet, `screenshots/`, `agent/` and `outbox/`.
5. Click **Deploy ▸ New deployment ▸ Web app**, with:
   - Execute as: **Me**
   - Who has access: **Anyone**

   Copy the **Web app URL** (it ends in `/exec`).

Quick test (milestone M1):

```bash
curl -L -d '{"action":"add","key":"YOUR_KEY","content":"raycast.com"}' "YOUR_EXEC_URL"
```

```bash
curl -L "YOUR_EXEC_URL?action=day&key=YOUR_KEY"
```

> If you change `Code.gs` later, use **Deploy ▸ Manage deployments ▸ Edit ▸ New version** so the URL stays the same.

## 2. App (GitHub Pages)

1. In this repo, open **Settings ▸ Pages**. Set **Source: Deploy from a branch**, branch `main`, folder `/ (root)`.
2. Open the Pages URL on your phone.
   - **iPhone:** Safari ▸ Share ▸ **Add to Home Screen**.
   - **Android:** Chrome ▸ ⋮ ▸ **Install app**.
3. Open the app, go to Settings, paste the **Web app URL** and **secret key**, then tap **Connect**. Repeat on your PC in Chrome.

The key is saved only in that device's browser storage. It is never committed to the repo.

Before you set up the backend, you can tap **Try with sample data** to look around.

## 3. Share from Instagram

**Android:** the installed app shows up in the share sheet by itself. Links, text and images all work.

**iPhone:** iOS doesn't let home-screen web apps receive shares, so build a Shortcut instead:

1. In **Shortcuts**, tap **+**, name it **Send to Dump**, open ⓘ, and turn on **Show in Share Sheet**.
   Set it to receive **URLs, Text, Images** from the share sheet.
2. Add these actions:
   - **If** *Shortcut Input* **conforms to** *Image*:
     - **Convert Image** to JPEG
     - **Resize Image** to width 1600 (auto height)
     - **Base64 Encode** the result
     - **Get Contents of URL**: your `/exec` URL, Method **POST**, Request Body **JSON**:
       `action` = `add`, `key` = *your key*, `type` = `image`, `content` = *Base64 Encoded*
   - **Otherwise**:
     - **Get Contents of URL**: same URL, **POST**, **JSON**:
       `action` = `add`, `key` = *your key*, `content` = *Shortcut Input*
   - **End If**, then **Show Notification**: "Added to today's dump ✦"
3. In Instagram, tap **Share ▸ More ▸ Send to Dump**.

The backend figures out whether something is a link, repo or text, and stamps it with today's date (New York time). Thumbnails for Shortcut uploads are filled in automatically the next time the app loads that day.

## 4. Evening agent + "Process now"

The scheduled task **Daily Dump** runs daily at 6:47 pm ET with the prompt in [`agent/PROMPT.md`](agent/PROMPT.md) and the Google Drive, Google Calendar and Firecrawl connectors.

To make the app's **Process now** button start it:

1. Open <https://claude.ai/code/routines>, click **Daily Dump**, then **⋯ ▸ Edit**.
2. In the **Trigger** row, click **+ ▸ API**. Copy the **Fire URL**, then click **Generate token** and copy the token. It's only shown once.
3. In Apps Script, go to **Project Settings** (gear) ▸ **Script Properties** ▸ **Add script property** and add two properties:
   - `FIRE_URL` = the Fire URL
   - `FIRE_TOKEN` = the token
   Then click **Save script properties**.
4. Paste the latest [`apps-script/Code.gs`](apps-script/Code.gs) over your current code and save.
5. Pick **`testProcess`** in the function dropdown and click **Run**. Approve the new permission ("Connect to an external service"). The log should say `"fired":true`, and a run starts in Claude.
6. Go to **Deploy ▸ Manage deployments ▸ pencil ▸ Version: New version ▸ Deploy**.

From then on, tapping **Process now** refreshes the queue, starts Claude, and shows "Claude is working…". The checklist appears by itself when the results land, usually within a few minutes.

## Troubleshooting

| Symptom | Fix |
|---|---|
| "Check your secret key" | The key in the app doesn't match the `KEY` Script Property. |
| "Couldn't reach the script" | Use the `/exec` URL (not `/dev`), and check that access is set to **Anyone**. |
| Items stay at "N waiting" | You're offline, or the script is erroring. Open Apps Script ▸ Executions. |
| Process now says "Update your Apps Script deployment" | You skipped step 6 above. |
| Results never show up | Look in `Daily Dump/outbox/` for an `ERROR - …` file. It means the agent wrote invalid JSON. |
| Haptics don't fire on iPhone | They need iOS 18 or later, and they only fire on taps (iOS doesn't allow them otherwise). |
| Mic button missing | Your browser has no speech recognition. Use the mic on the keyboard instead. |
