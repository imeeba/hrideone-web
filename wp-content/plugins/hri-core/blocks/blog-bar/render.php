<?php
/**
 * Category buttons and the article search box of the blog.
 *
 * @package hri-core
 *
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

$hri_blog  = get_page_by_path( 'blog' );
$hri_home  = $hri_blog ? get_permalink( $hri_blog ) : home_url( '/' );
$hri_terms = get_categories( array( 'hide_empty' => true, 'exclude' => array( (int) get_option( 'default_category' ) ) ) );
$hri_here  = is_category() ? (int) get_queried_object_id() : 0;
$hri_item  = static function ( string $url, string $label, bool $on ): string {
	return sprintf( '<a class="hri-btn%s" href="%s"%s>%s</a>', $on ? ' on' : '', esc_url( $url ), $on ? ' aria-current="page"' : '', esc_html( $label ) );
};
?>
<nav <?php echo get_block_wrapper_attributes( array( 'class' => 'bq-bar' ) ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?> aria-label="<?php esc_attr_e( 'หมวดบทความและค้นหา', 'hri-core' ); ?>">
	<div class="bq-ch">
		<?php
		echo $hri_item( $hri_home, (string) $attributes['all'], ! $hri_here && ! is_search() ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- escaped above.
		foreach ( $hri_terms as $hri_term ) {
			echo $hri_item( get_category_link( $hri_term ), $hri_term->name, $hri_here === (int) $hri_term->term_id ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		}
		?>
	</div>
	<form class="bq-f" role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>">
		<input type="search" name="s" required value="<?php echo esc_attr( get_search_query() ); ?>" placeholder="<?php echo esc_attr( $attributes['placeholder'] ); ?>" aria-label="<?php echo esc_attr( $attributes['placeholder'] ); ?>">
		<input type="hidden" name="post_type" value="post">
		<button class="hri-btn" type="submit"><?php echo esc_html( $attributes['button'] ); ?></button>
	</form>
</nav>
