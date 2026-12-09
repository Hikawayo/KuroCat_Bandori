#!/usr/bin/env python3
"""
Idempotent patcher that wires Bandori (BanG Dream! GBP) built-in 2D chibi characters
(with smooth cel-shaded arms, shoulder-overlap masking, Live2D official eye-gaze tracking,
and full interactive emotions: happy, angry, boop, hearts/chin, dizzy, sleepy)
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
  /** Render smooth cel-shaded anime chibi arms without knit sweater ribs. */
  smoothChibiArms?: boolean;
  /** Normalized [topY, bottomY] band of idle sprite composited over arm roots to seamlessly tuck shoulders. */
  shoulderOverlayBand?: [number, number];
  /** Normalized [x, y] left shoulder anchor in sprite space (default [0.246, 0.814]). */
  shoulderL?: [number, number];
  /** Normalized [x, y] right shoulder anchor in sprite space (default [0.770, 0.814]). */
  shoulderR?: [number, number];
  /** Normalized [x, y] left eye anchor for privacy hand-cover mode (default [0.397, 0.479]). */
  eyeL?: [number, number];
  /** Normalized [x, y] right eye anchor for privacy hand-cover mode (default [0.692, 0.479]). */
  eyeR?: [number, number];
  /** Normalized [x, y] neck pivot for independent head-body motion (default [0.521, 0.695]). */
  neckPivot?: [number, number];
  /** Custom ripple accent color for special key hits (default '#ff9bc0'). */
  accentRippleColor?: string;
  /** Optional extra expression, head/body separation & Live2D eye-gaze split layers. */
  extraLayers?: {
    torso?: string;
    headBack?: string;
    headIdle?: string;
    headBlink?: string;
    headHappy?: string;
    angry?: string;
    boop?: string;
    dizzy?: string;
    sleep?: string;
    idleBase?: string;
    idleEyes?: string;
    idleTop?: string;
  };
  sleevePalette?: {""",
                1,
                "smoothChibiArms?: boolean;",
            ),
        ],
    )

    patch_file(
        "src/dafeiyuRenderer.ts",
        [
            (
                """  thinkingAmt?: number;
  thinkingPhase?: number;
}""",
                """  thinkingAmt?: number;
  thinkingPhase?: number;
  crossAmount?: number;
  boopAmount?: number;
  chinAmount?: number;
  dizzyAmount?: number;
  sleepAmount?: number;
  curiousAmount?: number;
}""",
                1,
                "crossAmount?: number;",
            ),
        ],
    )

    patch_file(
        "src/catEngine.ts",
        [
            (
                """  private isAnimeSprite2DBreed(): boolean {
    return this.catBreed === 'dafeiyu' || this.animeChibi.isActive();
  }""",
                """  private isAnimeSprite2DBreed(): boolean {
    return this.catBreed === 'dafeiyu' || this.animeChibi.isActive();
  }

  private hasBandoriEmotions(): boolean {
    return this.animeChibi.isActive() && this.animeChibi.hasExtraEmotions();
  }""",
                1,
                "private hasBandoriEmotions(): boolean",
            ),
            (
                """      thinkingAmt: this.thinkAmt,
      thinkingPhase: this.thinkPhase,
    };
  }""",
                """      thinkingAmt: this.thinkAmt,
      thinkingPhase: this.thinkPhase,
      crossAmount: this.crossAmount,
      boopAmount: this.boopAmount,
      chinAmount: this.chinAmount,
      dizzyAmount: this.dizzyAmount,
      sleepAmount: this.sleepAmount,
      curiousAmount: this.curiousAmount,
    };
  }""",
                1,
                "crossAmount: this.crossAmount,",
            ),
            (
                """  public triggerCrossDemo(): void {
    const now = performance.now();
    if (this.isAnimeSprite2DBreed()) {""",
                """  public triggerCrossDemo(): void {
    const now = performance.now();
    if (this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions()) {""",
                1,
                "triggerCrossDemo(): void {\n    const now = performance.now();\n    if (this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions())",
            ),
            (
                """  public triggerDizzyDemo(durationMs = 3800): void {
    if (this.isAnimeSprite2DBreed() || this.privacyMode) return;""",
                """  public triggerDizzyDemo(durationMs = 3800): void {
    if ((this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions()) || this.privacyMode) return;""",
                1,
                "triggerDizzyDemo(durationMs = 3800): void {\n    if ((this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions())",
            ),
            (
                """  public triggerBoopDemo(): void {
    if (this.privacyMode) return;
    if (this.isAnimeSprite2DBreed()) {""",
                """  public triggerBoopDemo(): void {
    if (this.privacyMode) return;
    if (this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions()) {""",
                1,
                "triggerBoopDemo(): void {\n    if (this.privacyMode) return;\n    if (this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions())",
            ),
            (
                """  public triggerChinScratchDemo(durationMs = 2800): void {
    if (this.privacyMode) return;
    if (this.isAnimeSprite2DBreed()) {""",
                """  public triggerChinScratchDemo(durationMs = 2800): void {
    if (this.privacyMode) return;
    if (this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions()) {""",
                1,
                "triggerChinScratchDemo(durationMs = 2800): void {\n    if (this.privacyMode) return;\n    if (this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions())",
            ),
            (
                """    } else if (zone === 'nose' || zone === 'head' || zone === 'chin') {
      if (this.isAnimeSprite2DBreed()) {""",
                """    } else if (zone === 'nose' || zone === 'head' || zone === 'chin') {
      if (this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions()) {""",
                1,
                "zone === 'nose' || zone === 'head' || zone === 'chin') {\n      if (this.isAnimeSprite2DBreed() && !this.hasBandoriEmotions())",
            ),
            (
                """    if (zone === 'chin' && !this.isAnimeSprite2DBreed()) {""",
                """    if (zone === 'chin' && (!this.isAnimeSprite2DBreed() || this.hasBandoriEmotions())) {""",
                1,
                "zone === 'chin' && (!this.isAnimeSprite2DBreed() || this.hasBandoriEmotions())",
            ),
            (
                """    if (!this.isAnimeSprite2DBreed() && !this.privacyMode) {
      this.recordScruffShake(clampedX, clampedY, performance.now());
    }""",
                """    if ((!this.isAnimeSprite2DBreed() || this.hasBandoriEmotions()) && !this.privacyMode) {
      this.recordScruffShake(clampedX, clampedY, performance.now());
    }""",
                1,
                "(!this.isAnimeSprite2DBreed() || this.hasBandoriEmotions()) && !this.privacyMode) {\n      this.recordScruffShake",
            ),
            (
                """    const isCatMode = !this.isAnimeSprite2DBreed();""",
                """    const isCatMode = !this.isAnimeSprite2DBreed();
    const emotionsEnabled = isCatMode || this.hasBandoriEmotions();""",
                1,
                "const emotionsEnabled = isCatMode || this.hasBandoriEmotions();",
            ),
            (
                """    const dizzyActive = isCatMode && !this.privacyMode && now < this.dizzyUntil;""",
                """    const dizzyActive = emotionsEnabled && !this.privacyMode && now < this.dizzyUntil;""",
                1,
                "const dizzyActive = emotionsEnabled",
            ),
            (
                """    const boopActive = isCatMode && !this.privacyMode && !scruffWanted && now < this.boopUntil;""",
                """    const boopActive = emotionsEnabled && !this.privacyMode && !scruffWanted && now < this.boopUntil;""",
                1,
                "const boopActive = emotionsEnabled",
            ),
            (
                """    const chinActive = isCatMode && !this.privacyMode && !this.isCross && !scruffWanted && this.chinScratchEnergy > 0.22;""",
                """    const chinActive = emotionsEnabled && !this.privacyMode && !this.isCross && !scruffWanted && this.chinScratchEnergy > 0.22;""",
                1,
                "const chinActive = emotionsEnabled",
            ),
            (
                """    if (isCatMode && !this.privacyMode && !this.asleep && !blockingSleep && idleMs > sleepAfterMs) {
      this.asleep = true;
      this.isCross = false;
      this.idleAct = null;
      this.nextZAt = now + 900;
    }
    const wantSleep = isCatMode && this.asleep && !this.agentThinking && !this.privacyMode && !scruffWanted ? 1 : 0;""",
                """    if (emotionsEnabled && !this.privacyMode && !this.asleep && !blockingSleep && idleMs > sleepAfterMs) {
      this.asleep = true;
      this.isCross = false;
      this.idleAct = null;
      this.nextZAt = now + 900;
    }
    const wantSleep = emotionsEnabled && this.asleep && !this.agentThinking && !this.privacyMode && !scruffWanted ? 1 : 0;""",
                1,
                "const wantSleep = emotionsEnabled",
            ),
            (
                """    if (isCatMode && !this.privacyMode && !this.asleep && !scruffWanted) {
      if (this.isCross) {""",
                """    if (emotionsEnabled && !this.privacyMode && !this.asleep && !scruffWanted) {
      if (this.isCross) {""",
                1,
                "if (emotionsEnabled && !this.privacyMode && !this.asleep && !scruffWanted) {\n      if (this.isCross)",
            ),
        ],
    )

    patch_file(
        "src/animeChibi2dRenderer.ts",
        [
            (
                """  public isActive(): boolean {
    return Boolean(this.spec?.animeChibi?.enabled);
  }""",
                """  public isActive(): boolean {
    return Boolean(this.spec?.animeChibi?.enabled);
  }

  public hasExtraEmotions(): boolean {
    return Boolean(this.spec?.animeChibi?.extraLayers);
  }""",
                1,
                "public hasExtraEmotions(): boolean",
            ),
            (
                """  private sprites: Record<'idle' | 'blink' | 'happy', HTMLImageElement> | null = null;""",
                """  private sprites: Record<'idle' | 'blink' | 'happy', HTMLImageElement> | null = null;
  private extraSprites: Partial<Record<'torso' | 'headBack' | 'headIdle' | 'headBlink' | 'headHappy' | 'angry' | 'boop' | 'dizzy' | 'sleep' | 'idleBase' | 'idleEyes' | 'idleTop', HTMLImageElement>> = {};""",
                1,
                "private extraSprites:",
            ),
            (
                """    this.sprites = {
      idle: mk(baseSrc),
      blink: mk(blinkSrc),
      happy: mk(happySrc),
    };""",
                """    this.sprites = {
      idle: mk(baseSrc),
      blink: mk(blinkSrc),
      happy: mk(happySrc),
    };
    this.extraSprites = {};
    const extra = spec.animeChibi.extraLayers;
    if (extra) {
      for (const k of ['torso', 'headBack', 'headIdle', 'headBlink', 'headHappy', 'angry', 'boop', 'dizzy', 'sleep', 'idleBase', 'idleEyes', 'idleTop'] as const) {
        const u = extra[k];
        if (u) this.extraSprites[k] = mk(u);
      }
    }""",
                1,
                "const extra = spec.animeChibi.extraLayers;",
            ),
            (
                """    if (this.sprites) {
      for (const img of Object.values(this.sprites)) {
        img.src = '';
      }
      this.sprites = null;
    }""",
                """    if (this.sprites) {
      for (const img of Object.values(this.sprites)) {
        img.src = '';
      }
      this.sprites = null;
    }
    for (const img of Object.values(this.extraSprites)) {
      if (img) img.src = '';
    }
    this.extraSprites = {};""",
                1,
                "this.extraSprites = {};\n    if (this.mouseBadgeImg)",
            ),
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
                """    let exprKey: 'idle' | 'blink' | 'happy' = 'idle';
    if (layout.privacyMode) exprKey = 'blink';
    else if (isHappy) exprKey = 'happy';
    else if (isBlinking) exprKey = 'blink';

    const img = sprites[exprKey] || sprites.idle;
    if (img && img.complete && img.naturalWidth > 0) {
      ctx.save();
      if (peekP < 0.05) {
        ctx.beginPath();
        ctx.rect(0, 0, layout.logicalW, layout.kbCenterY + 6);
        ctx.clip();
      }
      ctx.translate(g.charCenterX, g.pivotY);
      ctx.rotate(this.bodyTilt);
      ctx.scale(1 + this.bodyBob * 0.018, 1 - this.bodyBob * 0.014);
      ctx.drawImage(img, -g.drawW * 0.5, -g.drawH + g.pivotOff, g.drawW, g.drawH);

      if (exprKey === 'idle') {
        ctx.save();
        ctx.translate(-g.drawW * 0.5, -g.drawH + g.pivotOff);
        ctx.scale(g.drawW / 224, g.drawH / 278);
        this.renderLiveEyes(ctx, this.eyeGazeX, this.eyeGazeY, sprites.idle);
        ctx.restore();
      }""",
                """    const dizzyAmt = layout.dizzyAmount ?? 0;
    const boopAmt = layout.boopAmount ?? 0;
    const crossAmt = layout.crossAmount ?? 0;
    const chinAmt = layout.chinAmount ?? 0;
    const sleepAmt = layout.sleepAmount ?? 0;

    let exprKey: 'idle' | 'blink' | 'happy' | 'angry' | 'boop' | 'dizzy' | 'sleep' = 'idle';
    if (layout.privacyMode) exprKey = 'blink';
    else if (dizzyAmt > 0.15 && this.extraSprites.dizzy) exprKey = 'dizzy';
    else if (boopAmt > 0.15 && this.extraSprites.boop) exprKey = 'boop';
    else if (crossAmt > 0.15 && this.extraSprites.angry) exprKey = 'angry';
    else if (chinAmt > 0.15) exprKey = 'happy';
    else if (sleepAmt > 0.55) exprKey = 'blink';
    else if (sleepAmt > 0.12 && this.extraSprites.sleep) exprKey = 'sleep';
    else if (isHappy) exprKey = 'happy';
    else if (isBlinking) exprKey = 'blink';

    const img =
      exprKey === 'angry' || exprKey === 'boop' || exprKey === 'dizzy' || exprKey === 'sleep'
        ? this.extraSprites[exprKey] || sprites.idle
        : sprites[exprKey] || sprites.idle;

    const ready = (im: HTMLImageElement | undefined): im is HTMLImageElement =>
      Boolean(im && im.complete && im.naturalWidth > 0);

    if (ready(img)) {
      ctx.save();
      if (peekP < 0.05) {
        ctx.beginPath();
        ctx.rect(0, 0, layout.logicalW, layout.kbCenterY + 6);
        ctx.clip();
      }
      const dizzyTilt = dizzyAmt > 0.1 ? Math.sin(now * 0.011) * 0.15 * dizzyAmt : 0;
      const angryShake = crossAmt > 0.1 ? Math.sin(now * 0.042) * 2.4 * crossAmt : 0;
      const boopPop = boopAmt > 0.1 ? -Math.sin(Math.min(1, boopAmt) * Math.PI) * 5.0 : 0;
      const sleepNod = sleepAmt > 0.15 ? (0.055 + Math.sin(now * 0.0022) * 0.05) * sleepAmt : 0;

      const hasSplitGaze =
        exprKey === 'idle' &&
        ready(this.extraSprites.idleBase) &&
        ready(this.extraSprites.idleEyes) &&
        ready(this.extraSprites.idleTop);

      const hasHeadBodySplit =
        ready(this.extraSprites.torso) &&
        ready(this.extraSprites.headBack);

      if (hasHeadBodySplit) {
        // Steady torso transform; headBack + headFront pivot together around the neck joint!
        ctx.translate(g.charCenterX, g.pivotY);
        ctx.rotate(this.bodyTilt);
        ctx.scale(1 + this.bodyBob * 0.018, 1 - this.bodyBob * 0.014);

        const [neckNx, neckNy] = this.spec?.animeChibi?.neckPivot ?? [0.521, 0.695];
        const neckLocalX = -g.drawW * 0.5 + g.drawW * neckNx;
        const neckLocalY = -g.drawH + g.pivotOff + g.drawH * neckNy;
        const headDrawX = -g.drawW * neckNx;
        const headDrawY = -g.drawH * neckNy;
        const headRot = dizzyTilt + sleepNod;

        // 1) Back hair behind torso (pivots with head)
        ctx.save();
        ctx.translate(neckLocalX + angryShake, neckLocalY + boopPop);
        ctx.rotate(headRot);
        ctx.drawImage(this.extraSprites.headBack!, headDrawX, headDrawY, g.drawW, g.drawH);
        ctx.restore();

        // 2) Steady torso & neck
        ctx.drawImage(this.extraSprites.torso!, -g.drawW * 0.5, -g.drawH + g.pivotOff, g.drawW, g.drawH);

        // 3) Head front (face + expressions + front/shoulder hair, exact same neck pivot)
        const headFrontImg =
          exprKey === 'idle'
            ? this.extraSprites.headIdle
            : exprKey === 'blink'
              ? this.extraSprites.headBlink
              : exprKey === 'happy'
                ? this.extraSprites.headHappy
                : this.extraSprites[exprKey];

        ctx.save();
        ctx.translate(neckLocalX + angryShake, neckLocalY + boopPop);
        ctx.rotate(headRot);
        if (hasSplitGaze) {
          ctx.drawImage(this.extraSprites.idleBase!, headDrawX, headDrawY, g.drawW, g.drawH);
          const gx = Math.max(-4.2, Math.min(4.2, this.eyeGazeX * 0.85)) * (g.drawW / 224);
          const gy = Math.max(-3.0, Math.min(3.0, this.eyeGazeY * 0.72)) * (g.drawH / 278);
          ctx.drawImage(this.extraSprites.idleEyes!, headDrawX + gx, headDrawY + gy, g.drawW, g.drawH);
          ctx.drawImage(this.extraSprites.idleTop!, headDrawX, headDrawY, g.drawW, g.drawH);
        } else if (ready(headFrontImg)) {
          ctx.drawImage(headFrontImg, headDrawX, headDrawY, g.drawW, g.drawH);
        } else {
          ctx.drawImage(img, headDrawX, headDrawY, g.drawW, g.drawH);
        }
        ctx.restore();
      } else {
        ctx.translate(g.charCenterX + angryShake, g.pivotY + boopPop);
        ctx.rotate(this.bodyTilt + dizzyTilt + sleepNod);
        ctx.scale(1 + this.bodyBob * 0.018, 1 - this.bodyBob * 0.014);

        if (hasSplitGaze) {
          ctx.drawImage(this.extraSprites.idleBase!, -g.drawW * 0.5, -g.drawH + g.pivotOff, g.drawW, g.drawH);
          const gx = Math.max(-4.2, Math.min(4.2, this.eyeGazeX * 0.85)) * (g.drawW / 224);
          const gy = Math.max(-3.0, Math.min(3.0, this.eyeGazeY * 0.72)) * (g.drawH / 278);
          ctx.drawImage(this.extraSprites.idleEyes!, -g.drawW * 0.5 + gx, -g.drawH + g.pivotOff + gy, g.drawW, g.drawH);
          ctx.drawImage(this.extraSprites.idleTop!, -g.drawW * 0.5, -g.drawH + g.pivotOff, g.drawW, g.drawH);
        } else {
          ctx.drawImage(img, -g.drawW * 0.5, -g.drawH + g.pivotOff, g.drawW, g.drawH);
        }
      }

      if (exprKey === 'idle' && !hasSplitGaze && !this.spec?.animeChibi?.disableLiveEyes) {
        ctx.save();
        ctx.translate(-g.drawW * 0.5, -g.drawH + g.pivotOff);
        ctx.scale(g.drawW / 224, g.drawH / 278);
        this.renderLiveEyes(ctx, this.eyeGazeX, this.eyeGazeY, sprites.idle);
        ctx.restore();
      }

      if (crossAmt > 0.15) {
        const pulse = 1 + Math.sin(now * 0.018) * 0.12;
        ctx.save();
        ctx.globalAlpha = Math.min(1, crossAmt * 1.4);
        ctx.translate(g.drawW * 0.28, -g.drawH * 0.72 + g.pivotOff);
        ctx.scale(pulse, pulse);
        ctx.font = 'bold 20px sans-serif';
        ctx.fillText('💢', -10, 8);
        ctx.restore();
      }

      if (dizzyAmt > 0.15) {
        ctx.save();
        ctx.globalAlpha = Math.min(1, dizzyAmt * 1.3);
        const orbitY = -g.drawH * 0.88 + g.pivotOff;
        for (let k = 0; k < 3; k++) {
          const ang = now * 0.0055 + (k * Math.PI * 2) / 3;
          const sx = Math.cos(ang) * 44;
          const sy = orbitY + Math.sin(ang) * 11;
          ctx.font = '15px sans-serif';
          ctx.fillText('⭐', sx - 8, sy + 6);
        }
        ctx.restore();
      }

      if (sleepAmt > 0.25) {
        ctx.save();
        ctx.fillStyle = '#7bdfff';
        ctx.strokeStyle = '#254a66';
        ctx.lineWidth = 2.4;
        for (let k = 0; k < 3; k++) {
          const phase = ((now * 0.00055 + k * 0.33) % 1);
          const zx = g.drawW * 0.22 + phase * 24 + Math.sin(phase * 6) * 4;
          const zy = -g.drawH * 0.68 + g.pivotOff - phase * 42;
          const alpha = Math.sin(phase * Math.PI) * Math.min(1, sleepAmt * 1.4);
          ctx.globalAlpha = alpha;
          ctx.font = `bold ${Math.round(12 + phase * 7)}px sans-serif`;
          ctx.strokeText('Z', zx, zy);
          ctx.fillText('Z', zx, zy);
        }
        ctx.restore();
      }

      if (chinAmt > 0.15 && Math.random() < 0.09) {
        this.spawnParticles(g.charCenterX + (Math.random() - 0.5) * 60, g.pivotY - g.drawH * 0.55, 1, false);
      }""",
                1,
                "const hasSplitGaze =",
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
                1,
                "if (exprKey === 'idle' && !this.spec?.animeChibi?.disableLiveEyes)",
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
                """    const shoulderBand = this.spec?.animeChibi?.shoulderOverlayBand;
    const torsoOverlayImg =
      this.extraSprites.torso && this.extraSprites.torso.complete && this.extraSprites.torso.naturalWidth > 0
        ? this.extraSprites.torso
        : sprites.idle;
    if (!layout.privacyMode && shoulderBand && torsoOverlayImg.complete && torsoOverlayImg.naturalWidth > 0) {
      const [topFrac, botFrac] = shoulderBand;
      const ih = torsoOverlayImg.naturalHeight;
      const iw = torsoOverlayImg.naturalWidth;
      const sy = Math.round(ih * topFrac);
      const sh = Math.max(1, Math.round(ih * (botFrac - topFrac)));
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, 0, layout.logicalW, layout.kbCenterY - layout.kbHeight * 0.5 + 3);
      ctx.clip();
      ctx.translate(g.charCenterX, g.pivotY);
      ctx.rotate(this.bodyTilt);
      ctx.scale(1 + this.bodyBob * 0.018, 1 - this.bodyBob * 0.014);
      ctx.drawImage(
        torsoOverlayImg,
        0,
        sy,
        iw,
        sh,
        -g.drawW * 0.5,
        -g.drawH + g.pivotOff + g.drawH * topFrac,
        g.drawW,
        g.drawH * (botFrac - topFrac),
      );
      ctx.restore();
    } else if (!layout.privacyMode && !this.spec?.animeChibi?.disableShoulderRuffle) {
      const ruffleOverlay = this.ensureShoulderRuffleCanvas(sprites.idle);""",
                1,
                "const shoulderBand = this.spec?.animeChibi?.shoulderOverlayBand;",
            ),
            (
                """    const rSh = pose === 'fishing' ? 7.6 : 8.4;
    const rMid = pose === 'fishing' ? 7.1 : 8.0;
    const rWrist = pose === 'fishing' ? 6.2 : 7.2;""",
                """    const smoothArms = Boolean(this.spec?.animeChibi?.smoothChibiArms);
    const rSh = smoothArms ? (pose === 'fishing' ? 6.8 : 7.2) : pose === 'fishing' ? 7.6 : 8.4;
    const rMid = smoothArms ? (pose === 'fishing' ? 6.2 : 6.6) : pose === 'fishing' ? 7.1 : 8.0;
    const rWrist = smoothArms ? (pose === 'fishing' ? 5.4 : 5.8) : pose === 'fishing' ? 6.2 : 7.2;""",
                1,
                "const smoothArms = Boolean(this.spec?.animeChibi?.smoothChibiArms);",
            ),
            (
                """    ctx.save();
    ctx.clip();
    ctx.strokeStyle = pal.rib;
    ctx.lineWidth = 1.05;
    for (const frac of [-0.52, -0.17, 0.17, 0.52]) {
      ctx.beginPath();
      ctx.moveTo(sx + nx * (rSh * frac), sy + ny * (rSh * frac));
      ctx.quadraticCurveTo(
        midX + nx * (rMid * frac),
        midY + ny * (rMid * frac),
        wx + nx * (rWrist * frac),
        wy + ny * (rWrist * frac),
      );
      ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(255, 240, 245, 0.58)';
    ctx.lineWidth = 1.8;
    const topSign = ny < 0 ? 1 : -1;
    ctx.beginPath();
    ctx.moveTo(sx + nx * (rSh * 0.45 * topSign), sy + ny * (rSh * 0.45 * topSign));
    ctx.quadraticCurveTo(
      midX + nx * (rMid * 0.45 * topSign),
      midY + ny * (rMid * 0.45 * topSign),
      wx + nx * (rWrist * 0.45 * topSign),
      wy + ny * (rWrist * 0.45 * topSign),
    );
    ctx.stroke();
    ctx.restore();""",
                """    if (!smoothArms) {
      ctx.save();
      ctx.clip();
      ctx.strokeStyle = pal.rib;
      ctx.lineWidth = 1.05;
      for (const frac of [-0.52, -0.17, 0.17, 0.52]) {
        ctx.beginPath();
        ctx.moveTo(sx + nx * (rSh * frac), sy + ny * (rSh * frac));
        ctx.quadraticCurveTo(
          midX + nx * (rMid * frac),
          midY + ny * (rMid * frac),
          wx + nx * (rWrist * frac),
          wy + ny * (rWrist * frac),
        );
        ctx.stroke();
      }
      ctx.strokeStyle = 'rgba(255, 240, 245, 0.58)';
      ctx.lineWidth = 1.8;
      const topSign = ny < 0 ? 1 : -1;
      ctx.beginPath();
      ctx.moveTo(sx + nx * (rSh * 0.45 * topSign), sy + ny * (rSh * 0.45 * topSign));
      ctx.quadraticCurveTo(
        midX + nx * (rMid * 0.45 * topSign),
        midY + ny * (rMid * 0.45 * topSign),
        wx + nx * (rWrist * 0.45 * topSign),
        wy + ny * (rWrist * 0.45 * topSign),
      );
      ctx.stroke();
      ctx.restore();
    } else {
      ctx.save();
      ctx.clip();
      const shadeSign = ny < 0 ? -1 : 1;
      ctx.strokeStyle = 'rgba(218, 165, 148, 0.34)';
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.moveTo(sx + nx * (rSh * 0.58 * shadeSign), sy + ny * (rSh * 0.58 * shadeSign));
      ctx.quadraticCurveTo(
        midX + nx * (rMid * 0.58 * shadeSign),
        midY + ny * (rMid * 0.58 * shadeSign),
        wx + nx * (rWrist * 0.58 * shadeSign),
        wy + ny * (rWrist * 0.58 * shadeSign),
      );
      ctx.stroke();
      ctx.restore();
    }""",
                1,
                "if (!smoothArms) {",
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
            paw_outline_color: Some("#5a423c".to_string()),
            accent_color: Some("#55DDEE".to_string()),
            accent_side_color: Some("#22AAC4".to_string()),
            ..Default::default()
        },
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
        },""",
                1,
                '"bandori-hina"',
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
    "bandori-hina",
    "bandori-sayo",
    "black",""",
                1,
                '"bandori-hina"',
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
    "bandori-hina".to_string()
}""",
                1,
                '"bandori-hina"',
            ),
        ],
    )


if __name__ == "__main__":
    main()
