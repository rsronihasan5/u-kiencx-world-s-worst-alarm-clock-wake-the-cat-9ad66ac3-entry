# Notes — World's Worst Alarm Clock: Wake the Cat

Judge brief (published): instant caption-free gag first, then expressive
poses/faces, originality, clear uncluttered composition; "detail for its own
sake does not count"; no text in the picture.

Concept chosen over the stock "clock beside cat with a pile of props":
the cat has turned the clock INTO its bed. One scene, one focal pair —
orange cat sprawled across the top of a squashed twin-bell alarm clock,
head pillowed on the right bell, paws draped over the clock's face,
dreaming of a fish; the clock below, bloodshot eyes up, mouth wide open,
sweating, shouting through a megaphone and tickling the belly with a pink
feather while its left bell rings. Floor props (spilled coffee, dropped
cymbal, ignored toy mouse) are the "already tried everything" beats, kept
small so the composition stays uncluttered. No numerals, no letters, no Zzz.

Iterations (each rendered and viewed):
1. First render: cat body read as a pie/hat, cream belly merged with the
   clock face, bells and megaphone hidden behind the cat, feather read as
   a leaf, clock hands crossed the eyes.
2. Bells pushed outward, megaphone enlarged, belly shrunk to a crescent,
   hands shortened, sweat moved onto the wall.
3. Organic Chaikin-smoothed cat silhouette (rump, dipped back, sagging
   underside), megaphone drawn over the cat, fluffy plume feather.
4. Removed baguette-like back highlight and belly plate; megaphone redrawn
   in side view aimed at the cat's cheek; stripe bands instead of slashes.
5. Megaphone lowered clear of the muzzle, feather barbs softened, stripes
   slimmed. Verified legible at 300px: sleeping cat on frantic clock,
   megaphone, feather, dream fish all read at a glance.

Renderer: pure stdlib, 2x supersample + box downsample, deterministic.
Gate: 1024x1024 PNG, well under 1 MiB. Verified as uid 65534 on fresh and
populated output dirs, byte-identical, exit 0; output dir never removed.
