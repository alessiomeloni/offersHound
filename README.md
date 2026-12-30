# offersHound

> A dog that hunts discounts. The big one.

The hound searched Amazon, checked the price history to find fake discounts, and posted the good offers on Telegram and Twitter for the channel @offertenonstop.

Git? No, thanks: my version control was a folder with the date in the name. I kept all of them: you can see me learn, one folder at a time. There is a function called `makeTheShitReady()`. It makes the shit ready.

## A walk through the years

| Folder | What it is |
|---|---|
| `preAlpha/Concepts` | The puppies: AmazonHound, from 0.1 to 0.5. |
| `preAlpha/[date]` | My "Git": snapshots from August 2019 to October 2020. |
| `preAlpha/offersHoundsV2`, `V3` | The "this time I do it well" rewrites. |
| `preAlpha/webPanel` | A web panel that never grew up. |
| `dealsHunter` | The adult dog, on my computer. |
| `dealsHunter/SERVER/dealsHunter` | The adult dog, on the server. This is the last version. |

The `dbs` folders hold the real offers that it found.

## Try it

Put your keys in `data/botConfigs/123456789.json`, and your token and Telegram ID at the end of `diffuser.py`.

```sh
cd dealsHunter/SERVER/dealsHunter
uv run --no-project --python 3.11 --with-requirements ../../../requirements.txt diffuser.py
```

The bot starts, and the full hunt works on simulated pages from 2020: search, discount, message. Amazon now blocks the hound at the door, so it does not find live offers. He is retired, and he earned it.

## What changed since then

- The Italian locale also works on macOS.
- `requirements.txt` has an address that still answers.
- I removed the folders that were exact copies of other folders.

The first commit is the code as I wrote it, without keys and personal data. The second commit is the small push that it needed to start again.

## Vintage code, handle with care

I wrote this in 2018, 2019 and 2020, when I was a kid with a lot of enthusiasm and very little experience.
No AI, no autocomplete that thinks for you: only me, a search engine and too many `print()`.

It is not perfect. There are strange names, brave decisions and comments that I would not write today.
But every line was typed by hand, and today almost nobody does that anymore.
So I keep it like an old vinyl record: it crackles a bit, and that is why it is beautiful.
