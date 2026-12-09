#!/usr/bin/env python3
"""
Idempotent patcher that wires Bandori (BanG Dream! GBP) built-in 2D chibi characters
into KuroCat's frontend and Tauri Rust backend.
"""

from pathlib import Path


def patch_file(path_str: str, replacements: list[tuple[str, str, int, str]]):
    p = Path(path_str)
    text = p.read_text(encoding="utf-8")
    applied = 0
    for old, new, expected, marker in replacements:
        if marker in text:
            continue
        count = text.count(old)
        if count != expected:
            raise AssertionError(
                f"Pattern matched {count} times (expected {expected}) in {path_str}:\n{old}"
            )
        text = text.replace(old, new)
        applied += 1
    if applied > 0:
        p.write_text(text, encoding="utf-8")
        print(f"Patched {path_str} ({applied} edits)")
    else:
        print(f"Skipped {path_str} (already patched)")


def main():
    patch_file(
        "src/wardrobeTypes.ts",
        [
            (
                """export interface Sprite2DAnimeChibiSpec {
  /** Render via the full anime chibi Live2D / curved-sleeve / sailboat-fishing 2D renderer. */
  enabled: true;
  sleevePalette?: {""",
                """export interface Sprite2DAnimeChibiSpec {
  /** Render via the full anime chibi Live2D / curved-sleeve / sailboat-fishing 2D renderer. */
  enabled: true;
  /** Skip hardcoded procedural eye gaze overlay when sprites have custom eye colors/positions. */
  disableLiveEyes?: boolean;
  /** Skip hardcoded shoulder ruffle alpha mask overlay. */
  disableShoulderRuffle?: boolean;
  /** Normalized [x, y] left shoulder anchor in sprite space (default [0.246, 0.814]). */
  shoulderL?: [number, number];
  /** Normalized [x, y] right shoulder anchor in sprite space (default [0.770, 0.814]). */
  shoulderR?: [number, number];
  /** Normalized [x, y] left eye anchor for privacy hand-cover mode (default [0.397, 0.479]). */
  eyeL?: [number, number];
  /** Normalized [x, y] right eye anchor for privacy hand-cover mode (default [0.692, 0.479]). */
  eyeR?: [number, number];
  /** Custom ripple accent color for special key hits (default '#ff9bc0'). */
  accentRippleColor?: string;
  sleevePalette?: {""",
                1,
                "disableLiveEyes?: boolean;",
            ),
        ],
    )

    patch_file(
        "src/animeChibi2dRenderer.ts",
        [
            (
                """    if (layout.privacyMode) {
      const eyeL = g.spritePointToWorld(0.397, 0.479);
      const eyeR = g.spritePointToWorld(0.692, 0.479);""",
                """    if (layout.privacyMode) {
      const [eyeLx, eyeLy] = this.spec?.animeChibi?.eyeL ?? [0.397, 0.479];
      const [eyeRx, eyeRy] = this.spec?.animeChibi?.eyeR ?? [0.692, 0.479];
      const eyeL = g.spritePointToWorld(eyeLx, eyeLy);
      const eyeR = g.spritePointToWorld(eyeRx, eyeRy);""",
                2,
                "this.spec?.animeChibi?.eyeL",
            ),
            (
                """      if (exprKey === 'idle') {
        ctx.save();
        ctx.translate(-g.drawW * 0.5, -g.drawH + g.pivotOff);
        ctx.scale(g.drawW / 224, g.drawH / 278);
        this.renderLiveEyes(ctx, this.eyeGazeX, this.eyeGazeY, sprites.idle);
        ctx.restore();
      }""",
                """      if (exprKey === 'idle' && !this.spec?.animeChibi?.disableLiveEyes) {
        ctx.save();
        ctx.translate(-g.drawW * 0.5, -g.drawH + g.pivotOff);
        ctx.scale(g.drawW / 224, g.drawH / 278);
        this.renderLiveEyes(ctx, this.eyeGazeX, this.eyeGazeY, sprites.idle);
        ctx.restore();
      }""",
                2,
                "disableLiveEyes",
            ),
            (
                """    const shL = g.spritePointToWorld(0.246, 0.814);
    const shR = g.spritePointToWorld(0.770, 0.814);""",
                """    const [shLx, shLy] = this.spec?.animeChibi?.shoulderL ?? [0.246, 0.814];
    const [shRx, shRy] = this.spec?.animeChibi?.shoulderR ?? [0.770, 0.814];
    const shL = g.spritePointToWorld(shLx, shLy);
    const shR = g.spritePointToWorld(shRx, shRy);""",
                2,
                "this.spec?.animeChibi?.shoulderL",
            ),
            (
                """      ctx.strokeStyle = '#ff9bc0';""",
                """      ctx.strokeStyle = this.spec?.animeChibi?.accentRippleColor || '#ff9bc0';""",
                1,
                "accentRippleColor",
            ),
            (
                """    if (!layout.privacyMode) {
      const ruffleOverlay = this.ensureShoulderRuffleCanvas(sprites.idle);""",
                """    if (!layout.privacyMode && !this.spec?.animeChibi?.disableShoulderRuffle) {
      const ruffleOverlay = this.ensureShoulderRuffleCanvas(sprites.idle);""",
                1,
                "disableShoulderRuffle",
            ),
        ],
    )

    patch_file(
        "src/catSkins.ts",
        [
            (
                """export function isNonCatBreedId(id: string | null | undefined): boolean {
  return id === 'dafeiyu' || id === 'naiwa';
}""",
                """export function isNonCatBreedId(id: string | null | undefined): boolean {
  return id === 'dafeiyu' || id === 'naiwa' || Boolean(id && id.startsWith('bandori-'));
}""",
                1,
                "id.startsWith('bandori-')",
            ),
            (
                """  if (breedId === 'dafeiyu') return false;""",
                """  if (breedId === 'dafeiyu' || Boolean(breedId && breedId.startsWith('bandori-'))) return false;""",
                1,
                "breedId.startsWith('bandori-')",
            ),
            (
                """export const DEFAULT_BUILTIN_CATS: CatSkinConfig[] = [""",
                """import { BANDORI_BUILTIN_CATS } from './bandoriCharacters';

export const DEFAULT_BUILTIN_CATS: CatSkinConfig[] = [
  ...BANDORI_BUILTIN_CATS,""",
                1,
                "BANDORI_BUILTIN_CATS",
            ),
        ],
    )

    patch_file(
        "src/builtinCats.ts",
        [
            (
                """import type { CatSkinConfig } from './catSkins';
import { NAIWA_SKIN_CONFIG } from './naiwaSkinConfig';

export const BUILTIN_WEB_CATS: CatSkinConfig[] = [""",
                """import type { CatSkinConfig } from './catSkins';
import { BANDORI_BUILTIN_CATS } from './bandoriCharacters';
import { NAIWA_SKIN_CONFIG } from './naiwaSkinConfig';

export const BUILTIN_WEB_CATS: CatSkinConfig[] = [
  ...BANDORI_BUILTIN_CATS,""",
                1,
                "BANDORI_BUILTIN_CATS",
            ),
        ],
    )

    patch_file(
        "src/main.ts",
        [
            (
                """import { applyPetInteraction, type PetInteractionEvent } from './petInteraction';""",
                """import { applyPetInteraction, type PetInteractionEvent } from './petInteraction';
import { getBandoriSprite2DSpec, isBandoriBreedId } from './bandoriCharacters';""",
                1,
                "bandoriCharacters",
            ),
            (
                """  if (settings.catBreed === 'dafeiyu' || tailPickerOpen || isWin7Ulw || webgl3dUnavailable) {""",
                """  if (settings.catBreed === 'dafeiyu' || isBandoriBreedId(settings.catBreed) || tailPickerOpen || isWin7Ulw || webgl3dUnavailable) {""",
                1,
                "isBandoriBreedId(settings.catBreed)",
            ),
            (
                """  const plazaSprite2d = isNonCatBreedId(nextCatId) ? null : getActivePlazaSprite2D();
  engine.setPlazaSprite2D(plazaSprite2d);""",
                """  const plazaSprite2d = getBandoriSprite2DSpec(nextCatId) ?? (isNonCatBreedId(nextCatId) ? null : getActivePlazaSprite2D());
  engine.setPlazaSprite2D(plazaSprite2d);""",
                1,
                "getBandoriSprite2DSpec(nextCatId) ?? (isNonCatBreedId(nextCatId) ? null : getActivePlazaSprite2D());\n  engine.setPlazaSprite2D",
            ),
            (
                """  const plazaSprite2d = isNonCatBreedId(nextCatId) ? null : getActivePlazaSprite2D();
  engine?.setPlazaSprite2D(plazaSprite2d);""",
                """  const plazaSprite2d = getBandoriSprite2DSpec(nextCatId) ?? (isNonCatBreedId(nextCatId) ? null : getActivePlazaSprite2D());
  engine?.setPlazaSprite2D(plazaSprite2d);""",
                1,
                "getBandoriSprite2DSpec(nextCatId) ?? (isNonCatBreedId(nextCatId) ? null : getActivePlazaSprite2D());\n  engine?.setPlazaSprite2D",
            ),
        ],
    )

    patch_file(
        "src/obsMain.ts",
        [
            (
                """import { applyPetInteraction, type PetInteractionEvent } from './petInteraction';""",
                """import { applyPetInteraction, type PetInteractionEvent } from './petInteraction';
import { getBandoriSprite2DSpec, isBandoriBreedId } from './bandoriCharacters';""",
                1,
                "bandoriCharacters",
            ),
            (
                """  if (webglBlocked || activeCat?.id === 'dafeiyu') return false;""",
                """  if (webglBlocked || activeCat?.id === 'dafeiyu' || isBandoriBreedId(activeCat?.id)) return false;""",
                1,
                "isBandoriBreedId(activeCat?.id)",
            ),
            (
                """  const plazaSprite2d = isNonCatBreedId(nextObsId) ? null : getActiveObsPlazaSprite2D(nextObsId);""",
                """  const plazaSprite2d = getBandoriSprite2DSpec(nextObsId) ?? (isNonCatBreedId(nextObsId) ? null : getActiveObsPlazaSprite2D(nextObsId));""",
                1,
                "getBandoriSprite2DSpec(nextObsId)",
            ),
        ],
    )

    patch_file(
        "src/androidEntry.ts",
        [
            (
                """import { buildNameTagConfigForCat, type CatNameTagMap } from './catNameTag';""",
                """import { buildNameTagConfigForCat, type CatNameTagMap } from './catNameTag';
import { getBandoriSprite2DSpec, isBandoriBreedId } from './bandoriCharacters';""",
                1,
                "bandoriCharacters",
            ),
            (
                """  if (currentSkin.id === 'dafeiyu' || webgl3dUnavailable) return false;""",
                """  if (currentSkin.id === 'dafeiyu' || isBandoriBreedId(currentSkin.id) || webgl3dUnavailable) return false;""",
                1,
                "isBandoriBreedId(currentSkin.id)",
            ),
            (
                """  engine?.setCatAppearance(skin.id, skin);""",
                """  engine?.setCatAppearance(skin.id, skin);
  engine?.setPlazaSprite2D(getBandoriSprite2DSpec(skin.id));""",
                1,
                "getBandoriSprite2DSpec(skin.id)",
            ),
        ],
    )

    patch_file(
        "src-tauri/src/cats.rs",
        [
            (
                """pub fn builtin_cats() -> Vec<CatSkinConfig> {
    vec![""",
                """pub fn builtin_cats() -> Vec<CatSkinConfig> {
    vec![
        CatSkinConfig {
            id: "bandori-sayo".to_string(),
            name: "冰川纱夜".to_string(),
            emoji: Some("🌹".to_string()),
            builtin: true,
            fur_color: "#88c8be".to_string(),
            fur_secondary_color: Some("#5d7a64".to_string()),
            outline_color: Some("#3a4a45".to_string()),
            pattern: Some("solid".to_string()),
            eye_color_top: "#6bb844".to_string(),
            eye_color_bottom: Some("#c2ea78".to_string()),
            pupil_color: Some("#1f3618".to_string()),
            eye_catchlight: Some(true),
            squint_color: Some("#2c4438".to_string()),
            blush_color: Some("#f6a89c".to_string()),
            arm_color: Some("#f4f6f8".to_string()),
            paw_color: Some("#fde7df".to_string()),
            paw_outline_color: Some("#4a3d3c".to_string()),
            accent_color: Some("#00AABB".to_string()),
            accent_side_color: Some("#007788".to_string()),
            ..Default::default()
        },
        CatSkinConfig {
            id: "bandori-hina".to_string(),
            name: "冰川日菜".to_string(),
            emoji: Some("⭐".to_string()),
            builtin: true,
            fur_color: "#8cd2c6".to_string(),
            fur_secondary_color: Some("#304478".to_string()),
            outline_color: Some("#3b4958".to_string()),
            pattern: Some("solid".to_string()),
            eye_color_top: "#76c446".to_string(),
            eye_color_bottom: Some("#d0f27e".to_string()),
            pupil_color: Some("#213a18".to_string()),
            eye_catchlight: Some(true),
            squint_color: Some("#2b443b".to_string()),
            blush_color: Some("#f8a898".to_string()),
            arm_color: Some("#fde7df".to_string()),
            paw_color: Some("#fde7df".to_string()),
            paw_outline_color: Some("#6a4640".to_string()),
            accent_color: Some("#55DDEE".to_string()),
            accent_side_color: Some("#22AAC4".to_string()),
            ..Default::default()
        },""",
                1,
                '"bandori-sayo"',
            ),
            (
                """pub fn is_non_cat_breed(id: &str) -> bool {
    matches!(id, "dafeiyu" | "naiwa")
}""",
                """pub fn is_non_cat_breed(id: &str) -> bool {
    matches!(id, "dafeiyu" | "naiwa") || id.starts_with("bandori-")
}""",
                1,
                'id.starts_with("bandori-")',
            ),
        ],
    )

    patch_file(
        "src-tauri/src/wardrobe.rs",
        [
            (
                """const BUILTIN_CAT_IDS: &[&str] = &[
    "black",""",
                """const BUILTIN_CAT_IDS: &[&str] = &[
    "bandori-sayo",
    "bandori-hina",
    "black",""",
                1,
                '"bandori-sayo"',
            ),
            (
                """        } else if clean_id == "dafeiyu" {""",
                """        } else if clean_id == "dafeiyu" || clean_id.starts_with("bandori-") {""",
                1,
                'clean_id.starts_with("bandori-")',
            ),
        ],
    )

    patch_file(
        "src-tauri/src/lib.rs",
        [
            (
                """                        let use_2d =
                            s.cat_breed == "dafeiyu"
                                || (s.render_mode == "2d" && s.cat_breed != "naiwa");""",
                """                        let use_2d =
                            s.cat_breed == "dafeiyu"
                                || s.cat_breed.starts_with("bandori-")
                                || (s.render_mode == "2d" && s.cat_breed != "naiwa");""",
                1,
                's.cat_breed == "dafeiyu"\n                                || s.cat_breed.starts_with("bandori-")',
            ),
            (
                """                let use_2d = is_win7_ulw
                    || s.cat_breed == "dafeiyu"
                    || (s.render_mode == "2d" && s.cat_breed != "naiwa");""",
                """                let use_2d = is_win7_ulw
                    || s.cat_breed == "dafeiyu"
                    || s.cat_breed.starts_with("bandori-")
                    || (s.render_mode == "2d" && s.cat_breed != "naiwa");""",
                1,
                '|| s.cat_breed == "dafeiyu"\n                    || s.cat_breed.starts_with("bandori-")',
            ),
        ],
    )

    patch_file(
        "src-tauri/src/config.rs",
        [
            (
                """fn default_cat_breed() -> String {
    "black".to_string()
}""",
                """fn default_cat_breed() -> String {
    "bandori-sayo".to_string()
}""",
                1,
                '"bandori-sayo"',
            ),
        ],
    )


if __name__ == "__main__":
    main()
