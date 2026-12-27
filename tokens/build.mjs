#!/usr/bin/env node
/**
 * Build theme.json from tokens/tokens.json + tokens/theme.base.json.
 * Usage: node tokens/build.mjs
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const tokens = JSON.parse(readFileSync(resolve(here, 'tokens.json'), 'utf8'));
const base = JSON.parse(readFileSync(resolve(here, 'theme.base.json'), 'utf8'));
const out = resolve(here, '../wp-content/themes/hri-theme/theme.json');

const prim = tokens.color.primitive;
const ref = (path) => {
	const [group, step] = path.split('.');
	const v = prim[group]?.[step];
	if (!v) throw new Error(`Unknown color reference: ${path}`);
	return v;
};

// Must match LATIN / THAI in scripts/subset-fonts.py.
const RANGES = {
	thai: 'U+0E01-0E5B, U+200C-200D, U+25CC',
	latin: 'U+0020-007E, U+00A0-00FF, U+2013-2014, U+2018-201A, U+201C-201E, U+2022, U+2026, U+20AC, U+2122, U+2190-2193, U+2212',
};

const plexFaces = ['300', '400', '500', '600'].flatMap((weight) =>
	['thai', 'latin'].map((subset) => ({
		fontFamily: 'IBM Plex Sans Thai',
		fontStyle: 'normal',
		fontWeight: weight,
		fontDisplay: 'swap',
		src: [`file:./assets/fonts/ibm-plex-sans-thai/plex-${subset}-${weight}.woff2`],
		unicodeRange: RANGES[subset],
	}))
);
// The italic file is fetched only on pages that set a heading in italics (the Grand pages).
const frauncesFaces = [
	{
		fontFamily: 'Fraunces',
		fontStyle: 'normal',
		fontWeight: '400 600',
		fontDisplay: 'swap',
		src: ['file:./assets/fonts/fraunces/fraunces-latin.woff2'],
		unicodeRange: RANGES.latin,
	},
	{
		fontFamily: 'Fraunces',
		fontStyle: 'italic',
		fontWeight: '300 700',
		fontDisplay: 'swap',
		src: ['file:./assets/fonts/fraunces/fraunces-italic-latin.woff2'],
		unicodeRange: RANGES.latin,
	},
];
const faces = { body: plexFaces, display: frauncesFaces };

const theme = structuredClone(base);
const s = (theme.settings ??= {});

s.color = {
	...(s.color ?? {}),
	palette: tokens.color.semantic.map(({ slug, name, ref: r }) => ({ slug, name, color: ref(r) })),
	gradients: tokens.color.gradient.map(({ slug, name, stops, angle }) => ({
		slug,
		name,
		gradient: `linear-gradient(${angle}deg, ${ref(stops[0])} 0%, ${ref(stops[1])} 100%)`,
	})),
};

s.typography = {
	...(s.typography ?? {}),
	fontFamilies: tokens.font.family.map(({ slug, name, stack }) => ({
		slug,
		name,
		fontFamily: stack,
		...(faces[slug] ? { fontFace: faces[slug] } : {}),
	})),
	fontSizes: tokens.font.size.map(({ slug, name, min, max }) => ({
		slug,
		name,
		size: max,
		fluid: min === max ? false : { min, max },
	})),
};

s.spacing = {
	...(s.spacing ?? {}),
	spacingSizes: tokens.spacing.map(({ slug, name, size }) => ({ slug, name, size })),
};

s.shadow = { ...(s.shadow ?? {}), presets: tokens.shadow };

s.layout = { contentSize: tokens.layout.content, wideSize: tokens.layout.wide };

s.custom = {
	...(s.custom ?? {}),
	color: prim,
	radius: tokens.radius,
	lineHeight: tokens.font.lineHeight,
	fontWeight: tokens.font.weight,
	ratio: tokens.ratio,
	tap: tokens.tap,
	motion: tokens.motion,
	gutter: tokens.layout.gutter,
};

writeFileSync(out, JSON.stringify(theme, null, '\t') + '\n');
console.log(`theme.json written: ${s.color.palette.length} colors, ${s.typography.fontSizes.length} font sizes, ${s.spacing.spacingSizes.length} spacing steps`);
