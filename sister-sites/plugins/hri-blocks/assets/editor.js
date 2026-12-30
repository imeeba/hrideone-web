/**
 * Editing views of the blocks. Plain JavaScript (no build step); the front end is rendered in PHP
 * (blocks/<name>/render.php).
 */
( ( wp ) => {
	const { createElement: el, Fragment, useState } = wp.element;
	const { registerBlockType } = wp.blocks;
	const { InnerBlocks, InspectorControls, RichText, useBlockProps, useInnerBlocksProps } = wp.blockEditor;
	const { Button, PanelBody, TextControl, ToggleControl } = wp.components;
	const { __ } = wp.i18n;

	const saveInner = () => el( InnerBlocks.Content );
	const field = ( Control, attributes, setAttributes ) => ( name, label, extra = {} ) =>
		el( Control, {
			label,
			value: attributes[ name ],
			onChange: ( value ) => setAttributes( { [ name ]: value } ),
			__nextHasNoMarginBottom: true,
			__next40pxDefaultSize: true,
			...extra,
		} );

	/* ---------- Drawing ---------- */
	// A drawing is shown as it will look; scripts and event handlers never reach the page (PHP cleans the output too).
	const cleanSvg = ( code ) => {
		const doc = new DOMParser().parseFromString( code || '', 'image/svg+xml' );
		const root = doc.documentElement;
		if ( ! root || 'svg' !== root.nodeName.toLowerCase() || doc.querySelector( 'parsererror' ) ) {
			return '';
		}
		root.querySelectorAll( 'script, foreignObject, iframe, image' ).forEach( ( node ) => node.remove() );
		[ root, ...root.querySelectorAll( '*' ) ].forEach( ( node ) =>
			[ ...node.attributes ].forEach( ( attr ) => /^on/i.test( attr.name ) && node.removeAttribute( attr.name ) )
		);
		return new XMLSerializer().serializeToString( root );
	};
	registerBlockType( 'hri/svg', {
		edit: ( { attributes, setAttributes, isSelected } ) => {
			const [ open, setOpen ] = useState( false );
			const [ draft, setDraft ] = useState( attributes.code );
			const [ error, setError ] = useState( '' );
			const apply = ( code ) => {
				const clean = cleanSvg( code );
				if ( ! clean ) {
					setError( __( 'โค้ดนี้ไม่ใช่ SVG ที่ถูกต้อง จึงยังไม่เปลี่ยนภาพ', 'hri-blocks' ) );
					return;
				}
				setError( '' );
				setAttributes( { code: clean } );
				setOpen( false );
			};
			const preview = cleanSvg( attributes.code );
			return el(
				Fragment,
				null,
				el(
					wp.blockEditor.BlockControls,
					{ group: 'block' },
					el( wp.components.ToolbarButton, { onClick: () => { setDraft( attributes.code ); setOpen( true ); } }, __( 'แก้โค้ด SVG', 'hri-blocks' ) ),
					el( wp.components.FormFileUpload, {
						accept: '.svg,image/svg+xml',
						onChange: ( event ) => {
							const file = event.target.files[ 0 ];
							if ( file ) {
								file.text().then( apply );
							}
						},
						render: ( { openFileDialog } ) => el( wp.components.ToolbarButton, { onClick: openFileDialog }, __( 'อัปโหลดไฟล์ .svg', 'hri-blocks' ) ),
					} )
				),
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'ภาพ SVG', 'hri-blocks' ) },
						field( TextControl, attributes, setAttributes )( 'label', __( 'คำอธิบายภาพสำหรับผู้ใช้โปรแกรมอ่านหน้าจอ (เว้นว่างได้ถ้าเป็นภาพตกแต่ง)', 'hri-blocks' ) )
					)
				),
				el(
					'div',
					useBlockProps( { className: 'hri-svg-edit' } ),
					preview
						? el( 'div', { dangerouslySetInnerHTML: { __html: preview } } )
						: el( 'p', null, __( 'ยังไม่มีภาพ กด "แก้โค้ด SVG" หรือ "อัปโหลดไฟล์ .svg" ที่แถบเครื่องมือ', 'hri-blocks' ) ),
					error && isSelected && el( 'p', { role: 'alert' }, error )
				),
				open &&
					el(
						wp.components.Modal,
						{ title: __( 'โค้ด SVG ของภาพนี้', 'hri-blocks' ), onRequestClose: () => setOpen( false ), size: 'large' },
						el( wp.components.TextareaControl, {
							label: __( 'วางโค้ดที่ขึ้นต้นด้วย <svg แทนของเดิมทั้งหมด', 'hri-blocks' ),
							value: draft,
							onChange: setDraft,
							rows: 18,
							__nextHasNoMarginBottom: true,
						} ),
						error && el( 'p', { role: 'alert' }, error ),
						el( Button, { variant: 'primary', onClick: () => apply( draft ), style: { marginTop: '16px' } }, __( 'ใช้โค้ดนี้', 'hri-blocks' ) )
					)
			);
		},
		save: () => null,
	} );


	/* ---------- Flip card ---------- */
	registerBlockType( 'hri/flip', {
		edit() {
			const face = ( title, text ) => [ [ 'hri/svg', {} ], [ 'core/heading', { level: 3, placeholder: title } ], [ 'core/paragraph', { placeholder: text } ] ];
			const inner = useInnerBlocksProps( useBlockProps( { className: 'dk-flip is-editing' } ), {
				templateLock: 'insert', // Not 'all': that would replace the texts of existing cards with the template.
				template: [ ...face( __( 'ปัญหา', 'hri-blocks' ), __( 'อธิบายปัญหา', 'hri-blocks' ) ), ...face( __( 'ทางออก (ด้านหลัง)', 'hri-blocks' ), __( 'อธิบายทางออก', 'hri-blocks' ) ) ],
			} );
			return el( 'div', inner );
		},
		save: saveInner,
	} );

	/* ---------- Option ---------- */
	registerBlockType( 'hri/option', {
		edit( { attributes, setAttributes } ) {
			const inner = useInnerBlocksProps( useBlockProps( { className: 'dk-option is-editing' } ), {
				template: [ [ 'core/heading', { level: 3 } ], [ 'core/paragraph', {} ] ],
			} );
			return el(
				Fragment,
				null,
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'รายการเลือก', 'hri-blocks' ) },
						el( ToggleControl, { label: __( 'ซ่อนบล็อกสุดท้ายจนกว่าจะถูกเลือก', 'hri-blocks' ), checked: attributes.fold, onChange: ( fold ) => setAttributes( { fold } ), __nextHasNoMarginBottom: true } )
					)
				),
				el( 'div', inner )
			);
		},
		save: saveInner,
	} );

	/* ---------- Switch ---------- */
	registerBlockType( 'hri/switch', {
		edit( { attributes, setAttributes } ) {
			const change = ( place, value ) => setAttributes( { labels: attributes.labels.map( ( label, i ) => ( i === place ? value.replace( /<[^>]*>/g, '' ) : label ) ) } );
			const arrows = 'arrows' === attributes.kind;
			return el(
				'div',
				useBlockProps( { className: arrows ? 'dk-arrows' : 'dk-switch' } ),
				attributes.labels.map( ( label, i ) =>
					arrows
						? el( 'button', { key: i, type: 'button', 'aria-label': label } )
						: el( RichText, { key: i, tagName: 'span', className: 'dk-switch__label', value: label, allowedFormats: [], disableLineBreaks: true, onChange: ( value ) => change( i, value ) } )
				)
			);
		},
		save: () => null,
	} );

	/* ---------- Moving drawing ---------- */
	registerBlockType( 'hri/canvas', {
		edit( { attributes, setAttributes } ) {
			return el(
				Fragment,
				null,
				el( InspectorControls, null, el( PanelBody, { title: __( 'ภาพเคลื่อนไหว', 'hri-blocks' ) }, field( TextControl, attributes, setAttributes )( 'label', __( 'คำอธิบายภาพสำหรับผู้ใช้โปรแกรมอ่านหน้าจอ', 'hri-blocks' ) ) ) ),
				el( 'div', useBlockProps( { className: 'dk-canvas is-editing' } ), el( 'span', null, __( 'ภาพเคลื่อนไหวแสดงบนหน้าเว็บ', 'hri-blocks' ) ) )
			);
		},
		save: () => null,
	} );

	/* ---------- Blocks set in the side panel: menu button, video, calendar, years, page in a frame ---------- */
	const simple = ( name, title, labels, view ) =>
		registerBlockType( name, {
			edit( { attributes, setAttributes } ) {
				const text = field( TextControl, attributes, setAttributes );
				return el(
					Fragment,
					null,
					el( InspectorControls, null, el( PanelBody, { title }, Object.entries( labels ).map( ( [ key, label ] ) => el( Fragment, { key }, text( key, label, 'day' === key ? { type: 'number', min: 0, max: 6, onChange: ( day ) => setAttributes( { day: Number( day ) } ) } : /^(from|to)$/.test( key ) ? { type: 'date' } : {} ) ) ) ) ),
					view( attributes, useBlockProps )
				);
			},
			save: () => null,
		} );
	const note = ( text ) => el( 'span', null, text );
	// Shown as on the page; presses only select the block.
	const served = ( name ) => ( attributes, props ) => el( 'div', props(), el( 'div', { style: { pointerEvents: 'none' } }, el( wp.serverSideRender, { block: name, attributes } ) ) );

	simple( 'hri/toggle', __( 'ปุ่มเปิดเมนู', 'hri-blocks' ), { label: __( 'ชื่อปุ่มสำหรับผู้ใช้โปรแกรมอ่านหน้าจอ', 'hri-blocks' ) }, ( attributes, props ) => el( 'button', { ...props( { className: 'dk-toggle' } ), type: 'button', 'aria-label': attributes.label } ) );
	simple( 'hri/video', __( 'วิดีโอ', 'hri-blocks' ), { url: __( 'ลิงก์ YouTube', 'hri-blocks' ), label: __( 'ชื่อวิดีโอ', 'hri-blocks' ) }, ( { url }, props ) => {
		const id = ( ( url || '' ).match( /(?:youtu\.be\/|[?&]v=|\/embed\/|\/shorts\/)([\w-]{11})/ ) || [] )[ 1 ];
		return el( 'div', props( { className: 'dk-video' } ), id ? el( 'span', null, el( 'img', { src: `https://i.ytimg.com/vi/${ id }/hqdefault.jpg`, alt: '' } ) ) : note( __( 'ใส่ลิงก์ YouTube ที่แถบด้านขวา', 'hri-blocks' ) ) );
	} );
	simple( 'hri/calendar', __( 'วันเรียน', 'hri-blocks' ), { from: __( 'วันแรก', 'hri-blocks' ), to: __( 'วันสุดท้าย', 'hri-blocks' ), day: __( 'วันในสัปดาห์ (0 อาทิตย์ 1 จันทร์ 2 อังคาร … 6 เสาร์)', 'hri-blocks' ) }, served( 'hri/calendar' ) );
	simple( 'hri/years', __( 'ปีกิจกรรม', 'hri-blocks' ), { label: __( 'ชื่อกลุ่มปุ่ม', 'hri-blocks' ) }, served( 'hri/years' ) );
	simple( 'hri/frame', __( 'หน้าเว็บอื่น', 'hri-blocks' ), { url: __( 'ลิงก์ (https://)', 'hri-blocks' ), label: __( 'คำอธิบาย', 'hri-blocks' ) }, ( { url, label }, props ) => el( 'div', props( { className: 'dk-frame is-editing' } ), note( `${ label } ${ url }` ) ) );

	/* ---------- Form ---------- */
	registerBlockType( 'hri/form', {
		edit( { attributes, setAttributes } ) {
			const text = field( TextControl, attributes, setAttributes );
			const change = ( place, more ) => setAttributes( { fields: attributes.fields.map( ( item, i ) => ( i === place ? { ...item, ...more } : item ) ) } );
			return el(
				Fragment,
				null,
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'ส่งไปที่ไหน', 'hri-blocks' ) },
						text( 'to', __( 'อีเมลผู้รับ (คั่นด้วยจุลภาค)', 'hri-blocks' ) ),
						text( 'name', __( 'ชื่อฟอร์มในหัวเรื่องอีเมล', 'hri-blocks' ) ),
						text( 'done', __( 'ข้อความเมื่อส่งสำเร็จ', 'hri-blocks' ) ),
						text( 'next', __( 'ไปหน้านี้หลังส่ง เช่น /thankyou/ (เว้นว่างได้)', 'hri-blocks' ) )
					),
					el(
						PanelBody,
						{ title: __( 'ช่องกรอก', 'hri-blocks' ) },
						attributes.fields.map( ( item, i ) =>
							el(
								Fragment,
								{ key: item.key },
								el( TextControl, { label: __( 'ชื่อช่อง', 'hri-blocks' ), value: item.label, onChange: ( label ) => change( i, { label } ), __nextHasNoMarginBottom: true, __next40pxDefaultSize: true } ),
								item.options && el( TextControl, { label: __( 'ตัวเลือก (คั่นด้วยจุลภาค)', 'hri-blocks' ), value: item.options.join( ', ' ), onChange: ( value ) => change( i, { options: value.split( ',' ).map( ( v ) => v.trim() ) } ), __nextHasNoMarginBottom: true, __next40pxDefaultSize: true } ),
								! item.options && el( ToggleControl, { label: __( 'จำเป็นต้องกรอก', 'hri-blocks' ), checked: !! item.required, onChange: ( required ) => change( i, { required } ), __nextHasNoMarginBottom: true } )
							)
						)
					)
				),
				el(
					'div',
					useBlockProps( { className: 'dk-form is-editing' } ),
					attributes.fields.map( ( item ) =>
						item.options
							? el( 'div', { key: item.key, className: 'dk-form__field is-wide' }, el( 'span', { className: 'dk-form__label' }, item.label ), el( 'div', { className: 'dk-form__choices' }, item.options.map( ( option ) => el( 'span', { key: option }, el( 'label', null, option ) ) ) ) )
							: el( 'div', { key: item.key, className: 'dk-form__field' + ( item.wide ? ' is-wide' : '' ) }, el( 'label', null, item.label ), el( 'input', { type: 'text', disabled: true } ) )
					),
					el( 'div', { className: 'dk-form__send wp-block-button' }, el( RichText, { tagName: 'span', className: 'wp-block-button__link', value: attributes.button, allowedFormats: [], disableLineBreaks: true, onChange: ( button ) => setAttributes( { button } ) } ) )
				)
			);
		},
		save: () => null,
	} );
} )( window.wp );
