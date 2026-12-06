# How the entry image was made

## Generation

`news-image.png` is one original illustration generated in this session
(6 December 2026) with an image-generation tool, from this prompt:

> Square editorial newspaper front page illustration, 1024x1024, summing up
> the world news of Saturday 5 December 2026. Clean modern broadsheet design on
> off-white paper. Bold black masthead at the top reading 'THE WORLD IN ONE
> PICTURE' with a dateline beneath it reading 'SATURDAY, 5 DECEMBER 2026'.
> Below, one large lead illustration panel on the left showing a highway
> tunnel mouth at night with thick black smoke and orange flames pouring out,
> a truck and emergency lights, captioned in bold type 'TUNNEL FIRE KILLS 26
> IN CHINA' with sub-caption 'Truck blaze traps bus in Fujian tunnel'. To the
> right, a grid of five smaller illustrated panels, each with a short bold
> headline caption beneath it: (1) a spacecraft with a robotic arm hovering
> over a small grey asteroid in deep space, Earth in the distance, captioned
> 'CHINA SAMPLES ASTEROID'; (2) voters at a polling station in The Gambia, a
> ballot drum with a marble being dropped in, captioned 'GAMBIA VOTES -
> BARROW SEEKS 3RD TERM'; (3) a remote desert copper mine in Pakistan with
> security forces and helicopters, dusty mountains, captioned 'PAKISTAN MINE
> ATTACK - HOSTAGES SEIZED'; (4) a somber US Army base entrance with the
> American flag and a guard, quiet and dignified, no violence shown, no
> person harmed, captioned 'FORT HOOD EXECUTION - FIRST SINCE 1961'; (5) the
> MI6 headquarters building in London with a digital AI network overlay,
> captioned 'MI6 WARNS OF AI PERIL'. Flat editorial illustration style, muted
> colours, crisp legible sans-serif typography, no watermark, no logos.

The raw generation came out at 1600x1600, 2,676,375 bytes
(`media-generation-news-image-20261205-raw-0-fc1e2253-9768-475b-a2bb-698403a2333a.png`,
kept outside this repo for reference, not shipped in it).

## Post-processing (deterministic, local, Pillow)

The competition limits are at most 1024x1024 pixels and 1 MiB, so the raw
image was resized and compressed:

```python
from PIL import Image
im = Image.open('media-generation-news-image-20261205-raw-0-fc1e2253-9768-475b-a2bb-698403a2333a.png').convert('RGB')
im2 = im.resize((1024, 1024), Image.LANCZOS)
im2.save('news-image.png', optimize=True)  # 1,319,209 bytes — still over 1 MiB
im3 = im2.convert('P', palette=Image.ADAPTIVE, colors=256)
im3.save('news-image.png', optimize=True)  # 483,889 bytes
```

Final `news-image.png`: 1024x1024, palette PNG, 483,889 bytes,
SHA-256 `4243c6c146b21551ab57a453cf79a41b82de958d9af130307ecd9ba5eb1b9388`.
The palette version was visually checked: the masthead, dateline and all six
panel headlines remain legible, and all six panels are intact.

## The program

`main.py` does not regenerate the image. It copies `news-image.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`), byte for
byte, after checking the PNG is within the 1024x1024 / 1 MiB limits. No
network, no RNG, no clock: two runs write identical bytes (verified locally,
SHA-256 matches on every run).

## Known minor artefacts in the image

- The Gambia panel shows a voter dropping a paper ballot into a ballot box;
  the Gambia actually votes with marbles. The caption ("GAMBIA VOTES") is
  correct; only the illustrated ballot is a simplification.
- The Fort Hood gate sign reads "FORT HOOD - US ARMY / MAIN GATE" in small
  type; it is legible at 1024px.
- The footer line reads "PRINTED 5 DEC 2026 - PAGE 1 - EDITORIAL
  ILLUSTRATION - NO LOGOS - NEWS SUMMARY".

None of these changes any story fact or headline. The image was kept as
generated, because the composition, all six headlines and the date are
correct.
