# Room Studio community gallery

Designs shared by players of the Oxygen Not Included mods **Room Studio** and **Smart Blueprints**.
Room Studio shows everything in `gallery/index.json` in its **Open → Community** tab.

## Sharing a design

1. In Room Studio, open your design and press **Open → Community → Submit this design**.
   Your browser opens the submission form with the design already filled in.
2. Add a short description and press **Submit new issue** (you need a GitHub account).
3. A bot checks the share code within a minute. A moderator then publishes it.

You can also submit by hand: **Issues → New issue → Submit a design**, and paste a share code
(`ONIBP1:...`) from Room Studio's **Share** button or Smart Blueprints' **Copy share code**.

## Moderating

* Every submission gets the `submission` label and a bot comment saying whether its code works.
* To publish: add the **`approved`** label. The bot adds it to `gallery/index.json`, comments and closes the issue.
* To take a design down: add the **`removed`** label to its issue (or delete its entry from `gallery/index.json`).
* To change a published name or description: edit the issue, remove and re-add `approved`.
* Every 6 hours the **Stats** workflow counts each design's downloads and 👍 reactions on its issue
  into `gallery/stats.json` (the game's *Most downloaded* and *Most liked* sorts).
  Run it by hand under **Actions → Stats → Run workflow**.
* Published designs are also files on the **designs** release; the game downloads them from there so
  GitHub counts the downloads. Please don't delete that release.

## Setting up (once)

1. Make this repository **public** with Issues turned on.
2. **Settings → Actions → General → Workflow permissions**: choose **Read and write permissions**.
3. The labels `submission`, `approved`, `removed` and `invalid` are created by the bot on the first submission
   (or create them yourself under **Issues → Labels**).
4. Room Studio reads `https://raw.githubusercontent.com/Cognition15/room-studio-gallery/main/gallery/index.json`.
   The repository name is built into the mod; players can point Room Studio elsewhere with
   `"galleryRepo": "<owner>/<repo>"` in `smart-blueprints/Room Studio/studio-settings.txt`.

## Format

`gallery/index.json`:

```json
{ "format": "room-studio-gallery", "version": 1,
  "designs": [ { "id": "12", "name": "Fossil Hall", "author": "tomas", "room": "Private Bedroom",
                 "description": "...", "pieces": 55, "added": "2026-12-18", "remixOf": "7",
                 "code": "ONIBP1:..." } ] }
```

`gallery/stats.json`: `{ "updated": "...", "designs": { "12": { "downloads": 41, "likes": 3 } } }`

A share code is `ONIBP1:` + base64url (no padding) of the raw-deflated blueprint JSON:
`json.loads(zlib.decompress(base64.urlsafe_b64decode(code[7:] + "=="), -15))`.
