import type { CatSkinConfig } from './catSkins';
import type { Sprite2DSpec } from './wardrobeTypes';

import hinaIdleUrl from './assets/bandori/hina/idle.webp';
import hinaBlinkUrl from './assets/bandori/hina/blink.webp';
import hinaHappyUrl from './assets/bandori/hina/happy.webp';
import hinaTorsoUrl from './assets/bandori/hina/torso.webp';
import hinaHeadBackUrl from './assets/bandori/hina/head_back.webp';
import hinaHeadIdleUrl from './assets/bandori/hina/head_idle.webp';
import hinaHeadBlinkUrl from './assets/bandori/hina/head_blink.webp';
import hinaHeadHappyUrl from './assets/bandori/hina/head_happy.webp';
import hinaHeadAngryUrl from './assets/bandori/hina/head_angry.webp';
import hinaHeadBoopUrl from './assets/bandori/hina/head_boop.webp';
import hinaHeadDizzyUrl from './assets/bandori/hina/head_dizzy.webp';
import hinaHeadSleepUrl from './assets/bandori/hina/head_sleep.webp';
import hinaHeadIdleBaseUrl from './assets/bandori/hina/head_idle_base.webp';
import hinaHeadIdleEyesUrl from './assets/bandori/hina/head_idle_eyes.webp';
import hinaHeadIdleTopUrl from './assets/bandori/hina/head_idle_top.webp';

import sayoIdleUrl from './assets/bandori/sayo/idle.webp';
import sayoBlinkUrl from './assets/bandori/sayo/blink.webp';
import sayoHappyUrl from './assets/bandori/sayo/happy.webp';
import sayoTorsoUrl from './assets/bandori/sayo/torso.webp';
import sayoHeadBackUrl from './assets/bandori/sayo/head_back.webp';
import sayoHeadIdleUrl from './assets/bandori/sayo/head_idle.webp';
import sayoHeadBlinkUrl from './assets/bandori/sayo/head_blink.webp';
import sayoHeadHappyUrl from './assets/bandori/sayo/head_happy.webp';
import sayoHeadAngryUrl from './assets/bandori/sayo/head_angry.webp';
import sayoHeadBoopUrl from './assets/bandori/sayo/head_boop.webp';
import sayoHeadDizzyUrl from './assets/bandori/sayo/head_dizzy.webp';
import sayoHeadSleepUrl from './assets/bandori/sayo/head_sleep.webp';
import sayoHeadIdleBaseUrl from './assets/bandori/sayo/head_idle_base.webp';
import sayoHeadIdleEyesUrl from './assets/bandori/sayo/head_idle_eyes.webp';
import sayoHeadIdleTopUrl from './assets/bandori/sayo/head_idle_top.webp';

export interface BandoriCharacterDef {
  id: string;
  name: string;
  band: string;
  emoji: string;
  accentColor: string;
  accentSideColor: string;
  skin: CatSkinConfig;
  sprite2d: Sprite2DSpec;
}

const BANDORI_SD_ANCHORS = {
  shoulderL: [0.411, 0.783] as [number, number],
  shoulderR: [0.608, 0.787] as [number, number],
  eyeL: [0.305, 0.444] as [number, number],
  eyeR: [0.656, 0.468] as [number, number],
  neckPivot: [0.521, 0.695] as [number, number],
  shoulderOverlayBand: [0.76, 0.94] as [number, number],
};

export const BANDORI_CHARACTERS: readonly BandoriCharacterDef[] = [
  {
    id: 'bandori-hina',
    name: '冰川日菜',
    band: 'Pastel*Palettes',
    emoji: '⭐',
    accentColor: '#55DDEE',
    accentSideColor: '#22AAC4',
    skin: {
      id: 'bandori-hina',
      name: '冰川日菜',
      emoji: '⭐',
      builtin: true,
      furColor: '#8cd2c6',
      furSecondaryColor: '#304478',
      outlineColor: '#3b4958',
      pattern: 'solid',
      eyeColorTop: '#76c446',
      eyeColorBottom: '#d0f27e',
      pupilColor: '#213a18',
      eyeCatchlight: true,
      squintColor: '#2b443b',
      blushColor: '#f8a898',
      armColor: '#fde7df',
      pawColor: '#fde7df',
      pawOutlineColor: '#5a423c',
      accentColor: '#55DDEE',
      accentSideColor: '#22AAC4',
      spots: [],
    },
    sprite2d: {
      showKuroKeyboard: true,
      animeChibi: {
        enabled: true,
        disableLiveEyes: true,
        disableShoulderRuffle: true,
        smoothChibiArms: true,
        ...BANDORI_SD_ANCHORS,
        accentRippleColor: '#55DDEE',
        sleevePalette: {
          top: '#f4d2c5',
          mid: '#fde7df',
          bright: '#fff3ee',
          cuff: '#f7d8cc',
          rib: 'rgba(220, 160, 145, 0.0)',
          outline: '#5a423c',
          skin: '#fde7df',
        },
        extraLayers: {
          torso: hinaTorsoUrl,
          headBack: hinaHeadBackUrl,
          headIdle: hinaHeadIdleUrl,
          headBlink: hinaHeadBlinkUrl,
          headHappy: hinaHeadHappyUrl,
          angry: hinaHeadAngryUrl,
          boop: hinaHeadBoopUrl,
          dizzy: hinaHeadDizzyUrl,
          sleep: hinaHeadSleepUrl,
          idleBase: hinaHeadIdleBaseUrl,
          idleEyes: hinaHeadIdleEyesUrl,
          idleTop: hinaHeadIdleTopUrl,
        },
      },
      layers: {
        base: { assetId: 'bandori-hina-idle', url: hinaIdleUrl },
        blink: { assetId: 'bandori-hina-blink', url: hinaBlinkUrl },
        happy: { assetId: 'bandori-hina-happy', url: hinaHappyUrl },
      },
    },
  },
  {
    id: 'bandori-sayo',
    name: '冰川纱夜',
    band: 'Roselia',
    emoji: '🌹',
    accentColor: '#00AABB',
    accentSideColor: '#007788',
    skin: {
      id: 'bandori-sayo',
      name: '冰川纱夜',
      emoji: '🌹',
      builtin: true,
      furColor: '#88c8be',
      furSecondaryColor: '#5d7a64',
      outlineColor: '#3a4a45',
      pattern: 'solid',
      eyeColorTop: '#6bb844',
      eyeColorBottom: '#c2ea78',
      pupilColor: '#1f3618',
      eyeCatchlight: true,
      squintColor: '#2c4438',
      blushColor: '#f6a89c',
      armColor: '#f4f6f8',
      pawColor: '#fde7df',
      pawOutlineColor: '#4a3d3c',
      accentColor: '#00AABB',
      accentSideColor: '#007788',
      spots: [],
    },
    sprite2d: {
      showKuroKeyboard: true,
      animeChibi: {
        enabled: true,
        disableLiveEyes: true,
        disableShoulderRuffle: true,
        smoothChibiArms: true,
        ...BANDORI_SD_ANCHORS,
        accentRippleColor: '#00AABB',
        sleevePalette: {
          top: '#edf2f5',
          mid: '#ffffff',
          bright: '#ffffff',
          cuff: '#e0e7ec',
          rib: 'rgba(130, 148, 158, 0.0)',
          outline: '#4a3d3c',
          skin: '#fde7df',
        },
        extraLayers: {
          torso: sayoTorsoUrl,
          headBack: sayoHeadBackUrl,
          headIdle: sayoHeadIdleUrl,
          headBlink: sayoHeadBlinkUrl,
          headHappy: sayoHeadHappyUrl,
          angry: sayoHeadAngryUrl,
          boop: sayoHeadBoopUrl,
          dizzy: sayoHeadDizzyUrl,
          sleep: sayoHeadSleepUrl,
          idleBase: sayoHeadIdleBaseUrl,
          idleEyes: sayoHeadIdleEyesUrl,
          idleTop: sayoHeadIdleTopUrl,
        },
      },
      layers: {
        base: { assetId: 'bandori-sayo-idle', url: sayoIdleUrl },
        blink: { assetId: 'bandori-sayo-blink', url: sayoBlinkUrl },
        happy: { assetId: 'bandori-sayo-happy', url: sayoHappyUrl },
      },
    },
  },
];

export const BANDORI_BUILTIN_CATS: CatSkinConfig[] = BANDORI_CHARACTERS.map((c) => c.skin);

const BANDORI_BY_ID = new Map<string, BandoriCharacterDef>(
  BANDORI_CHARACTERS.map((c) => [c.id, c]),
);

export function isBandoriBreedId(id: string | null | undefined): boolean {
  return Boolean(id && BANDORI_BY_ID.has(id));
}

export function getBandoriSprite2DSpec(id: string | null | undefined): Sprite2DSpec | null {
  if (!id) return null;
  return BANDORI_BY_ID.get(id)?.sprite2d ?? null;
}
