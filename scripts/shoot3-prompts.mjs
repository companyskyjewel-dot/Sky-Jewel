// Gemini prompts for the third shoot (2-12-2026): 5 navy scenes per piece.
// Same recipe as shoot2 (scenes for pair / ring live in shoot2-prompts.mjs and in the browser's
// localStorage.sjcP); this file adds the 47 new descriptions and the necklace scenes.
// usage: node scripts/shoot3-prompts.mjs            -> JSON {D, S} to merge into localStorage.sjcP
export const D = {
  "oval-drop-huggies": ["pair", "each earring is a polished yellow gold huggie hoop with a small jump ring, from which hangs a large oval lab-grown diamond (long axis horizontal, east-west) in a yellow gold crown setting with small claws", "yellow gold"],
  "pear-solitaire-necklace": ["necklace", "a fine yellow gold cable chain with a single pear-shaped diamond set sideways (lying east-west, point to one side) in a slim three-claw setting at the centre", "yellow gold"],
  "emerald-baguette-halo-ring": ["ring", "a cocktail ring: a large emerald-cut green emerald in a polished yellow gold bezel, framed by a rectangular halo of baguette diamonds with small round diamonds at the corners, on a slim yellow gold band", "yellow gold"],
  "rainbow-sapphire-eternity-ring": ["ring", "an eternity ring: square cushion sapphires in a rainbow of colours (blue, violet, pink, red, orange, yellow, green) alternating all around with pairs of small round white diamonds, in yellow gold", "yellow gold"],
  "cushion-halo-ring-rose": ["ring", "an engagement ring: a cushion-cut diamond in white gold claws surrounded by a halo of small round diamonds, on a rose gold band with white pavé diamonds along the top half", "rose gold and white gold"],
  "frosted-band-white": ["ring", "a plain white gold wedding band about 5 mm wide with a frosted (sandblasted) matte centre stripe between two narrow bright polished edges, no stones", "white gold"],
  "wide-band-solitaire-yellow": ["ring", "a wide tapered yellow gold band, widest at the top, with a single round brilliant diamond in a white gold four-claw setting sunk between the shoulders", "yellow gold"],
  "yellow-sapphire-baguette-halo-ring": ["ring", "a cocktail ring: a large cushion-cut yellow sapphire framed by a rounded halo of tapered baguette diamonds radiating outwards in white gold, on an open yellow gold gallery and split yellow gold band", "yellow and white gold"],
  "oval-halo-ring-rose": ["ring", "an engagement ring: an oval diamond (long axis along the finger) in white gold claws inside a halo of small round diamonds, on a slim rose gold band with white pavé diamonds along the top", "rose gold and white gold"],
  "emerald-bezel-baguette-ring": ["ring", "a cocktail ring: a cushion-cut green emerald in a thick polished yellow gold bezel, with two baguette diamonds standing upright on each side, on an architectural yellow gold gallery and band", "yellow gold"],
  "sapphire-deco-ring": ["ring", "an art deco cocktail ring: a large emerald-cut deep blue sapphire in claws, with stepped tiers of baguette diamonds on each shoulder, in white gold", "white gold"],
  "ruby-halo-ring": ["ring", "a cocktail ring: a large cushion-cut red ruby in yellow gold claws surrounded by a halo of round brilliant diamonds, on a yellow gold band", "yellow gold"],
  "flush-solitaire-band-white": ["ring", "a flat white gold band about 5 mm wide with a single round diamond set inside a square window at the top, flush with the band", "white gold"],
  "crossover-pave-ring": ["ring", "an open crossover ring: two white gold ribbons each paved with a line of round diamonds cross over each other in a bold X on top of the finger, with open spaces between them", "white gold"],
  "twist-pave-band": ["ring", "a slim white gold band made of two twisted strands, one polished plain and one paved with tiny round diamonds, winding around each other, no centre stone", "white gold"],
  "twist-solitaire-ring": ["ring", "an engagement ring: a round brilliant diamond in a raised six-claw white gold setting on a band of two twisted strands, one polished and one paved with tiny diamonds", "white gold"],
  "princess-channel-ring": ["ring", "an engagement ring: a princess-cut square diamond in four claws on a white gold band channel-set with a row of small princess-cut diamonds along the shoulders", "white gold"],
  "cushion-halo-ring-yellow": ["ring", "an engagement ring: a cushion-cut diamond inside a white gold cushion-shaped halo of small diamonds, on a plain polished yellow gold band", "yellow and white gold"],
  "rose-solitaire-ring": ["ring", "a classic solitaire: a round brilliant diamond held high in four claws on a slim plain polished rose gold band", "rose gold"],
  "flower-halo-ring": ["ring", "a cocktail ring: a round diamond at the centre of an open flower with scalloped petals outlined in rose gold pavé diamonds and white gold, on a white gold band with pavé shoulders", "rose gold and white gold"],
  "half-eternity-band-yellow": ["ring", "a fine yellow gold band with seven round brilliant diamonds set side by side in shared claws across the top", "yellow gold"],
  "pave-shoulder-solitaire-rose": ["ring", "an engagement ring: a round brilliant diamond in a white gold four-claw head on a rose gold band with a row of channel-set round diamonds along each shoulder", "rose gold"],
  "cushion-pave-solitaire-yellow": ["ring", "an engagement ring: a cushion-cut diamond in four white gold claws on a yellow gold band set with small round diamonds along the top and sides", "yellow gold"],
  "bypass-halo-ring": ["ring", "an engagement ring: a round diamond in a halo of small diamonds, held in a bypass yellow gold band whose two pavé-set ends sweep around the halo in a swirl", "yellow gold"],
  "yellow-sapphire-three-stone-ring": ["ring", "a three-stone cocktail ring: a large emerald-cut yellow sapphire in yellow gold claws flanked by two trapezoid-cut white diamonds, on a slim yellow gold band", "yellow gold"],
  "sunburst-halo-ring": ["ring", "an engagement ring: a round brilliant diamond surrounded by a sunburst halo of larger round diamonds in pointed claws, on a slim yellow gold band with pavé diamonds on the shoulders", "yellow gold"],
  "triple-row-solitaire-ring": ["ring", "a wide white gold ring of three parallel rows paved with round diamonds that wave gently around the finger, with a round brilliant solitaire in claws set across the rows at the top", "white gold"],
  "pink-crossover-cocktail-ring": ["ring", "a sculptural cocktail ring: a pink cushion-cut centre stone in a diamond halo where two big arches of baguette and round white diamonds cross in an X, on a wide polished yellow gold band", "yellow and white gold"],
  "pear-halo-ring-rose": ["ring", "an engagement ring: a pear-shaped diamond (point up) in a white gold halo of small diamonds, on a plain polished rose gold band", "rose gold and white gold"],
  "radiant-vintage-ring": ["ring", "an engagement ring: an elongated radiant-cut diamond in four claws on a white gold band of milgrain-edged links each set with a small diamond, vintage style", "white gold"],
  "oval-pave-solitaire-yellow": ["ring", "an engagement ring: an oval diamond (long axis along the finger) in white gold claws above a yellow gold band paved with small round diamonds across the top", "yellow gold"],
  "split-shank-solitaire": ["ring", "an engagement ring: a round brilliant diamond in a white gold head on a yellow gold band that splits into two pavé-set rows on each shoulder", "yellow gold"],
  "emerald-cut-halo-ring": ["ring", "an engagement ring: an emerald-cut diamond in a rectangular white gold halo of small diamonds, on a plain polished yellow gold band", "yellow and white gold"],
  "sculpted-pave-ring": ["ring", "a sculpted white gold dome ring: a round diamond set into the top of a wavy polished band whose curved sides are fully paved with small diamonds", "white gold"],
  "classic-solitaire-yellow": ["ring", "a classic solitaire: a round brilliant diamond in four white gold claws on a slim plain polished yellow gold band", "yellow gold"],
  "pave-solitaire-yellow": ["ring", "an engagement ring: a round brilliant diamond in four white gold claws above a yellow gold band set with a row of round diamonds across the top", "yellow gold"],
  "marquise-bypass-ring": ["ring", "a modern ring: a large marquise diamond held vertically at its two tips by two sweeping polished yellow gold bands that pass around it in a bypass", "yellow gold"],
  "emerald-three-stone-white": ["ring", "a three-stone engagement ring: an emerald-cut diamond in claws flanked by two trapezoid diamonds, on a plain white gold band", "white gold"],
  "rainbow-baguette-band": ["ring", "a wide yellow gold half-eternity band: a row of baguette sapphires in a rainbow (pink, red, blue, teal, green, yellow, orange) edged above and below by a row of small round white diamonds", "yellow gold"],
  "channel-band-rose": ["ring", "a rounded rose gold band with a row of round brilliant diamonds channel-set across the top", "rose gold"],
  "x-link-eternity-ring": ["ring", "an eternity ring: round white diamonds in white gold settings all around the band, separated by small polished yellow gold X-shaped links, with a slightly larger diamond at the top", "yellow and white gold"],
  "twin-halo-split-ring": ["ring", "a white gold ring: two round diamonds side by side, each in its own halo of small diamonds, between the split pavé-set shoulders of a wide band", "white gold"],
  "oval-hidden-halo-yellow": ["ring", "an engagement ring: an oval diamond (long axis along the finger) in claws over a hidden halo, on a fine yellow gold band dotted with small diamonds", "yellow gold"],
  "east-west-emerald-band": ["ring", "a wide polished yellow gold band, widest at the top, with an emerald-cut diamond set sideways (east-west) flush into the top in a white gold frame", "yellow gold"],
  "princess-tension-band-white": ["ring", "a flat white gold band with a square princess-cut diamond held between the two ends of the band at the top (tension style)", "white gold"],
  "toi-et-moi-pear-radiant": ["ring", "a toi-et-moi ring: a pear-shaped diamond and a radiant-cut rectangular diamond set side by side in claws on a slim polished yellow gold band", "yellow gold"],
  "asscher-pave-ring-white": ["ring", "an engagement ring: a square asscher (step-cut) diamond in four claws on a white gold band set with round diamonds along the top", "white gold"],
};

// necklaces (first shoot recipe: velvet roll, worn, bust, driftwood, velvet folds)
export const NECKLACE = {
  "A-roll": "the necklace laid in a graceful curve over a soft roll of rich deep navy blue velvet, the whole frame navy velvet with gentle folds and a soft sheen; a single soft beam of window light makes the diamond sparkle brilliantly; a few tiny white baby's breath flowers softly out of focus in one corner.",
  "C-worn": "the necklace worn by an elegant Indian woman, close-up of her neck and collarbones, framed from the lips down so only the lower face shows, warm natural skin, a deep navy blue velvet top with a wide neckline; background rich deep navy blue velvet; soft window light; realistic necklace size.",
  "B-bust": "the necklace displayed on a smooth deep navy blue velvet jewellery bust, centred, the chain hanging naturally; dark navy studio background with a soft gradient; one soft key light from the upper left, crisp sparkle.",
  "D-driftwood": "the necklace draped over a gnarled, weathered driftwood branch that crosses the frame diagonally; deep navy blue studio background with a soft gradient, darker at the edges; one soft key light from the upper left, gentle rim light, crisp diamond sparkle.",
  "E-folds": "the necklace resting among deep folds of rich navy blue velvet, the chain following the folds; soft directional light from the upper left so the diamond sparkles brilliantly against the blue.",
};

if (process.argv[1]?.endsWith("shoot3-prompts.mjs")) console.log(JSON.stringify({ D, S: { necklace: NECKLACE } }));
