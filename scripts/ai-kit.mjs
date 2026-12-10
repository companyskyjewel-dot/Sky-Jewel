// Free "AI restaging" kit: for each piece, the best navy-studio photo + a ready prompt to paste
// into a free image AI (Google Gemini or ChatGPT) to get prop shots like the references.
// usage: node scripts/ai-kit.mjs "<navy photo dir>" "<out dir>"
import sharp from "sharp";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const [dir, out] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const { pieces } = JSON.parse(readFileSync("src/data/pieces.json", "utf8"));

const SCENES = {
  necklaces: [
    "draped over a horizontal deep-navy textured leather cylinder, the chain running over the top and the centre falling down the front",
    "hanging from a gnarled, weathered driftwood branch, the chain looped over the wood",
  ],
  earrings: [
    "hanging as a pair from a gnarled, weathered driftwood branch",
    "standing upright on a small deep-navy textured leather cylinder",
  ],
  bracelets: [
    "stacked around a horizontal deep-navy textured leather cylinder",
    "resting on a rough dark slate stone",
  ],
};

const rules = (kind) => `Use the EXACT ${kind} from the attached photo as the product. Do not change its design: keep every stone's shape, size, number and position, and keep the metal colour exactly as it is. Remove the display bust/stand and place the jewellery %SCENE%. Background: deep navy blue studio backdrop with a soft gradient, darker at the edges. Lighting: one soft directional key light from the upper left, gentle rim light, realistic soft contact shadows, crisp diamond sparkle. Photorealistic luxury jewellery product photography, 85mm lens, shallow depth of field, ultra sharp focus on the stones, portrait 4:5. No text, no logos, no watermark, no hands, no people.`;

const KIND = { necklaces: "necklace", earrings: "pair of earrings", bracelets: "pair of bangles" };
let txt = "SJC - free AI prop shots\n========================\n\nHow: open gemini.google.com (free) or chatgpt.com, attach the photo listed, paste the prompt.\nMake one image per prompt. Check every stone against the real piece before using it - AI can change details.\n\n";
for (const [i, p] of pieces.entries()) {
  const N = String(i + 1).padStart(2, "0");
  const file = `${N}-${p.id}.jpg`;
  await sharp(`${dir}/${p.photos[0]}.jpg`).jpeg({ quality: 95 }).toFile(`${out}/${file}`);
  txt += `---------------------------------------------\n${N}  ${p.name}\nPhoto to attach: ${file}\n\n`;
  (SCENES[p.category] ?? SCENES.necklaces).forEach((scene, k) => {
    txt += `Prompt ${String.fromCharCode(65 + k)}:\n${rules(KIND[p.category] ?? "piece").replace("%SCENE%", scene)}\n\n`;
  });
}
writeFileSync(`${out}/PROMPTS.txt`, txt);
console.log("kit:", pieces.length);
