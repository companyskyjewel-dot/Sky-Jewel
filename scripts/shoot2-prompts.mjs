// Gemini prompts for the second shoot (27-11-2026): 5 navy scenes per piece, same recipe as
// the first 15 (earrings: velvet / ear / branch / hands / pebble).
// usage: node scripts/shoot2-prompts.mjs [id] [scene]   -> prints JSON (or one prompt)
const P = {
  "emerald-pear-cluster-earrings": ["pair", "each earring is, from top to bottom: a round brilliant diamond in a fine pavé diamond halo, two marquise diamonds side by side each in a pavé halo, another round brilliant diamond in a pavé halo, and at the bottom a large pear-shaped green emerald (point up) framed by a pavé diamond halo, all set in yellow gold", "yellow gold"],
  "twin-solitaire-drop-earrings": ["pair", "each earring is a round brilliant diamond stud in a white gold four-claw setting, a slim polished white gold bar hanging below it, then a cluster of three round diamonds in claw settings, and one more round diamond swinging at the very bottom", "white gold"],
  "rainbow-baguette-huggies": ["pair", "each earring is a small yellow gold huggie hoop channel-set all around with baguette-cut sapphires in a rainbow gradient: red, orange, yellow, green, teal, blue, violet and pink", "yellow gold"],
  "rose-inside-out-hoops": ["pair", "each earring is a medium rose gold hoop set with a single row of round brilliant diamonds in claw settings along the front face and also along the inside face (inside-out hoop)", "rose gold"],
  "clover-pave-studs": ["pair", "each earring is a four-leaf clover stud: four pear-shaped diamonds (points to the centre) each framed by a fine pavé diamond outline, around a small round diamond centre, in white gold", "white gold"],
  "crescent-swirl-studs": ["pair", "each earring is a round brilliant diamond solitaire in a six-claw setting, cradled on one side by three sweeping crescent arcs of pavé diamonds, in yellow gold; the two earrings are mirror images", "yellow gold"],
  "hexagon-halo-studs": ["pair", "each earring is a round brilliant diamond centre stone framed by a hexagon-shaped double row of pavé diamonds, white setting with a yellow gold post", "white gold"],
  "baguette-princess-studs": ["pair", "each earring is an emerald-cut baguette diamond set just above a square princess-cut diamond, both slightly angled, in yellow gold claw settings", "yellow gold"],
  "flower-cluster-studs": ["pair", "each earring is a small flower cluster stud: one round diamond in the centre surrounded by eight small pointed diamond petals, white setting with a yellow gold post", "white gold"],
  "elephant-trio-brooch": ["brooch", "a brooch of three elephants (a small one, a large one in the middle and a medium one with its trunk raised), each fully paved with white diamonds and with a red ruby eye, walking in a line along a sculpted yellow gold bamboo branch made of two staggered bamboo stalks", "white and yellow gold"],
  "hummingbird-brooch": ["brooch", "a hummingbird brooch in flight: body, head and feathered wings and tail fully paved with white diamonds, a long slim white gold beak, an emerald-cut diamond in the chest, a tiny blue sapphire eye, and a small pear diamond drop hanging below the tail", "white gold"],
  "pear-solitaire-studs": ["pair", "each earring is a single pear-shaped diamond solitaire (point up) in a fine yellow gold three-claw setting", "yellow gold"],
  "emerald-cut-solitaire-studs": ["pair", "each earring is a single emerald-cut diamond solitaire (rectangular step cut, long side vertical) in a yellow gold four-claw setting", "yellow gold"],
  "marquise-solitaire-studs": ["pair", "each earring is a single marquise-cut diamond solitaire lying horizontally (pointed tips to the left and right), in a yellow gold claw setting. IMPORTANT ORIENTATION: the long axis of each stone runs HORIZONTALLY, left to right (east-west), exactly as in the photo; never rotate the stone to vertical. When worn on the ear the stone still lies sideways, wider than it is tall", "yellow gold"],
  "round-solitaire-studs-white": ["pair", "each earring is a single round brilliant diamond solitaire in a white gold four-claw basket setting", "white gold"],
  "oval-solitaire-studs": ["pair", "each earring is a single oval diamond solitaire lying horizontally, in a yellow gold four-claw setting", "yellow gold"],
  "half-bezel-solitaire-studs": ["pair", "each earring is a single round brilliant diamond held between two polished curved yellow gold walls on its left and right sides (half-bezel / tension style), open at the top and bottom", "yellow gold"],
  "bezel-pear-drop-earrings": ["pair", "each earring is a round brilliant diamond stud in a claw setting with a pear-shaped diamond (point up) in a thin yellow gold bezel hanging below it", "yellow gold"],
  "trillion-halo-studs": ["pair", "each earring is a round brilliant diamond centre stone framed by a rounded triangle (trillion-shaped) halo of pavé diamonds, point down", "white gold"],
  "emerald-halo-studs": ["pair", "each earring is an emerald-cut diamond (long side vertical) in a white gold claw setting, surrounded by two separate rectangular pavé diamond halos with an open dark gap between them", "white gold"],
  "emerald-illusion-studs": ["pair", "each earring is a small rectangle: three baguette diamonds side by side in the centre, framed by two rows of pavé round diamonds, so it looks like one emerald-cut stone, in yellow gold", "yellow gold"],
  "yellow-inside-out-hoops": ["pair", "each earring is a large yellow gold hoop set with a single row of round brilliant diamonds in claw settings along the front face and also along the inside face (inside-out hoop)", "yellow gold"],
  "rainbow-channel-hoops": ["pair", "each earring is a wide yellow gold half hoop with a centre channel of square princess-cut sapphires in a rainbow (red, pink, violet, blue, green, yellow, orange) between two rows of small round diamonds", "yellow gold"],
  "graduated-drop-earrings": ["pair", "each earring is a gently curving line of round brilliant diamonds in yellow gold claw settings, graduating from a large stone at the top to small stones at the bottom, finished with a tiny dangling diamond", "yellow gold"],
  "sapphire-halo-ring": ["ring", "a cocktail ring: a large cushion-cut deep blue sapphire in claws, surrounded by a halo of round brilliant diamonds, on a slim white gold band", "white gold"],
};

const KEEP = (kind) => `Do not redesign ${kind === "pair" ? "them" : "it"}: keep every stone's shape, size, count, colour and arrangement and the metal exactly as photographed; do not add or remove stones.`;
const TAIL = (focus) => `Photorealistic luxury jewellery editorial photography, 85mm lens, shallow depth of field, ultra sharp focus on ${focus}, portrait 4:5. No text, no logos.`;

const SCENES = {
  pair: {
    "A-velvet": "the pair lying side by side on softly draped, rich deep navy blue velvet cloth with gentle folds and a soft sheen, the whole frame navy blue velvet; a single soft beam of window sunlight falls across the earrings so the diamonds sparkle brilliantly against the dark blue; a few tiny white baby's breath flowers softly out of focus in one corner as the only white accent.",
    "C-ear": "one earring worn on the earlobe of an elegant Indian woman, close-up side profile of her ear, jawline and neck, dark hair in a smooth low bun, warm natural skin, realistic size on the ear; the background is rich deep navy blue velvet drapery; a few soft, out-of-focus white baby's breath flowers in the lower foreground; soft window light making the diamonds sparkle brilliantly.",
    "D-branch": "the pair hanging side by side from a gnarled, weathered driftwood branch that crosses the frame diagonally; deep navy blue studio background with a soft gradient, darker at the edges; one soft key light from the upper left, gentle rim light, realistic soft contact shadows, crisp diamond sparkle.",
    // studs and post-back drops (saved as D-branch): hanging made Gemini add hooks
    "D-stud": "the two stud earrings resting side by side on top of a gnarled, weathered driftwood branch that crosses the frame diagonally, shown exactly as studs with straight posts and butterfly backs (no hooks, no wires, nothing hanging); deep navy blue studio background with a soft gradient, darker at the edges; one soft key light from the upper left, gentle rim light, realistic soft contact shadows, crisp diamond sparkle.",
    // marquise redo: plain D-hands kept turning the stones vertical
    "D-hands-h": "the two earrings held delicately between the fingertips of two elegant hands with natural nude manicured nails, one earring in each hand, each earring turned sideways so the long axis of the stone is horizontal (pointed tips facing left and right, the stone wider than it is tall), the fingertips pinching it from above and below, the hands wearing soft deep navy blue velvet sleeves; background rich deep navy blue velvet; soft directional window light making the diamonds sparkle brilliantly.",
    "D-hands": "the two earrings held delicately between the fingertips of two elegant hands with natural nude manicured nails, one earring in each hand, the hands wearing soft deep navy blue velvet sleeves; background rich deep navy blue velvet; soft directional window light making the diamonds sparkle brilliantly.",
    "E-pebble": "the pair resting against a smooth, rounded pale white pebble that sits on rich deep navy blue velvet cloth; deep navy velvet backdrop with a soft gradient, darker at the edges; a soft spotlight from the upper left with a gentle shadow; the diamonds sparkling brilliantly against the blue.",
  },
  brooch: {
    "A-velvet": "the brooch lying on softly draped, rich deep navy blue velvet cloth with gentle folds and a soft sheen; a single soft beam of window sunlight falls across it so the diamonds sparkle brilliantly; a few tiny white baby's breath flowers softly out of focus in one corner.",
    "C-worn": "the brooch pinned on the lapel of an elegant deep navy blue velvet blazer worn by a woman, cropped at the chin so no face shows, close-up on the lapel; soft window light making the diamonds sparkle brilliantly; realistic brooch size.",
    "D-branch": "the brooch resting on a gnarled, weathered driftwood branch that crosses the frame diagonally; deep navy blue studio background with a soft gradient, darker at the edges; one soft key light from the upper left, gentle rim light, realistic soft contact shadows, crisp diamond sparkle.",
    "D-hands": "the brooch held delicately in the open palm of an elegant hand with natural nude manicured nails, wearing a soft deep navy blue velvet sleeve; background rich deep navy blue velvet; soft directional window light making the diamonds sparkle brilliantly.",
    "E-pebble": "the brooch leaning against a smooth, rounded pale white pebble that sits on rich deep navy blue velvet cloth; deep navy velvet backdrop with a soft gradient, darker at the edges; a soft spotlight from the upper left with a gentle shadow.",
  },
  ring: {
    "A-velvet": "the ring standing upright on softly draped, rich deep navy blue velvet cloth with gentle folds and a soft sheen; a single soft beam of window sunlight makes the diamonds and sapphire sparkle brilliantly; a few tiny white baby's breath flowers softly out of focus in one corner.",
    "C-hand": "the ring worn on the ring finger of an elegant Indian woman's hand with natural nude manicured nails, the hand resting gracefully, wearing a soft deep navy blue velvet sleeve; background rich deep navy blue velvet; soft window light; realistic ring size.",
    "D-branch": "the ring placed on a gnarled, weathered driftwood branch that crosses the frame diagonally; deep navy blue studio background with a soft gradient, darker at the edges; one soft key light from the upper left, gentle rim light, crisp sparkle.",
    "D-spotlight": "the ring standing on top of a tall deep navy blue cylinder pedestal under a single overhead spotlight beam in a dark navy studio, dramatic soft light cone, crisp sparkle.",
    "E-pebble": "the ring resting against a smooth, rounded pale white pebble that sits on rich deep navy blue velvet cloth; deep navy velvet backdrop with a soft gradient, darker at the edges; a soft spotlight from the upper left with a gentle shadow.",
  },
};

export function prompts(id) {
  const [kind, desc] = P[id];
  const what = kind === "pair" ? "pair of earrings" : kind;
  const out = {};
  for (const [scene, text] of Object.entries(SCENES[kind])) {
    const focus = kind === "pair" ? "the earrings" : `the ${kind}`;
    out[scene] = `Edit this photo into a new luxury jewellery campaign photo. The product is the EXACT ${what} in the attached photo: ${desc}. ${KEEP(kind)} Remove the display stand and any tag. Scene: ${text} ${TAIL(focus)}`;
  }
  return out;
}

export const IDS = Object.keys(P);

if (process.argv[1]?.endsWith("shoot2-prompts.mjs")) {
  const [id, scene] = process.argv.slice(2);
  if (id && scene) console.log(prompts(id)[scene]);
  else console.log(JSON.stringify(id ? prompts(id) : Object.fromEntries(IDS.map((i) => [i, prompts(i)])), null, 1));
}
