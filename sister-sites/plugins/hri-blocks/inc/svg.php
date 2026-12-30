<?php
/**
 * Inline SVG pictures (block hri/svg): the list of markup that is allowed through.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

/**
 * SVG markup with scripts, event handlers and outside references removed.
 */
function hri_svg_clean( string $svg ): string {
	static $allowed = null;
	$start = stripos( $svg, '<svg' );
	if ( false === $start ) {
		return '';
	}
	$svg = substr( $svg, $start );
	$svg = (string) preg_replace( '#<(script|foreignObject|iframe)\b.*?</\1\s*>#is', '', $svg );
	if ( null === $allowed ) {
		$shared = array_fill_keys(
			array(
				'id', 'class', 'style', 'transform', 'opacity', 'fill', 'fill-opacity', 'fill-rule', 'clip-rule', 'clip-path', 'mask', 'filter',
				'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'stroke-dasharray', 'stroke-dashoffset', 'stroke-opacity', 'stroke-miterlimit',
				'vector-effect', 'pathlength', 'marker-end', 'marker-start', 'marker-mid', 'paint-order', 'color', 'visibility', 'display', 'tabindex', 'data-i', 'data-k', 'data-a', 'data-w', 'aria-hidden', 'aria-label', 'role', 'focusable',
				'font-size', 'font-weight', 'font-family', 'font-style', 'text-anchor', 'dominant-baseline', 'letter-spacing',
			),
			true
		);
		$with    = static fn( array $more ) => $shared + array_fill_keys( $more, true );
		$allowed = array(
			'svg'            => $with( array( 'xmlns', 'viewbox', 'width', 'height', 'preserveaspectratio', 'x', 'y' ) ),
			'g'              => $shared,
			'path'           => $with( array( 'd' ) ),
			'circle'         => $with( array( 'cx', 'cy', 'r' ) ),
			'ellipse'        => $with( array( 'cx', 'cy', 'rx', 'ry' ) ),
			'rect'           => $with( array( 'x', 'y', 'width', 'height', 'rx', 'ry' ) ),
			'line'           => $with( array( 'x1', 'y1', 'x2', 'y2' ) ),
			'polyline'       => $with( array( 'points' ) ),
			'polygon'        => $with( array( 'points' ) ),
			'text'           => $with( array( 'x', 'y', 'dx', 'dy', 'textlength', 'lengthadjust' ) ),
			'tspan'          => $with( array( 'x', 'y', 'dx', 'dy' ) ),
			'textpath'       => $with( array( 'href', 'startoffset' ) ),
			'a'              => $with( array( 'href', 'target', 'rel' ) ),
			'image'          => $with( array( 'href', 'x', 'y', 'width', 'height', 'preserveaspectratio' ) ),
			'style'          => array(),
			'title'          => array(),
			'desc'           => array(),
			'defs'           => array(),
			'symbol'         => $with( array( 'viewbox' ) ),
			'use'            => $with( array( 'href', 'x', 'y', 'width', 'height' ) ),
			'lineargradient' => $with( array( 'x1', 'y1', 'x2', 'y2', 'gradientunits', 'gradienttransform' ) ),
			'radialgradient' => $with( array( 'cx', 'cy', 'r', 'fx', 'fy', 'gradientunits', 'gradienttransform' ) ),
			'stop'           => $with( array( 'offset', 'stop-color', 'stop-opacity' ) ),
			'clippath'       => $with( array( 'clippathunits' ) ),
			'mask'           => $with( array( 'x', 'y', 'width', 'height', 'maskunits' ) ),
			'pattern'        => $with( array( 'x', 'y', 'width', 'height', 'patternunits', 'patterntransform' ) ),
			'marker'         => $with( array( 'markerwidth', 'markerheight', 'refx', 'refy', 'orient', 'markerunits', 'viewbox' ) ),
			'filter'         => $with( array( 'x', 'y', 'width', 'height', 'filterunits' ) ),
			'fegaussianblur' => array( 'stddeviation' => true, 'in' => true, 'result' => true ),
			'feoffset'       => array( 'dx' => true, 'dy' => true, 'in' => true, 'result' => true ),
			'feblend'        => array( 'in' => true, 'in2' => true, 'mode' => true ),
			'femerge'        => array(),
			'femergenode'    => array( 'in' => true ),
			'fecolormatrix'  => array( 'type' => true, 'values' => true, 'in' => true ),
			'fedropshadow'   => array( 'dx' => true, 'dy' => true, 'stddeviation' => true, 'flood-color' => true, 'flood-opacity' => true, 'in' => true, 'result' => true ),
			'animate'        => array( 'attributename' => true, 'values' => true, 'dur' => true, 'repeatcount' => true, 'begin' => true, 'from' => true, 'to' => true, 'keytimes' => true, 'calcmode' => true, 'keysplines' => true, 'fill' => true ),
			'animatemotion'  => array( 'path' => true, 'dur' => true, 'repeatcount' => true, 'begin' => true, 'rotate' => true, 'keypoints' => true, 'keytimes' => true, 'calcmode' => true, 'fill' => true ),
			'animatetransform' => array( 'attributename' => true, 'type' => true, 'values' => true, 'dur' => true, 'repeatcount' => true, 'begin' => true, 'from' => true, 'to' => true, 'additive' => true ),
		);
	}
	// Drawings use CSS that the post filter does not know (custom properties, animation, transform origin).
	$styles = static fn( array $names ) => array_merge( $names, array( 'transform', 'transform-origin', 'transform-box', 'animation', 'animation-delay', 'animation-duration', 'transition', 'transition-delay', 'opacity', 'fill', 'stroke', 'stroke-width', 'stroke-dasharray', 'stroke-dashoffset', 'mix-blend-mode', 'isolation', 'display', 'visibility' ) );
	add_filter( 'safe_style_css', $styles );
	$svg = wp_kses( $svg, $allowed, array( 'http', 'https' ) );
	remove_filter( 'safe_style_css', $styles );
	// `use` and `textPath` may only point inside the picture.
	$svg = (string) preg_replace( '/(<(?:use|textpath)\b[^>]*?)\s(?:xlink:)?href="(?!#)[^"]*"/i', '$1', $svg );
	// The filter writes every name in lower case, and SVG reads names such as viewBox exactly.
	static $names = null;
	if ( null === $names ) {
		$names = array();
		foreach ( explode( ' ', 'viewBox preserveAspectRatio clipPath linearGradient radialGradient gradientUnits gradientTransform patternUnits patternTransform stdDeviation textPath startOffset markerWidth markerHeight markerUnits refX refY textLength lengthAdjust clipPathUnits maskUnits filterUnits feGaussianBlur feOffset feMerge feMergeNode feBlend feColorMatrix feDropShadow pathLength attributeName repeatCount animateTransform keyTimes calcMode keySplines' ) as $name ) {
			$names[ strtolower( $name ) ] = $name;
		}
	}
	return (string) preg_replace_callback(
		'/(?<=[\s<\/])(' . implode( '|', array_keys( $names ) ) . ')(?=[\s=>\/])/',
		static fn( array $m ) => $names[ $m[1] ],
		$svg
	);
}
