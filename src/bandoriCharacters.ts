import type { CatSkinConfig } from './catSkins';
import type { Sprite2DSpec } from './wardrobeTypes';

import sayoIdleUrl from './assets/bandori/sayo/idle.webp';
import sayoBlinkUrl from './assets/bandori/sayo/blink.webp';
import sayoHappyUrl from './assets/bandori/sayo/happy.webp';

import hinaIdleUrl from './assets/bandori/hina/idle.webp';
import hinaBlinkUrl from './assets/bandori/hina/blink.webp';
import hinaHappyUrl from './assets/bandori/hina/happy.webp';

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
  shoulderL: [0.421, 0.699] as [number, number],
  shoulderR: [0.596, 0.703] as [number, number],
  eyeL: [0.357, 0.484] as [number, number],
  eyeR: [0.617, 0.506] as [number, number],
};

export const BANDORI_CHARACTERS: readonly BandoriCharacterDef[] = [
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
        ...BANDORI_SD_ANCHORS,
        accentRippleColor: '#00AABB',
        sleevePalette: {
          top: '#f2f5f7',
          mid: '#ffffff',
          bright: '#ffffff',
          cuff: '#e2e8ec',
          rib: 'rgba(130, 148, 158, 0.32)',
          outline: '#4a3d3c',
          skin: '#fde7df',
        },
      },
      layers: {
        base: { assetId: 'bandori-sayo-idle', url: sayoIdleUrl },
        blink: { assetId: 'bandori-sayo-blink', url: sayoBlinkUrl },
        happy: { assetId: 'bandori-sayo-happy', url: sayoHappyUrl },
      },
    },
  },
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
      pawOutlineColor: '#6a4640',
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
        ...BANDORI_SD_ANCHORS,
        accentRippleColor: '#55DDEE',
        sleevePalette: {
          top: '#2e3e6e',
          mid: '#fde7df',
          bright: '#fff2ec',
          cuff: '#f5d2c4',
          rib: 'rgba(218, 150, 130, 0.22)',
          outline: '#6a4640',
          skin: '#fde7df',
        },
      },
      layers: {
        base: { assetId: 'bandori-hina-idle', url: hinaIdleUrl },
        blink: { assetId: 'bandori-hina-blink', url: hinaBlinkUrl },
        happy: { assetId: 'bandori-hina-happy', url: hinaHappyUrl },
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
