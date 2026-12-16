# The Cannon Lab website

Source for [cannonchem.com](https://cannonchem.com), the website of the Cannon Lab at Occidental College. It is built with [Quarto](https://quarto.org): every page is a plain text file, and the site rebuilds itself whenever a change is saved to the `main` branch.

You can make every everyday update in the browser on GitHub. Open a file, click the pencil icon, make the change, and click **Commit changes**. To add a file or photo, open the folder and use **Add file → Create new file** or **Upload files**. The site updates in about two minutes.

## Everyday updates

### Post news

Each post is a folder in `news/` named `YYYY-MM-DD-short-title`, holding an `index.md` file and any photos.

1. In `news/`, choose **Add file → Create new file** and type the name as `2026-04-02-goldwater-scholar/index.md` (the slash creates the folder).
2. Paste this and edit it:

   ```markdown
   ---
   title: "Kenneth Huang '26 wins Goldwater Scholarship"
   date: 2026-04-02
   image: goldwater.jpg
   ---

   Kenneth was named a 2026 Goldwater Scholar for his work on...

   ![](goldwater.jpg)
   ```
3. Commit, then open the new folder and **Upload files** to add `goldwater.jpg`. Leave out the `image:` line if there is no photo.

The homepage shows the three newest posts, and the News page lists them all. For several photos in a grid, wrap them like this:

```markdown
::: {.post-gallery}
![](photo-1.jpg)

![](photo-2.jpg)
:::
```

### Add or graduate a student

Everyone is in [`people.yml`](people.yml). The comments at the top of that file explain the format.

- **New student:** just add them to `people.yml` (copy any student's entry). When you commit, the website build creates their profile page in `people/students/`, adds the `page:` line for you, and links their card. The student can then fill in their bio as above.
**Graduation:** change `status: current` to `status: alumni` and add a line like `next: PhD in Chemistry, UC Berkeley`. The person moves from the People page to the Alumni page.
- **Photos (optional):** upload a square photo to `assets/people/` and add `photo: /assets/people/name.jpg`. People without a photo get their initials.

### Publications

New papers are added automatically. Every Monday a GitHub Action checks the ORCID record set in [`publications-config.yml`](publications-config.yml). If it finds a new paper, it opens a pull request that adds the paper to [`publications.yml`](publications.yml). Open the pull request, check the entry (add `*` for corresponding authors and list student coauthors under `students:` so they are underlined), and click **Merge**.

To add a paper by hand, copy a block in `publications.yml`. To run the check now, go to **Actions → Check ORCID for new publications → Run workflow**.

### Research areas

Each research area is a Markdown file in [`research/`](research/). Edit the text in place. To add an area, copy one of the files and change its `title`, `description` (the short text on the card), `image` and `order` (its position on the page). Its card appears on the Research page and the homepage.

### Homepage photos

The large homepage photo is picked at random from [`hero.yml`](hero.yml). To add one, upload a landscape photo (about 1200 px wide) to `assets/hero/` and add a block to `hero.yml`.

### Other pages

| Page | File |
| --- | --- |
| Homepage text | `index.qmd` |
| Jeff's page | `people/jeff.qmd` (CV: `files/cannon-cv.pdf`) |
| Teaching | `teaching.qmd` |
| Join the lab | `join.qmd` |
| Menu and footer | `_quarto.yml` |
| Colors and fonts | `styles.scss` |

### Updating the group photo

The homepage and the People page share one photo, `assets/people/group-photo.jpg`. To change it, upload a new landscape photo (about 1800 px wide) with exactly that filename, replacing the old one. Then edit the date in `_variables.yml` (e.g. `"Summer 2027"`), which is used in the caption.

## Letting students help

The repository is public, so students **don't need to be added as collaborators**. A student with a free GitHub account can propose a change to any file. GitHub copies the repository to their account and opens a pull request for you to review, and nothing goes live until you merge it. That is the safest route: a collaborator could commit straight to `main` by mistake. Every past version of every file is kept in the history, so any mistake can be undone.

### Student profile pages (headshot, details, bio)

Every current student has a profile page, `people/students/<first-last>.qmd`, linked from their card on the People page. A student fills it in like this:

1. Open `people/students/<their-name>.qmd` on GitHub and click the pencil icon. Replace the comment block (between `<!--` and `-->`) with a 3–5 sentence bio. Click **Commit changes…** → **Propose changes**.
2. In their proposed change, upload a square headshot (at least 600×600 px, JPG): **Add file → Upload files**, into `assets/people/`, named `<first-last>.jpg`.
3. In `people.yml`, under their own entry, add any of these optional lines:
   ```yaml
     photo: /assets/people/first-last.jpg
     pronouns: she/her
     joined: Summer 2025
     project: One line about their research
     linkedin: https://www.linkedin.com/in/...
   ```
4. Click **Create pull request**. You'll see it under the **Pull requests** tab. Check the green tick (the site built), read the change, and click **Merge**.

A missing photo shows the student's initials, and a missing bio just leaves the space empty, so an unfinished profile still looks fine.

**New student:** add them to `people.yml` with a `page:` line, copy any file in `people/students/`, rename it, and change the name in its two places.
**Graduation:** set `status: alumni` and add a `next:` line. Their card leaves the People page; the profile page stays online but is no longer linked.

## Previewing on your own computer (optional)

Install [Quarto](https://quarto.org/docs/get-started/), then run `quarto preview` in this folder to see the site at a local address that refreshes as you edit.

## How the site is built

- `.github/workflows/publish.yml` renders the site on every push and pull request, so a broken edit shows a red X. It deploys to GitHub Pages from `main` once the repository variable `PAGES_ENABLED` is set to `true`.
- `.github/workflows/update-publications.yml` runs the weekly ORCID check (`scripts/update_publications.py`).
- Old WordPress addresses (such as `/2024/10/24/new-publication/` and `/the-group/`) redirect to their new pages through `aliases:` in each page's front matter.
- `_templates/` holds the layouts for the cards, people, publications and news lists.
