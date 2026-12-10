// Third shoot (Drive "Sky diamond (2-12-2026) Shoot"): 47 new pieces appended to pieces.json.
// Groups are index ranges into the shooting order (DSC09771..DSC09998 then DSC00029..DSC02147).
// Names/descriptions are placeholders until the owner sends theirs. usage: node scripts/add-shoot3.mjs
import { readFileSync, writeFileSync, readdirSync } from "node:fs";

const photos = "../product-photos";
const all = readdirSync(photos).filter((f) => /^DSC\d{5}\.jpg$/.test(f)).map((f) => f.slice(0, 8));
const shoot = JSON.parse(readFileSync(`${photos}/_shoot3.json`, "utf8")).map(([, n]) => n.split(/[ .]/)[0]);
const s = new Set(shoot);
const order = all.filter((n) => s.has(n)).sort();
const seq = [...order.filter((n) => n >= "DSC05000"), ...order.filter((n) => n < "DSC05000")];

const YG = "Yellow gold", WG = "White gold", RG = "Rose gold", LGD = "Lab-grown diamonds";
// [id, name, category, collection, metal, stones, first, last, tagline, description]
const G = [
  ["oval-drop-huggies", "Oval Drop Huggies", "earrings", "Hoops & Huggies", YG, "Oval lab-grown diamonds", 0, 11, "Oval diamonds swinging from polished huggies.", "Two oval lab-grown diamonds in fine crown settings hang from sleek yellow gold huggie hoops, so the stones move and catch the light."],
  ["pear-solitaire-necklace", "Pear Solitaire Necklace", "necklaces", "Solitaire Pendants", YG, "Pear lab-grown diamond", 12, 19, "A single pear diamond, set sideways on a fine chain.", "A pear-shaped lab-grown diamond lies east to west on a delicate yellow gold chain, the simplest way to wear a diamond every day."],
  ["emerald-baguette-halo-ring", "Emerald Baguette Halo Ring", "rings", "Cocktail Rings", YG, "Green emerald & lab-grown diamonds", 20, 31, "A green emerald framed in baguette diamonds.", "An emerald-cut green emerald in a polished bezel, framed by a frame of baguette and round lab-grown diamonds on a yellow gold band."],
  ["rainbow-sapphire-eternity-ring", "Rainbow Sapphire Eternity Ring", "rings", "Colour Edit", YG, "Multicolour sapphires & lab-grown diamonds", 32, 39, "A full circle of rainbow sapphires and diamonds.", "Square sapphires in every colour of the rainbow alternate with pairs of lab-grown diamonds all the way around a yellow gold eternity band."],
  ["cushion-halo-ring-rose", "Cushion Halo Ring, Rose Gold", "rings", "Engagement Rings", "Rose & white gold", LGD, 40, 56, "A cushion diamond in a halo, on a pavé rose gold band.", "A cushion lab-grown diamond framed by a halo of small diamonds, set on a rose gold band paved with diamonds halfway round."],
  ["frosted-band-white", "Frosted Band, White Gold", "rings", "Wedding Bands", WG, "No stones", 57, 71, "A frosted white gold band with polished edges.", "A comfortable white gold band with a softly frosted centre between two bright polished edges."],
  ["wide-band-solitaire-yellow", "Wide Band Solitaire, Yellow Gold", "rings", "Bold Bands", YG, "Round lab-grown diamond", 72, 84, "A round diamond on a bold tapered band.", "A round lab-grown diamond held in four claws between the shoulders of a wide, tapered yellow gold band."],
  ["yellow-sapphire-baguette-halo-ring", "Yellow Sapphire Baguette Halo Ring", "rings", "Cocktail Rings", "Yellow & white gold", "Yellow sapphire & lab-grown diamonds", 85, 103, "A golden sapphire in a sunburst of baguettes.", "A cushion yellow sapphire surrounded by tapered baguette lab-grown diamonds, set in white gold on an open yellow gold gallery."],
  ["oval-halo-ring-rose", "Oval Halo Ring, Rose Gold", "rings", "Engagement Rings", "Rose & white gold", LGD, 104, 124, "An oval diamond in a halo, on a pavé band.", "An oval lab-grown diamond framed by a halo of round diamonds, on a slim rose gold band paved with diamonds."],
  ["emerald-bezel-baguette-ring", "Emerald Bezel Baguette Ring", "rings", "Colour Edit", YG, "Green emerald & lab-grown diamonds", 125, 130, "A cushion emerald flanked by baguette diamonds.", "A cushion green emerald in a yellow gold bezel, flanked by baguette lab-grown diamonds on an architectural gallery."],
  ["sapphire-deco-ring", "Sapphire Deco Ring", "rings", "Cocktail Rings", WG, "Blue sapphire & lab-grown diamonds", 131, 140, "A blue sapphire with stepped baguette shoulders.", "An emerald-cut blue sapphire between stepped tiers of baguette lab-grown diamonds, in white gold. Art deco lines, modern scale."],
  ["ruby-halo-ring", "Ruby Halo Ring", "rings", "Cocktail Rings", YG, "Ruby & lab-grown diamonds", 141, 153, "A cushion ruby in a halo of diamonds.", "A rich red cushion ruby surrounded by a halo of round lab-grown diamonds, on a yellow gold band."],
  ["flush-solitaire-band-white", "Flush Solitaire Band, White Gold", "rings", "Bold Bands", WG, "Round lab-grown diamond", 154, 165, "A diamond set flush into a sleek band.", "A round lab-grown diamond set into a square window in a flat white gold band, clean and understated."],
  ["crossover-pave-ring", "Crossover Pavé Ring", "rings", "Everyday Rings", WG, LGD, 166, 174, "Two pavé ribbons crossing in an X.", "Two ribbons of white gold, paved with lab-grown diamonds, cross over the finger in a bold open X."],
  ["twist-pave-band", "Twist Pavé Band", "rings", "Wedding Bands", WG, LGD, 175, 190, "Polished and pavé strands twisted together.", "A polished white gold strand twisted around a pavé diamond strand, made to sit beside a twist engagement ring or alone."],
  ["twist-solitaire-ring", "Twist Solitaire Ring", "rings", "Engagement Rings", WG, LGD, 191, 219, "A round solitaire on a twisted pavé band.", "A round lab-grown diamond in a six-claw setting on a white gold band of twisted polished and pavé strands."],
  ["princess-channel-ring", "Princess Channel Ring", "rings", "Engagement Rings", WG, "Princess lab-grown diamonds", 220, 232, "A princess diamond on a channel of princess cuts.", "A princess-cut lab-grown diamond above a white gold band channel-set with smaller princess-cut diamonds."],
  ["cushion-halo-ring-yellow", "Cushion Halo Ring, Yellow Gold", "rings", "Engagement Rings", "Yellow & white gold", LGD, 233, 255, "A cushion halo on a polished yellow gold band.", "A cushion lab-grown diamond framed by a white gold halo of small diamonds on a plain, polished yellow gold band."],
  ["rose-solitaire-ring", "Classic Solitaire, Rose Gold", "rings", "Engagement Rings", RG, "Round lab-grown diamond", 256, 277, "A round diamond in four claws, on a slim rose band.", "A round lab-grown diamond held high in four claws on a slim, polished rose gold band."],
  ["flower-halo-ring", "Flower Halo Ring", "rings", "Cocktail Rings", "Rose & white gold", LGD, 278, 293, "A round diamond in a blooming pavé flower.", "A round lab-grown diamond at the heart of open petals edged in rose gold pavé, on a white gold band with pavé shoulders."],
  ["half-eternity-band-yellow", "Half Eternity Band, Yellow Gold", "rings", "Wedding Bands", YG, "Round lab-grown diamonds", 294, 310, "A row of round diamonds across the top.", "Round lab-grown diamonds set side by side across the top of a fine yellow gold band."],
  ["pave-shoulder-solitaire-rose", "Pavé Shoulder Solitaire, Rose Gold", "rings", "Engagement Rings", "Rose & white gold", LGD, 311, 348, "A round solitaire with diamond shoulders.", "A round lab-grown diamond in a white gold four-claw head, with channel-set diamonds along the shoulders of a rose gold band."],
  ["cushion-pave-solitaire-yellow", "Cushion Pavé Solitaire, Yellow Gold", "rings", "Engagement Rings", "Yellow & white gold", LGD, 349, 385, "A cushion diamond on a pavé yellow gold band.", "A cushion lab-grown diamond in four claws over a yellow gold band set with diamonds along the top and sides."],
  ["bypass-halo-ring", "Bypass Halo Ring", "rings", "Engagement Rings", "Yellow & white gold", LGD, 386, 422, "A haloed diamond wrapped in sweeping pavé.", "A round lab-grown diamond in a halo, held in a sweep of pavé that wraps around it on a yellow gold band."],
  ["yellow-sapphire-three-stone-ring", "Yellow Sapphire Three-Stone Ring", "rings", "Colour Edit", YG, "Yellow sapphire & lab-grown diamonds", 423, 456, "A golden sapphire between trapezoid diamonds.", "An emerald-cut yellow sapphire flanked by two trapezoid lab-grown diamonds on a fine yellow gold band."],
  ["sunburst-halo-ring", "Sunburst Halo Ring", "rings", "Engagement Rings", "Yellow & white gold", LGD, 457, 482, "A round diamond in a sunburst halo.", "A round lab-grown diamond ringed by a sunburst of larger diamonds, on a slim yellow gold band with pavé shoulders."],
  ["triple-row-solitaire-ring", "Triple Row Solitaire Ring", "rings", "Cocktail Rings", WG, LGD, 483, 514, "A solitaire across three pavé rows.", "A round lab-grown diamond set across three rows of pavé diamonds that wave around the finger in white gold."],
  ["pink-crossover-cocktail-ring", "Pink Crossover Cocktail Ring", "rings", "Cocktail Rings", "Yellow & white gold", "Pink stone & lab-grown diamonds", 515, 553, "A pink cushion at the heart of crossing arches.", "A pink cushion-cut centre stone where two arches of baguette and round lab-grown diamonds cross, on a sculpted yellow gold band."],
  ["pear-halo-ring-rose", "Pear Halo Ring, Rose Gold", "rings", "Engagement Rings", "Rose & white gold", LGD, 554, 582, "A pear diamond in a halo on rose gold.", "A pear-shaped lab-grown diamond framed by a halo of small diamonds, on a polished rose gold band."],
  ["radiant-vintage-ring", "Radiant Vintage Ring", "rings", "Engagement Rings", WG, LGD, 583, 609, "An elongated diamond on a vintage-style band.", "An elongated radiant lab-grown diamond in four claws on a white gold band of milgrain-edged diamond links."],
  ["oval-pave-solitaire-yellow", "Oval Pavé Solitaire, Yellow Gold", "rings", "Engagement Rings", "Yellow & white gold", LGD, 610, 637, "An oval diamond on a pavé yellow gold band.", "An oval lab-grown diamond held in claws above a yellow gold band paved with small diamonds."],
  ["split-shank-solitaire", "Split Shank Solitaire", "rings", "Engagement Rings", "Yellow & white gold", LGD, 638, 663, "A round diamond on a split pavé shank.", "A round lab-grown diamond centred on a yellow gold band that splits into two pavé rows as it meets the stone."],
  ["emerald-cut-halo-ring", "Emerald-Cut Halo Ring", "rings", "Engagement Rings", "Yellow & white gold", LGD, 664, 684, "An emerald-cut diamond in a halo.", "An emerald-cut lab-grown diamond framed by a white gold halo of small diamonds on a polished yellow gold band."],
  ["sculpted-pave-ring", "Sculpted Pavé Ring", "rings", "Bold Bands", WG, LGD, 685, 711, "A round diamond in a sculpted pavé wave.", "A round lab-grown diamond set into a sculpted white gold band whose sides are paved with diamonds."],
  ["classic-solitaire-yellow", "Classic Solitaire, Yellow Gold", "rings", "Engagement Rings", "Yellow & white gold", "Round lab-grown diamond", 712, 734, "A round diamond in four claws, on yellow gold.", "A round lab-grown diamond held in four white gold claws on a slim, polished yellow gold band."],
  ["pave-solitaire-yellow", "Pavé Solitaire, Yellow Gold", "rings", "Engagement Rings", "Yellow & white gold", LGD, 735, 761, "A round solitaire with a pavé band.", "A round lab-grown diamond in four white gold claws above a yellow gold band set with diamonds."],
  ["marquise-bypass-ring", "Marquise Bypass Ring", "rings", "Engagement Rings", YG, "Marquise lab-grown diamond", 762, 788, "A marquise diamond held by sweeping gold.", "A marquise lab-grown diamond held at its tips by two sweeping yellow gold bands that pass around it."],
  ["emerald-three-stone-white", "Emerald-Cut Three-Stone Ring", "rings", "Engagement Rings", WG, LGD, 789, 803, "An emerald-cut diamond between trapezoids.", "An emerald-cut lab-grown diamond flanked by two trapezoid diamonds on a white gold band."],
  ["rainbow-baguette-band", "Rainbow Baguette Band", "rings", "Colour Edit", YG, "Multicolour sapphires & lab-grown diamonds", 804, 819, "A row of rainbow baguettes between diamond borders.", "Baguette sapphires in a rainbow of colours across a wide yellow gold band, edged above and below with rows of lab-grown diamonds."],
  ["channel-band-rose", "Channel Diamond Band, Rose Gold", "rings", "Wedding Bands", RG, "Round lab-grown diamonds", 820, 838, "Round diamonds channel-set in rose gold.", "A row of round lab-grown diamonds channel-set across a rounded rose gold band."],
  ["x-link-eternity-ring", "X-Link Eternity Ring", "rings", "Cocktail Rings", "Yellow & white gold", LGD, 839, 859, "Diamonds linked by golden Xs.", "Round lab-grown diamonds in white gold, linked all round by little yellow gold Xs, with a larger diamond at the centre."],
  ["twin-halo-split-ring", "Twin Halo Split Ring", "rings", "Engagement Rings", WG, LGD, 860, 877, "Two haloed diamonds on a split pavé band.", "Two round lab-grown diamonds side by side, each in a halo, between the split pavé shoulders of a white gold band."],
  ["oval-hidden-halo-yellow", "Oval Hidden Halo, Yellow Gold", "rings", "Engagement Rings", "Yellow & white gold", LGD, 878, 901, "An oval diamond with a hidden halo.", "An oval lab-grown diamond in claws over a hidden halo, on a fine yellow gold band dotted with diamonds."],
  ["east-west-emerald-band", "East-West Emerald Band", "rings", "Bold Bands", YG, "Emerald-cut lab-grown diamond", 902, 930, "An emerald-cut diamond set sideways in a bold band.", "An emerald-cut lab-grown diamond set east to west into a wide, polished yellow gold band."],
  ["princess-tension-band-white", "Princess Tension Band, White Gold", "rings", "Bold Bands", WG, "Princess lab-grown diamond", 931, 953, "A princess diamond held between the band.", "A princess-cut lab-grown diamond held between the two ends of a flat white gold band."],
  ["toi-et-moi-pear-radiant", "Toi et Moi Pear & Radiant", "rings", "Engagement Rings", YG, LGD, 958, 987, "A pear and a radiant diamond, side by side.", "A pear-shaped and a radiant-cut lab-grown diamond set side by side on a slim yellow gold band: two stones, one story."],
  ["asscher-pave-ring-white", "Asscher Pavé Ring, White Gold", "rings", "Engagement Rings", WG, LGD, 988, 1005, "A square step-cut diamond on a pavé band.", "A square step-cut lab-grown diamond in four claws on a white gold band set with diamonds."],
];

const data = JSON.parse(readFileSync("src/data/pieces.json", "utf8"));
const have = new Set(data.pieces.map((p) => p.id));
let added = 0;
for (const [id, name, category, collection, metal, stones, a, b, tagline, description] of G) {
  if (have.has(id)) continue;
  const grp = seq.slice(a, b + 1);
  const pick = [grp[0]];
  for (let k = 1; k < 6 && grp.length > 1; k++) pick.push(grp[Math.round((k * (grp.length - 1)) / 5)]);
  data.pieces.push({ id, name, category, collection, tagline, description, metal, stones, photos: [...new Set(pick)], shoot: 3 });
  added++;
}
writeFileSync("src/data/pieces.json", JSON.stringify(data, null, 2) + "\n");
console.log("seq", seq.length, "added", added, "total", data.pieces.length);
