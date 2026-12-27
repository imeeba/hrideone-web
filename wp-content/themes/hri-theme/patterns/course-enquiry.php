<?php
/**
 * Title: หลักสูตร In-House — กล่องฟอร์มปรึกษาเรา
 * Slug: hri/course-enquiry
 * Categories: hri
 * Inserter: no
 * Description: The enquiry dialog of an In-House course page: heading, the course's name and the lead form. Opened by every button with the class "crs-ask". Used by the template "page-course-inhouse".
 *
 * @package hri-theme
 */

?>
<!-- wp:group {"className":"crs-dialog","layout":{"type":"default"}} -->
<div class="wp-block-group crs-dialog"><!-- wp:group {"className":"crs-dialog__box","layout":{"type":"default"}} -->
<div class="wp-block-group crs-dialog__box"><!-- wp:heading -->
<h2 class="wp-block-heading">ปรึกษาเรา</h2>
<!-- /wp:heading -->

<!-- wp:post-title {"level":0,"className":"crs-dialog__course"} /-->

<!-- wp:hri/lead-form {"plain":true,"interest":"inhouse","submitLabel":"ส่งข้อความ","fields":[{"k":"name","l":"ชื่อ - นามสกุล","w":100,"r":true,"p":"ชื่อและนามสกุล"},{"k":"company","l":"บริษัท","w":50,"r":true,"p":"ชื่อบริษัท"},{"k":"position","l":"ตำแหน่ง","w":50,"r":true,"p":"ตำแหน่งงาน"},{"k":"phone","l":"เบอร์โทรศัพท์","w":50,"r":true,"p":"เช่น 081-234-5678"},{"k":"email","l":"อีเมล","w":50,"r":true,"p":"name@company.com"},{"k":"message","l":"หลักสูตรที่ต้องการ หรือ Requirement เบื้องต้น","w":100,"r":true,"t":"text"}]} /--></div>
<!-- /wp:group --></div>
<!-- /wp:group -->
