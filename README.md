# Room Studio community gallery

Room and base designs for **Oxygen Not Included**, shared by players of the mods **Room Studio** and
**Smart Blueprints**. Everything here shows up in the game: in Room Studio, press **Open → Community**.
From there you can open a design, save it to your blueprints and build it with Smart Blueprints.

## Sharing your design

1. In Room Studio, open your design and press **Open → Community → Submit this design**.
   Your browser opens the submission form with the design already filled in.
2. Add a short description and press **Create** (you need a free GitHub account).
3. Within a minute a bot checks the share code and comments. A moderator then publishes it,
   usually within a few days.

You can also submit by hand: **Issues → New issue → Submit a design**, and paste a share code
(`ONIBP1:...`) from Room Studio's **Share** button or Smart Blueprints' **Copy share code**.

Designs built on another gallery design are linked to it as remixes. Room Studio fills that in for you.

## Rules

* Share your own designs, or ones you have the maker's permission to share.
* Shared designs may be downloaded, built, changed and re-shared by everyone.
* Keep names and descriptions friendly. Moderators may edit or remove anything.

## Likes and downloads

Give a design a 👍 on its submission issue to like it (the **Like on GitHub** button in Room Studio opens it).
Likes and downloads are counted every few hours for the gallery's *Most liked* and *Most downloaded* sorts.

## Something wrong with a design?

Use **Issues → New issue → Report a design**.

---

### For moderators

* Every submission gets the `submission` label and a bot comment saying whether its share code works.
* Publish: add the **`approved`** label. The bot adds it to `gallery/index.json`, comments and closes the issue.
* Take down: add the **`removed`** label to its submission issue.
* Change a name or description: edit the issue, then remove and re-add `approved`.
* The **Stats** workflow (every 6 hours, or **Actions → Stats → Run workflow**) writes `gallery/stats.json`.
* Published designs are also files on the **designs** release; the game downloads them from there so
  GitHub counts the downloads. Don't delete that release.
* Settings needed: Issues on; **Settings → Actions → General → Workflow permissions → Read and write**.

### Format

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
