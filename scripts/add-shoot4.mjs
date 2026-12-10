// Fourth shoot (Drive "Sky Diamond Monday shoot", DSC08818..DSC09750): 51 new pieces appended to
// pieces.json. Groups are index ranges into the shooting order (product-photos/_shoot4.json, sorted).
// Skipped as re-shoots of pieces already on the site: lattice bangle (428-444) and the rose pear
// halo ring (813-828). Names/descriptions are placeholders until the owner sends theirs.
// usage: node scripts/add-shoot4.mjs
import { readFileSync, writeFileSync } from "node:fs";

const photos = "../product-photos";
const seq = JSON.parse(readFileSync(`${photos}/_shoot4.json`, "utf8"))
  .map(([, n]) => n.split(".")[0])
  .sort();

const YG = "Yellow gold", WG = "White gold", RG = "Rose gold", LGD = "Lab-grown diamonds";
const RNG = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
// [id, name, category, collection, metal, stones, indices, tagline, description]
const G = [
  // bracelets
  ["classic-tennis-bracelet-white", "Classic Tennis Bracelet, White Gold", "bracelets", "Tennis Bracelets", WG, "Round lab-grown diamonds", RNG(0, 14), "A single line of bright round diamonds.", "Round lab-grown diamonds set one after another in white gold, with a hidden box clasp. The bracelet everything else is measured against."],
  ["rainbow-emerald-cut-bracelet", "Rainbow Emerald-Cut Bracelet", "bracelets", "Colour Edit", YG, "Multicolour sapphires & lab-grown diamonds", RNG(15, 35), "A rainbow of step-cut sapphires edged in diamonds.", "Emerald-cut sapphires running through the colours of the rainbow, each framed by small lab-grown diamonds, on a yellow gold line bracelet."],
  ["slim-tennis-bracelet-white", "Slim Tennis Bracelet, White Gold", "bracelets", "Tennis Bracelets", WG, "Round lab-grown diamonds", RNG(36, 60), "A fine line of diamonds for every day.", "A slim white gold tennis bracelet set with round lab-grown diamonds, light enough to wear every day and stack with others."],
  ["scatter-cut-bracelet-yellow", "Scatter Cut Bracelet", "bracelets", "Statement Bracelets", YG, "Pear, marquise & round lab-grown diamonds", RNG(61, 84), "Pears, marquises and rounds set at playful angles.", "Pear, marquise and round lab-grown diamonds scattered at different angles along a yellow gold bracelet, so it sparkles from every side."],
  ["double-row-tennis-bracelet-white", "Double Row Tennis Bracelet, White Gold", "bracelets", "Tennis Bracelets", WG, "Round lab-grown diamonds", RNG(85, 107), "Two rows of diamonds, side by side.", "Two rows of round lab-grown diamonds set side by side in white gold, for a wider, brighter tennis bracelet."],
  ["rainbow-tennis-bracelet", "Rainbow Tennis Bracelet", "bracelets", "Colour Edit", YG, "Multicolour sapphires & lab-grown diamonds", RNG(108, 132), "Round sapphires in every colour of the rainbow.", "Round sapphires fading through the rainbow, set between fine lines of lab-grown diamonds in yellow gold."],
  ["classic-tennis-bracelet-yellow", "Classic Tennis Bracelet, Yellow Gold", "bracelets", "Tennis Bracelets", YG, "Round lab-grown diamonds", RNG(133, 150), "Round diamonds in warm yellow gold.", "Round lab-grown diamonds set in a continuous line of yellow gold, finished with a secure box clasp."],
  ["double-row-tennis-bracelet-rose", "Double Row Tennis Bracelet, Rose Gold", "bracelets", "Tennis Bracelets", RG, "Round lab-grown diamonds", RNG(151, 169), "Two fine rows of diamonds in rose gold.", "A slim rose gold bracelet with two rows of small round lab-grown diamonds, delicate on its own and beautiful stacked."],
  ["illusion-tennis-bracelet-yellow", "Illusion Tennis Bracelet, Yellow Gold", "bracelets", "Tennis Bracelets", YG, "Round lab-grown diamonds", RNG(170, 187), "Diamonds in illusion settings that look larger.", "Round lab-grown diamonds in white illusion settings on a yellow gold tennis bracelet, so each stone looks bigger and brighter."],
  ["pink-baguette-cluster-bracelet", "Pink Baguette Cluster Bracelet", "bracelets", "Colour Edit", WG, "Pink sapphires & lab-grown diamonds", RNG(188, 204), "Pink baguettes between diamond clusters.", "Long pink baguette sapphires alternate with round clusters of lab-grown diamonds along a white gold bracelet."],
  ["baguette-round-tennis-bracelet", "Baguette & Round Tennis Bracelet", "bracelets", "Tennis Bracelets", WG, "Baguette & round lab-grown diamonds", RNG(205, 215), "Baguettes and rounds, one after another.", "Baguette and round lab-grown diamonds alternate along a white gold tennis bracelet with a clean, modern rhythm."],
  ["bezel-station-link-bracelet", "Bezel Station Link Bracelet", "bracelets", "Statement Bracelets", WG, "Round lab-grown diamonds", RNG(216, 236), "Polished square links set with diamonds.", "Square white gold links with a soft polish, every other one set with a round lab-grown diamond in a bezel."],
  ["marquise-garland-bracelet", "Marquise Garland Bracelet", "bracelets", "Statement Bracelets", WG, "Marquise, pear & round lab-grown diamonds", RNG(237, 258), "Two rows of marquise and pear diamonds.", "Marquise, pear and round lab-grown diamonds woven into two rows of white gold, like a garland around the wrist."],
  // bangles
  ["flexible-tennis-bangle-yellow", "Flexible Tennis Bangle, Yellow Gold", "bracelets", "Bangles", YG, "Round lab-grown diamonds", RNG(259, 280), "A tennis bangle that flexes onto the wrist.", "Round lab-grown diamonds on a flexible yellow gold bangle that opens to slip on and springs back into a perfect circle."],
  ["pave-bar-bangle-yellow", "Pavé Bar Bangle", "bracelets", "Bangles", YG, "Round lab-grown diamonds", RNG(281, 304), "A polished bangle with a pavé diamond bar.", "A sleek yellow gold bangle with a wide bar of pavé lab-grown diamonds across the front and a hinged clasp."],
  ["slim-tennis-bangle-yellow", "Slim Tennis Bangle, Yellow Gold", "bracelets", "Bangles", YG, "Round lab-grown diamonds", RNG(305, 347), "A fine line of diamonds all the way round.", "A slim yellow gold bangle set with small round lab-grown diamonds, made to be worn alone or stacked."],
  ["wave-cluster-bangle", "Wave Cluster Bangle", "bracelets", "Bangles", YG, "Round lab-grown diamonds", RNG(348, 366), "A wave of round diamonds across a gold bangle.", "Graduated round lab-grown diamonds rise and fall in a wave across the front of a polished yellow gold bangle."],
  ["slim-tennis-bangle-white", "Slim Tennis Bangle, White Gold", "bracelets", "Bangles", WG, "Round lab-grown diamonds", RNG(367, 391), "Diamonds all the way round, in white gold.", "A slim white gold bangle set all the way round with round lab-grown diamonds, with a discreet hinge."],
  ["t-bar-diamond-bangle", "T-Bar Diamond Bangle", "bracelets", "Bangles", YG, "Round lab-grown diamonds", RNG(392, 412), "A diamond line finished with a gold T-bar.", "A row of round lab-grown diamonds runs along a yellow gold bangle that closes with a bold polished T-bar."],
  ["crown-set-bangle", "Crown Set Bangle", "bracelets", "Bangles", YG, "Round lab-grown diamonds", [...RNG(413, 427)], "Round diamonds in crown settings, all round.", "A rigid yellow gold bangle set all the way round with round lab-grown diamonds in raised crown settings."],
  ["channel-eternity-bangle", "Channel Eternity Bangle", "bracelets", "Bangles", "Yellow & white gold", "Round lab-grown diamonds", RNG(445, 451), "Diamonds channel-set between gold rails.", "Round lab-grown diamonds channel-set between two polished yellow gold rails, all the way around the bangle."],
  // pendants & necklaces
  ["graduated-bar-pendant", "Graduated Bar Pendant", "necklaces", "Pendants", RG, "Round lab-grown diamonds", RNG(452, 463), "A line of diamonds that grows toward the tip.", "Round lab-grown diamonds graduate in size down a slim drop, on a fine rose gold chain."],
  ["open-circle-cluster-pendant", "Open Circle Cluster Pendant", "necklaces", "Pendants", WG, "Mixed-cut lab-grown diamonds", RNG(464, 475), "A circle of mixed-cut diamonds.", "Baguette, marquise and round lab-grown diamonds set at angles around an open circle, on a white gold chain."],
  ["rainbow-sapphire-bar-necklace", "Rainbow Sapphire Bar Necklace", "necklaces", "Colour Edit", YG, "Multicolour sapphires & lab-grown diamonds", RNG(476, 480), "A curve of rainbow sapphires.", "Oval sapphires in a rainbow of colours, each with a diamond accent, set in a gentle curve on a yellow gold chain."],
  ["two-stone-drop-pendant", "Two-Stone Drop Pendant", "necklaces", "Solitaire Pendants", WG, "Round lab-grown diamonds", RNG(481, 484), "Two round diamonds, one above the other.", "Two round lab-grown diamonds stacked in a simple drop on a white gold chain."],
  ["wishbone-solitaire-pendant", "Wishbone Solitaire Pendant", "necklaces", "Solitaire Pendants", WG, "Round lab-grown diamond", RNG(485, 489), "A round diamond in a crossed wishbone.", "A round lab-grown diamond held at the point of a crossed white gold wishbone."],
  ["double-circle-halo-pendant", "Double Circle Pendant", "necklaces", "Pendants", "Rose & white gold", LGD, RNG(490, 493), "Two circles of diamonds, one inside the other.", "Two concentric circles of round lab-grown diamonds hang from a pavé bail on a rose gold chain."],
  ["pear-halo-pendant", "Pear Halo Pendant", "necklaces", "Pendants", "Rose & white gold", LGD, RNG(494, 500), "A pear diamond framed in a halo.", "A pear-shaped lab-grown diamond in a halo of small diamonds, with a pavé bail, on a rose gold chain."],
  ["swan-pendant", "Swan Pendant", "necklaces", "Pendants", RG, "Pear lab-grown diamond", RNG(501, 510), "A graceful swan with a pear diamond body.", "A rose gold swan whose body is a pear-shaped lab-grown diamond, on a fine rose gold chain."],
  ["oval-solitaire-pendant", "Oval Solitaire Pendant", "necklaces", "Solitaire Pendants", RG, "Oval lab-grown diamond", RNG(511, 517), "A single oval diamond in four claws.", "An oval lab-grown diamond held in four rose gold claws beneath a simple bail."],
  ["petal-cluster-pendant", "Petal Cluster Pendant", "necklaces", "Pendants", RG, "Pear & marquise lab-grown diamonds", RNG(518, 530), "Pear diamonds gathered like petals.", "Pear and marquise lab-grown diamonds gathered like petals around flowing rose gold stems."],
  ["pear-solitaire-pendant-rose", "Pear Solitaire Pendant, Rose Gold", "necklaces", "Solitaire Pendants", RG, "Pear lab-grown diamond", RNG(531, 538), "A pear diamond on a rose gold chain.", "A pear-shaped lab-grown diamond in a rose gold setting, on a fine rose gold chain."],
  ["rainbow-wave-pendant", "Rainbow Wave Pendant", "necklaces", "Colour Edit", "Rose & white gold", "Multicolour sapphires & lab-grown diamonds", RNG(539, 549), "Square sapphires in a rainbow, edged in diamonds.", "Rows of square sapphires run from pink to orange through the rainbow, framed in lab-grown diamonds on a gently curved pendant."],
  ["pink-cushion-halo-pendant", "Pink Cushion Halo Pendant", "necklaces", "Gemstone Pendants", WG, "Pink gemstone & lab-grown diamonds", RNG(550, 558), "A pink cushion stone in a diamond halo.", "A large pink cushion-cut stone framed by a halo of lab-grown diamonds, in white gold."],
  ["cushion-solitaire-pendant", "Cushion Solitaire Pendant", "necklaces", "Solitaire Pendants", RG, "Cushion lab-grown diamond", RNG(559, 568), "A cushion diamond in four claws.", "A cushion-cut lab-grown diamond held in four rose gold claws on a fine chain."],
  ["ruby-halo-pendant", "Ruby Halo Pendant", "necklaces", "Gemstone Pendants", YG, "Ruby & lab-grown diamonds", RNG(569, 580), "An octagonal ruby in a halo of diamonds.", "A rich red octagonal ruby framed by round lab-grown diamonds, set in yellow gold."],
  ["swirl-pave-pendant", "Swirl Pavé Pendant", "necklaces", "Pendants", "Rose & white gold", LGD, RNG(581, 591), "Ribbons of pavé swirling around polished gold.", "Ribbons of pavé lab-grown diamonds swirl around polished rose gold in a sculptural teardrop."],
  ["emerald-halo-pendant", "Emerald Halo Pendant", "necklaces", "Gemstone Pendants", YG, "Emerald & lab-grown diamonds", RNG(592, 603), "A cushion emerald in a halo of diamonds.", "A deep green cushion emerald framed by a halo of lab-grown diamonds in yellow gold."],
  ["citrine-halo-pendant", "Golden Emerald-Cut Halo Pendant", "necklaces", "Gemstone Pendants", WG, "Yellow gemstone & lab-grown diamonds", RNG(604, 616), "A golden step-cut stone in a diamond halo.", "A large golden emerald-cut stone framed by a halo of lab-grown diamonds, in white gold."],
  ["pink-round-halo-pendant", "Pink Round Halo Pendant", "necklaces", "Gemstone Pendants", WG, "Pink gemstone & lab-grown diamonds", RNG(617, 628), "A round pink stone in a diamond halo.", "A large round pink stone framed by a halo of lab-grown diamonds, in white gold."],
  ["pink-emerald-cut-halo-pendant", "Pink Emerald-Cut Halo Pendant", "necklaces", "Gemstone Pendants", WG, "Pink gemstone & lab-grown diamonds", RNG(629, 654), "A pink step-cut stone in a diamond halo.", "A large pink emerald-cut stone framed by a halo of lab-grown diamonds, in white gold."],
  // earrings
  ["pink-round-halo-studs", "Pink Round Halo Studs", "earrings", "Colour Edit", WG, "Pink gemstones & lab-grown diamonds", RNG(655, 667), "Round pink stones in diamond halos.", "Round pink stones framed by halos of lab-grown diamonds, set as studs in white gold."],
  ["pink-cushion-halo-studs", "Pink Cushion Halo Studs", "earrings", "Colour Edit", WG, "Pink gemstones & lab-grown diamonds", RNG(668, 680), "Cushion pink stones in diamond halos.", "Cushion-cut pink stones framed by halos of lab-grown diamonds, set as studs in white gold."],
  ["love-knot-studs", "Love Knot Studs", "earrings", "Everyday Studs", YG, "Round lab-grown diamonds", RNG(681, 692), "A round diamond wrapped in a gold knot.", "A round lab-grown diamond at the heart of a knot of polished and pavé yellow gold loops."],
  ["mixed-cluster-studs", "Mixed Cluster Studs", "earrings", "Everyday Studs", YG, "Pear, princess & marquise lab-grown diamonds", [...RNG(693, 696), ...RNG(730, 740)], "Pear, princess and marquise diamonds in a cluster.", "A pear, a princess and a marquise lab-grown diamond clustered together on each yellow gold stud."],
  ["pink-emerald-cut-halo-studs", "Pink Emerald-Cut Halo Studs", "earrings", "Colour Edit", WG, "Pink gemstones & lab-grown diamonds", [...RNG(697, 700), ...RNG(720, 729)], "Pink step-cut stones in diamond halos.", "Emerald-cut pink stones framed by halos of lab-grown diamonds, set as studs in white gold."],
  ["ruby-heart-halo-studs", "Ruby Heart Halo Studs", "earrings", "Colour Edit", YG, "Rubies & lab-grown diamonds", RNG(701, 719), "Heart-shaped rubies in diamond halos.", "Heart-shaped rubies framed by halos of lab-grown diamonds, set as studs in yellow gold."],
  ["emerald-pear-drop-earrings", "Emerald Pear Drop Earrings", "earrings", "Statement Earrings", YG, "Emeralds & lab-grown diamonds", RNG(741, 756), "Long emerald pears hanging from emerald studs.", "Long pear-shaped emeralds edged in lab-grown diamonds hang from small emerald studs, in yellow gold."],
  ["sapphire-pear-drop-earrings", "Sapphire Pear Drop Earrings", "earrings", "Statement Earrings", WG, "Blue sapphires & lab-grown diamonds", RNG(757, 779), "Deep blue sapphire pears in diamond frames.", "Large pear-shaped blue sapphires framed in lab-grown diamonds hang from pavé hoops, in white gold."],
  ["mint-emerald-cut-drop-earrings", "Mint Emerald-Cut Drop Earrings", "earrings", "Statement Earrings", WG, "Green gemstones & lab-grown diamonds", RNG(780, 797), "Soft green step-cut stones in diamond frames.", "Mint green emerald-cut stones framed in lab-grown diamonds hang from pavé hoops, in white gold."],
  ["sapphire-emerald-cut-drop-earrings", "Sapphire Emerald-Cut Drop Earrings", "earrings", "Statement Earrings", WG, "Blue sapphires & lab-grown diamonds", RNG(798, 812), "Blue step-cut sapphires in diamond frames.", "Emerald-cut blue sapphires framed in lab-grown diamonds hang from pavé hoops, in white gold."],
];

const data = JSON.parse(readFileSync("src/data/pieces.json", "utf8"));
const have = new Set(data.pieces.map((p) => p.id));
let added = 0;
for (const [id, name, category, collection, metal, stones, idx, tagline, description] of G) {
  if (have.has(id)) {
    console.log("exists", id);
    continue;
  }
  const grp = idx.map((i) => seq[i]);
  const pick = [grp[0]];
  for (let k = 1; k < 6 && grp.length > 1; k++) pick.push(grp[Math.round((k * (grp.length - 1)) / 5)]);
  data.pieces.push({ id, name, category, collection, tagline, description, metal, stones, photos: [...new Set(pick)], shoot: 4 });
  added++;
}
writeFileSync("src/data/pieces.json", JSON.stringify(data, null, 2) + "\n");
console.log("seq", seq.length, "groups", G.length, "added", added, "total", data.pieces.length);
