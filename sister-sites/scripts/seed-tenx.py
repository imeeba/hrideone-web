#!/usr/bin/env python3
"""Writes /tmp/tenx-seed.json (activities, posts and the pictures their cards show) from the frozen copies, then
fills the local site:  python3 sister-sites/scripts/seed-tenx.py"""
import glob
import json
import os
import re
import subprocess

from kit import DOM, ROOT, load

pictures = {}
for page in ('t_gallery', 't_news', 't_home', 't_s', 't_yearbook'):
    for img in load(page).select('img[class*=wp-image-]'):
        number = int(re.search(r'wp-image-(\d+)', ' '.join(img['class'])).group(1))
        files = {}
        for part in (img.get('srcset') or img['src'] + ' ' + img.get('width', '1') + 'w').split(', '):
            url, width = part.rsplit(' ', 1)
            files[int(width[:-1])] = url.split('/uploads/')[1]
        sizes, full = {}, None
        for width, file in files.items():
            small = re.search(r'-(\d+)x(\d+)\.\w+$', file)
            if small:
                sizes[f's{width}' if width != 1024 else 'large'] = {'file': file.rsplit('/', 1)[1], 'width': width, 'height': int(small.group(2)), 'mime-type': 'image/webp'}
            else:
                full = (width, file)
        if not full:
            file = re.sub(r'-\d+x\d+(?=\.\w+$)', '', next(iter(files.values())))
            full = (2048, file)
        ratio = next(iter(sizes.values())) if sizes else {'width': int(img.get('width', 1)), 'height': int(img.get('height', 1))}
        pictures[number] = {'alt': img.get('alt', ''), 'meta': {'width': full[0], 'height': round(full[0] * ratio['height'] / ratio['width']), 'file': full[1], 'sizes': sizes}}
items = [dict(x, type='gallery') for f in sorted(glob.glob(os.path.join(DOM, 'tenx-rest', 'gal*.json'))) for x in json.load(open(f))]
items += [dict(x, type='post') for x in json.load(open(os.path.join(DOM, 'tenx-rest', 'posts.json')))]
kinds = {42: ('lecture', 'บรรยาย'), 43: ('activity', 'กิจกรรม')}
out = [{'id': x['id'], 'type': x['type'], 'slug': x['slug'], 'title': x['title']['rendered'], 'date': x['date'].replace('T', ' '), 'excerpt': re.sub(r'<[^>]+>', '', x['excerpt']['rendered']).strip(), 'image': x['featured_media'],
        'kind': kinds.get((x.get('gallery_type') or [0])[0], ('visit', 'ศึกษาดูงาน')) if x['type'] == 'gallery' else None} for x in items]
json.dump({'items': out, 'pictures': pictures}, open('/tmp/tenx-seed.json', 'w'), ensure_ascii=False)
print(len(out), 'items', len(pictures), 'pictures', len([x for x in out if x['image'] not in pictures]), 'without a picture')
base = os.path.dirname(os.path.dirname(ROOT))
subprocess.run(['php', base + '/hri-local/wp-cli.phar', '--allow-root', f'--path={base}/tenx-local/wp', '--user=admin', 'eval', r'''
$seed = json_decode( file_get_contents( "/tmp/tenx-seed.json" ), true );
global $wpdb;
foreach ( $seed["pictures"] as $id => $picture ) {
	if ( ! get_post( $id ) ) {
		$wpdb->insert( $wpdb->posts, array( "ID" => $id, "post_type" => "attachment", "post_status" => "inherit", "post_mime_type" => "image/webp", "post_title" => (string) $id, "post_date" => "2026-01-01 00:00:00", "post_name" => "picture-" . $id, "post_content" => "", "post_excerpt" => "", "to_ping" => "", "pinged" => "", "post_content_filtered" => "" ) );
	}
	update_post_meta( $id, "_wp_attached_file", $picture["meta"]["file"] );
	update_post_meta( $id, "_wp_attachment_metadata", $picture["meta"] );
	update_post_meta( $id, "_wp_attachment_image_alt", $picture["alt"] );
}
foreach ( $seed["items"] as $item ) {
	$post = array( "post_type" => $item["type"], "post_status" => "publish", "post_name" => $item["slug"], "post_title" => html_entity_decode( $item["title"] ), "post_date" => $item["date"], "post_excerpt" => html_entity_decode( $item["excerpt"] ) );
	$post += get_post( $item["id"] ) ? array( "ID" => $item["id"] ) : array( "import_id" => $item["id"] );
	$id = wp_insert_post( wp_slash( $post ), true );
	if ( is_wp_error( $id ) ) { echo $id->get_error_message(); continue; }
	set_post_thumbnail( $id, $item["image"] );
	if ( $item["kind"] ) {
		if ( ! term_exists( $item["kind"][0], "gallery_type" ) ) { wp_insert_term( $item["kind"][1], "gallery_type", array( "slug" => $item["kind"][0] ) ); }
		wp_set_object_terms( $id, $item["kind"][0], "gallery_type" );
	}
}
wp_delete_post( 1, true );
flush_rewrite_rules();
echo wp_count_posts( "gallery" )->publish, " activities\n";
'''], check=True)
