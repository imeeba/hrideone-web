<?php
/**
 * Posts as cards, optionally with page numbers. The class names are the ones the page designs were written for.
 *
 * @package hri-core
 *
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

global $wp_query;

$hri_page = max( 1, (int) get_query_var( 'paged' ), (int) get_query_var( 'page' ) );
if ( ! empty( $attributes['inherit'] ) && ! is_singular() ) {
	$hri_query = $wp_query;
} else {
	$hri_args = array(
		'post_type'           => 'post',
		'post_status'         => 'publish',
		'posts_per_page'      => max( 1, min( 24, (int) $attributes['count'] ) ),
		'ignore_sticky_posts' => true,
		'no_found_rows'       => empty( $attributes['paged'] ),
		'paged'               => empty( $attributes['paged'] ) ? 1 : $hri_page,
	);
	if ( '' !== $attributes['category'] ) {
		$hri_args['category_name'] = sanitize_title( $attributes['category'] );
	}
	$hri_query = new WP_Query( $hri_args );
}
if ( ! $hri_query->posts ) {
	printf( '<div %s><p class="hri-posts-empty">%s</p></div>', get_block_wrapper_attributes(), esc_html__( 'ยังไม่มีบทความ', 'hri-core' ) ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
	return;
}
?>
<div <?php echo get_block_wrapper_attributes(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>><div class="el-posts-container el-posts el-posts--skin-cards el-grid el-has-item-ratio" role="list">
	<?php
	foreach ( $hri_query->posts as $hri_post ) :
		$hri_link  = get_permalink( $hri_post );
		$hri_title = get_the_title( $hri_post );
		$hri_cats  = get_the_category( $hri_post->ID );
		$hri_cat   = $hri_cats && 'uncategorized' !== $hri_cats[0]->slug && 1 !== (int) $hri_cats[0]->term_id ? $hri_cats[0]->name : '';
		?>
		<article class="el-post el-grid-item" role="listitem">
			<div class="el-post__card">
				<?php if ( has_post_thumbnail( $hri_post ) ) : ?>
					<a class="el-post__thumbnail__link" href="<?php echo esc_url( $hri_link ); ?>" tabindex="-1" aria-hidden="true"><div class="el-post__thumbnail"><?php echo get_the_post_thumbnail( $hri_post, 'medium_large', array( 'alt' => '', 'loading' => 'lazy' ) ); ?></div></a>
				<?php endif; ?>
				<?php if ( $hri_cat ) : ?>
					<div class="el-post__badge"><?php echo esc_html( $hri_cat ); ?></div>
				<?php endif; ?>
				<div class="el-post__text">
					<?php if ( ! empty( $attributes['showDate'] ) ) : ?>
						<div class="el-post__meta-data bq-date"><span class="el-post-date"><?php echo esc_html( get_the_date( '', $hri_post ) ); ?></span></div>
					<?php endif; ?>
					<h3 class="el-post__title"><a href="<?php echo esc_url( $hri_link ); ?>"><?php echo esc_html( $hri_title ); ?></a></h3>
					<a class="el-post__read-more" href="<?php echo esc_url( $hri_link ); ?>" tabindex="-1" aria-hidden="true"><?php echo esc_html( $attributes['more'] ); ?></a>
				</div>
			</div>
		</article>
	<?php endforeach; ?>
</div>
	<?php
	if ( ( ! empty( $attributes['paged'] ) || ! empty( $attributes['inherit'] ) ) && $hri_query->max_num_pages > 1 ) {
		$hri_links = paginate_links(
			array(
				'base'      => str_replace( '999999999', '%#%', esc_url( get_pagenum_link( 999999999 ) ) ),
				'format'    => '',
				'current'   => $hri_page,
				'total'     => (int) $hri_query->max_num_pages,
				'prev_text' => '<span class="hri-i hri-i--prev" aria-hidden="true"></span>' . esc_html__( 'ก่อนหน้า', 'hri-core' ),
				'next_text' => esc_html__( 'ถัดไป', 'hri-core' ) . '<span class="hri-i hri-i--next" aria-hidden="true"></span>',
				'type'      => 'plain',
			)
		);
		printf( '<nav class="el-pagination" aria-label="%s">%s</nav>', esc_attr__( 'หน้าของรายการบทความ', 'hri-core' ), $hri_links ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- built by core.
	}
	?>
</div>
