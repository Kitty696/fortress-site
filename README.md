# Fortress Finances website

The website for fortressfinances.com: 19 static pages, no framework and no build step on the host.

## What is in here

| Path | What it is |
| --- | --- |
| `site/` | The published website. Cloudflare serves this folder as it is. |
| `content.py` | The words: lending pages, questions, process steps, values. |
| `build.py` | The page templates and the business details (phone, email, address, licence numbers, Calendly link). |
| `src/site.css`, `src/site.js` | Styling and behaviour. |
| `src/assets/`, `src/fonts/` | Logos, brand elements and the three brand typefaces. |

## Cloudflare Pages settings

- Framework preset: **None**
- Build command: leave empty
- Build output directory: **site**
- Production branch: **main**

Every push to `main` republishes the site.

## Changing something

1. Edit `content.py` (copy), the block of business details at the top of `build.py`, or the files in `src/`.
2. Run `python3 build.py --site` to rebuild `site/`.
3. Commit and push.

`python3 build.py` on its own writes a preview copy to `dist/`, with links ending in `.html` so it opens from a folder.

## Third-party services

- **Enquiry form** posts to Web3Forms (`FORM_KEY` in `build.py`).
- **Booking** embeds the Calendly event set in `BOOK` in `build.py`.
- `site/_headers` sets the security headers, including the content security policy that allows those two services. A new embed or script from another host has to be added there.

## Before launch

- Confirm with Vault that Credit Representative 570448 covers Fortress Finances Brokerage Pty Ltd.
- Have the lending pages, Privacy Policy and Website terms reviewed by compliance.
- Confirm the lender panel figure and the AFCA member number.
- Send a test enquiry and make a test booking on the live address.
