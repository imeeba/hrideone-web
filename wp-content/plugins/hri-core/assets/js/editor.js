/**
 * Editing views of the course-page blocks. Plain JavaScript (no build step); the front end is rendered
 * in PHP (blocks/<name>/render.php). Data from PHP: window.hriEditor (inc/course-sections.php).
 */
( ( wp ) => {
	const { createElement: el, Fragment, useState } = wp.element;
	const { registerBlockType, registerBlockBindingsSource } = wp.blocks;
	const { InnerBlocks, InspectorControls, MediaUpload, MediaUploadCheck, RichText, useBlockProps, useInnerBlocksProps } = wp.blockEditor;
	const { Button, DatePicker, Dropdown, PanelBody, SelectControl, TextControl, ToggleControl } = wp.components;
	const { useSelect } = wp.data;
	const { __, sprintf } = wp.i18n;

	const data = window.hriEditor || { art: [], team: '' };
	const saveInner = () => el( InnerBlocks.Content );
	const svg = ( markup, className ) => el( 'div', { className, dangerouslySetInnerHTML: { __html: markup } } );
	const field = ( Control, attributes, setAttributes ) => ( name, label, extra = {} ) =>
		el( Control, {
			label,
			value: attributes[ name ],
			onChange: ( value ) => setAttributes( { [ name ]: value } ),
			__nextHasNoMarginBottom: true,
			__next40pxDefaultSize: true,
			...extra,
		} );
	// Text typed straight on the page; saved as plain text.
	const inlineText = ( attributes, setAttributes ) => ( name, tagName, className, placeholder ) =>
		el( RichText, {
			tagName,
			className,
			placeholder,
			value: attributes[ name ],
			allowedFormats: [],
			disableLineBreaks: true,
			onChange: ( value ) => setAttributes( { [ name ]: value.replace( /<[^>]*>/g, '' ).replace( /&amp;/g, '&' ) } ),
		} );
	const imagePicker = ( attributes, setAttributes ) =>
		el(
			MediaUploadCheck,
			null,
			el( MediaUpload, {
				allowedTypes: [ 'image' ],
				value: attributes.mediaId,
				onSelect: ( media ) => setAttributes( { mediaId: media.id, mediaUrl: media.sizes?.medium_large?.url || media.sizes?.large?.url || media.url } ),
				render: ( { open } ) =>
					el(
						'div',
						{ style: { marginBottom: '16px' } },
						attributes.mediaUrl && el( 'img', { src: attributes.mediaUrl, alt: '', style: { display: 'block', marginBottom: '8px', maxHeight: '160px' } } ),
						el( Button, { variant: 'secondary', onClick: open }, attributes.mediaUrl ? __( 'เปลี่ยนรูป', 'hri-core' ) : __( 'เลือกรูป', 'hri-core' ) ),
						attributes.mediaUrl && el( Button, { variant: 'link', isDestructive: true, style: { marginInlineStart: '12px' }, onClick: () => setAttributes( { mediaId: 0, mediaUrl: '' } ) }, __( 'ลบรูป', 'hri-core' ) )
					),
			} )
		);

	/* ---------- Tabs ---------- */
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
					setError( __( 'โค้ดนี้ไม่ใช่ SVG ที่ถูกต้อง จึงยังไม่เปลี่ยนภาพ', 'hri-core' ) );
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
					el( wp.components.ToolbarButton, { onClick: () => { setDraft( attributes.code ); setOpen( true ); } }, __( 'แก้โค้ด SVG', 'hri-core' ) ),
					el( wp.components.FormFileUpload, {
						accept: '.svg,image/svg+xml',
						onChange: ( event ) => {
							const file = event.target.files[ 0 ];
							if ( file ) {
								file.text().then( apply );
							}
						},
						render: ( { openFileDialog } ) => el( wp.components.ToolbarButton, { onClick: openFileDialog }, __( 'อัปโหลดไฟล์ .svg', 'hri-core' ) ),
					} )
				),
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'ภาพ SVG', 'hri-core' ) },
						field( TextControl, attributes, setAttributes )( 'label', __( 'คำอธิบายภาพสำหรับผู้ใช้โปรแกรมอ่านหน้าจอ (เว้นว่างได้ถ้าเป็นภาพตกแต่ง)', 'hri-core' ) )
					)
				),
				el(
					'div',
					useBlockProps( { className: 'hri-svg-edit' } ),
					preview
						? el( 'div', { dangerouslySetInnerHTML: { __html: preview } } )
						: el( 'p', null, __( 'ยังไม่มีภาพ กด "แก้โค้ด SVG" หรือ "อัปโหลดไฟล์ .svg" ที่แถบเครื่องมือ', 'hri-core' ) ),
					error && isSelected && el( 'p', { role: 'alert' }, error )
				),
				open &&
					el(
						wp.components.Modal,
						{ title: __( 'โค้ด SVG ของภาพนี้', 'hri-core' ), onRequestClose: () => setOpen( false ), size: 'large' },
						el( wp.components.TextareaControl, {
							label: __( 'วางโค้ดที่ขึ้นต้นด้วย <svg แทนของเดิมทั้งหมด', 'hri-core' ),
							value: draft,
							onChange: setDraft,
							rows: 18,
							__nextHasNoMarginBottom: true,
						} ),
						error && el( 'p', { role: 'alert' }, error ),
						el( Button, { variant: 'primary', onClick: () => apply( draft ), style: { marginTop: '16px' } }, __( 'ใช้โค้ดนี้', 'hri-core' ) )
					)
			);
		},
		save: () => null,
	} );

	registerBlockType( 'hri/tabs', {
		edit( { attributes, setAttributes } ) {
			const props = useBlockProps( { className: `hri-tabs is-editing is-${ attributes.layout }` } );
			const inner = useInnerBlocksProps( props, { template: [ [ 'hri/tab', {} ], [ 'hri/tab', {} ] ] } );
			return el(
				Fragment,
				null,
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'รูปแบบแท็บ', 'hri-core' ) },
						field( SelectControl, attributes, setAttributes )( 'layout', __( 'รูปแบบ', 'hri-core' ), {
							options: [
								{ value: 'journey', label: __( 'เส้นทางการเรียน (ตัวอักษรใหญ่)', 'hri-core' ) },
								{ value: 'quadrant', label: __( 'ตาราง 4 ช่อง', 'hri-core' ) },
								{ value: 'people', label: __( 'วิทยากร (รูปคน)', 'hri-core' ) },
							],
						} ),
						'quadrant' === attributes.layout && field( TextControl, attributes, setAttributes )( 'hub', __( 'ข้อความในวงกลมกลาง', 'hri-core' ) )
					)
				),
				el( 'div', inner )
			);
		},
		save: saveInner,
	} );

	registerBlockType( 'hri/tab', {
		edit( { attributes, setAttributes, context } ) {
			const layout = context[ 'hri/tabsLayout' ] || 'journey';
			const text = inlineText( attributes, setAttributes );
			const control = field( TextControl, attributes, setAttributes );
			const art = data.art.find( ( item ) => item.name === attributes.art );
			const inner = useInnerBlocksProps( { className: 'hri-tabs__text' }, { template: [ [ 'core/paragraph', {} ] ] } );
			const picture = art
				? svg( art.svg, 'hri-tabs__art' )
				: attributes.mediaUrl && el( 'div', { className: 'people' === layout ? 'hri-tabs__photo' : 'hri-tabs__art' }, el( 'img', { src: attributes.mediaUrl, alt: '' } ) );
			return el(
				'div',
				useBlockProps( { className: 'hri-tabs__edit' } ),
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'แท็บนี้', 'hri-core' ) },
						'journey' === layout &&
							field( SelectControl, attributes, setAttributes )( 'art', __( 'ภาพเคลื่อนไหว', 'hri-core' ), {
								options: [ { value: '', label: __( 'ไม่ใช้ (ใช้รูปด้านล่างแทน)', 'hri-core' ) }, ...data.art.map( ( item ) => ( { value: item.name, label: item.label } ) ) ],
							} ),
						'quadrant' !== layout && imagePicker( attributes, setAttributes ),
						control( 'title', __( 'หัวข้อในเนื้อหา (ถ้าต่างจากชื่อบนปุ่ม)', 'hri-core' ) ),
						control( 'slug', __( 'ชื่อลิงก์ภาษาอังกฤษ เช่น day-1', 'hri-core' ), { help: __( 'ใส่ #ชื่อนี้ ในลิงก์อื่นของหน้า เพื่อเปิดแท็บนี้', 'hri-core' ) } )
					)
				),
				'quadrant' !== layout && picture,
				el(
					'div',
					{ className: 'hri-tabs__fields' },
					'journey' === layout &&
						el(
							'div',
							{ className: 'hri-tabs__line' },
							text( 'kicker', 'span', 'hri-tabs__kicker', 'DAY 1' ),
							text( 'mark', 'span', 'hri-tabs__kicker', __( 'ตัวอักษร', 'hri-core' ) )
						),
					text( 'label', 'h3', 'hri-tabs__title', __( 'ชื่อบนปุ่ม', 'hri-core' ) ),
					'people' === layout && text( 'role', 'p', 'hri-tabs__role', __( 'ตำแหน่ง', 'hri-core' ) ),
					el( 'div', inner )
				)
			);
		},
		save: saveInner,
	} );

	/* ---------- Problem card (In-House course page) ---------- */
	registerBlockType( 'hri/problem-card', {
		edit( { attributes, setAttributes } ) {
			const text = field( TextControl, attributes, setAttributes );
			const inner = useInnerBlocksProps( useBlockProps( { className: 'crs-card is-editing' } ), {
				templateLock: 'insert', // Not 'all': that would replace the texts of existing cards with the template.
				template: [
					[ 'core/image', { sizeSlug: 'large' } ],
					[ 'core/heading', { level: 3, placeholder: __( 'ชื่อปัญหา', 'hri-core' ) } ],
					[ 'core/paragraph', { placeholder: __( 'อธิบายปัญหา', 'hri-core' ) } ],
					[ 'core/heading', { level: 3, placeholder: __( 'ชื่อผลลัพธ์ (ด้านหลัง)', 'hri-core' ) } ],
					[ 'core/paragraph', { placeholder: __( 'อธิบายผลลัพธ์ (ด้านหลัง)', 'hri-core' ) } ],
				],
			} );
			return el(
				Fragment,
				null,
				el(
					InspectorControls,
					null,
					el( PanelBody, { title: __( 'ป้ายบนการ์ด', 'hri-core' ) }, text( 'frontLabel', __( 'ป้ายด้านหน้า', 'hri-core' ) ), text( 'backLabel', __( 'ป้ายด้านหลัง เช่น Business Outcomes · 01', 'hri-core' ) ) )
				),
				el( 'div', inner )
			);
		},
		save: saveInner,
	} );

	/* ---------- Step (numbered sequence) ---------- */
	registerBlockType( 'hri/step', {
		edit( { attributes, setAttributes } ) {
			const tone = /^#[0-9a-f]{3,8}$/i.test( attributes.tone || '' ) ? attributes.tone : '';
			const inner = useInnerBlocksProps( useBlockProps( { className: 'hri-step', style: tone ? { '--tone': tone } : undefined } ), {
				template: [
					[ 'core/heading', { level: 4, placeholder: __( 'ชื่อขั้นตอน', 'hri-core' ) } ],
					[ 'core/paragraph', { placeholder: __( 'คำอธิบาย', 'hri-core' ) } ],
				],
			} );
			return el(
				Fragment,
				null,
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'สีประจำรายการ', 'hri-core' ), initialOpen: false },
						el( TextControl, { label: __( 'รหัสสี เช่น #13b4bc (เว้นว่างได้)', 'hri-core' ), value: attributes.tone || '', onChange: ( value ) => setAttributes( { tone: value.trim() } ), __nextHasNoMarginBottom: true, __next40pxDefaultSize: true } )
					)
				),
				el( 'div', inner )
			);
		},
		save: saveInner,
	} );

	/* ---------- Flip card ---------- */
	registerBlockType( 'hri/flip-card', {
		edit( { attributes, setAttributes } ) {
			const props = useBlockProps( { className: 'hri-flip is-editing' } );
			const inner = useInnerBlocksProps(
				{ className: 'hri-flip__inner' },
				{
					templateLock: 'insert', // Not 'all': that would replace the texts of existing cards with the template.
					template: [
						[
							'core/cover',
							{ className: 'is-style-flip-front', dimRatio: 0, templateLock: false },
							[
								[ 'core/heading', { level: 3, placeholder: __( 'ปัญหา', 'hri-core' ) } ],
								[ 'core/paragraph', { placeholder: __( 'อธิบายปัญหา', 'hri-core' ) } ],
							],
						],
						[ 'core/group', { templateLock: false }, [ [ 'core/paragraph', { placeholder: __( 'ทางออก', 'hri-core' ) } ] ] ],
					],
				}
			);
			return el(
				'div',
				props,
				el( InspectorControls, null, el( PanelBody, { title: __( 'การ์ด', 'hri-core' ) }, field( TextControl, attributes, setAttributes )( 'buttonLabel', __( 'ข้อความปุ่มพลิก', 'hri-core' ) ) ) ),
				el( 'div', inner )
			);
		},
		save: saveInner,
	} );

	/* ---------- Comparison ---------- */
	registerBlockType( 'hri/compare', {
		edit( { attributes, setAttributes } ) {
			const [ second, setSecond ] = useState( false );
			const control = field( TextControl, attributes, setAttributes );
			const inner = useInnerBlocksProps( {}, { template: [ [ 'core/heading', {} ], [ 'core/paragraph', {} ] ] } );
			const option = ( label, isSecond ) =>
				el( 'button', { type: 'button', className: 'hri-compare__option', 'aria-pressed': second === isSecond, onClick: () => setSecond( isSecond ) }, label );
			return el(
				'div',
				useBlockProps( { className: `hri-compare${ second ? ' is-second' : '' }` } ),
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'สองแบบที่เปรียบเทียบ', 'hri-core' ) },
						control( 'labelA', __( 'ชื่อแบบที่ 1', 'hri-core' ) ),
						control( 'captionA', __( 'คำใต้ภาพแบบที่ 1', 'hri-core' ) ),
						control( 'labelB', __( 'ชื่อแบบที่ 2', 'hri-core' ) ),
						control( 'captionB', __( 'คำใต้ภาพแบบที่ 2', 'hri-core' ) )
					)
				),
				el( 'div', { className: 'hri-compare__text' }, el( 'div', inner ), el( 'div', { className: 'hri-compare__switch' }, option( attributes.labelA, false ), option( attributes.labelB, true ) ) ),
				el(
					'div',
					{ className: 'hri-compare__art' },
					el( 'p', { className: 'hri-compare__title' }, second ? attributes.labelB : attributes.labelA ),
					svg( data.team, 'hri-compare__svg' ),
					el( 'p', { className: 'hri-compare__caption' }, second ? attributes.captionB : attributes.captionA )
				)
			);
		},
		save: saveInner,
	} );

	/* ---------- Course menu ---------- */
	const anchorOf = ( block ) => block.attributes.anchor || '';
	registerBlockType( 'hri/course-nav', {
		edit( { attributes, setAttributes } ) {
			const { items, title } = useSelect(
				( select ) => ( {
					items: select( 'core/block-editor' )
						.getBlocks()
						.filter( ( block ) => anchorOf( block ) && block.attributes.metadata?.name )
						.map( ( block ) => block.attributes.metadata.name )
						.join( '|' ),
					title: select( 'core/editor' )?.getEditedPostAttribute( 'title' ) || '',
				} ),
				[]
			);
			const control = field( TextControl, attributes, setAttributes );
			return el(
				'div',
				useBlockProps( { className: 'hri-coursenav' } ),
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'เมนูหลักสูตร', 'hri-core' ) },
						control( 'title', __( 'ชื่อหลักสูตร (เว้นว่าง = ชื่อหน้า)', 'hri-core' ) ),
						control( 'buttonLabel', __( 'ข้อความปุ่ม', 'hri-core' ) ),
						el( 'p', null, __( 'รายการเมนูมาจากส่วนของหน้าที่ตั้งชื่อไว้และมี HTML anchor (แผงขวา > Advanced)', 'hri-core' ) )
					)
				),
				el(
					'div',
					{ className: 'hri-coursenav__inner' },
					el( 'span', { className: 'hri-coursenav__title' }, attributes.title || title ),
					...items.split( '|' ).filter( Boolean ).map( ( name ) => el( 'span', { key: name, className: 'hri-coursenav__link' }, name ) ),
					el( 'span', { className: 'wp-element-button hri-button-tone hri-coursenav__button' }, attributes.buttonLabel )
				)
			);
		},
		save: () => null,
	} );

	/* ---------- Class dates and price ---------- */
	const MONTHS = [ 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.' ];
	const thaiDate = ( date ) => {
		const [ y, m, d ] = date.split( '-' ).map( Number );
		return `${ d } ${ MONTHS[ m - 1 ] } ${ y + 543 }`;
	};
	const today = () => wp.date.date( 'Y-m-d' );
	const lastDay = ( run ) => ( run.days || [] )[ ( run.days || [] ).length - 1 ] || '9999';
	const firstDay = ( run ) => ( run.days || [] )[ 0 ] || '9999';
	const nextRun = ( runs ) => [ ...( runs || [] ) ].sort( ( a, b ) => ( firstDay( a ) < firstDay( b ) ? -1 : 1 ) ).find( ( run ) => lastDay( run ) >= today() );
	const currentPrice = ( course ) => {
		const early = course.price && ( ! course.earlyUntil || today() < course.earlyUntil );
		return early || ! course.priceNormal ? { amount: course.price, early: early && course.priceNormal > course.price } : { amount: course.priceNormal, early: false };
	};

	const datePopover = ( label, content ) =>
		el( Dropdown, {
			popoverProps: { placement: 'bottom-start' },
			renderToggle: ( { isOpen, onToggle } ) => el( Button, { variant: 'secondary', onClick: onToggle, 'aria-expanded': isOpen }, label ),
			renderContent: () => el( 'div', { style: { padding: '8px' } }, content ),
		} );

	const runCard = ( run, index, change, remove ) => {
		const days = run.days || [];
		const more = run.more || [];
		const update = ( values ) => change( { ...run, ...values } );
		const setMore = ( index, values ) => update( { more: more.map( ( item, i ) => ( i === index ? { ...item, ...values } : item ) ) } );
		const toggle = ( value ) => {
			const day = value.slice( 0, 10 );
			update( { days: ( days.includes( day ) ? days.filter( ( item ) => item !== day ) : [ ...days, day ] ).sort() } );
		};
		const control = ( name, label, extra ) =>
			el( TextControl, { label, value: run[ name ] || '', onChange: ( value ) => update( { [ name ]: value } ), __nextHasNoMarginBottom: true, __next40pxDefaultSize: true, ...extra } );
		return el(
			'div',
			{ key: index, className: `hri-runs-edit__run${ lastDay( run ) < today() ? ' is-past' : '' }` },
			el(
				'div',
				{ className: 'hri-runs-edit__row' },
				control( 'batch', __( 'รุ่นที่', 'hri-core' ), { style: { width: '80px' } } ),
				control( 'time', __( 'เวลา', 'hri-core' ), { placeholder: '09:00-12:00' } ),
				control( 'venue', __( 'สถานที่', 'hri-core' ) )
			),
			el(
				'div',
				{ className: 'hri-runs-edit__days' },
				...days.map( ( day ) => el( Button, { key: day, variant: 'tertiary', size: 'small', label: sprintf( /* translators: %s: date */ __( 'ลบวันที่ %s', 'hri-core' ), thaiDate( day ) ), onClick: () => toggle( day ) }, `${ thaiDate( day ) } ×` ) ),
				datePopover(
					days.length ? __( 'เพิ่ม/ลบวันเรียน', 'hri-core' ) : __( 'เลือกวันเรียน', 'hri-core' ),
					el( DatePicker, { currentDate: days.length ? days[ days.length - 1 ] : undefined, events: days.map( ( day ) => ( { date: new Date( `${ day }T00:00:00` ) } ) ), onChange: toggle } )
				)
			),
			control( 'note', __( 'หมายเหตุ (ถ้ามี)', 'hri-core' ) ),
			el(
				'div',
				{ className: 'hri-runs-edit__row' },
				control( 'name', __( 'ชื่อรุ่น (ถ้าต่างจากชื่อหลักสูตร)', 'hri-core' ) ),
				control( 'label', __( 'ข้อความแทนวันที่ (ถ้ามี)', 'hri-core' ) ),
				! days.length && control( 'month', __( 'ยังไม่ยืนยันวัน: เดือนที่คาดว่าเปิด', 'hri-core' ), { placeholder: '2027-07', style: { width: '160px' } } )
			),
			...more.map( ( item, m ) =>
				el(
					'div',
					{ key: `more-${ m }`, className: 'hri-runs-edit__days' },
					el( TextControl, { label: __( 'กิจกรรมเพิ่ม', 'hri-core' ), placeholder: 'Follow-up', value: item.label || '', onChange: ( label ) => setMore( m, { label } ), __nextHasNoMarginBottom: true, __next40pxDefaultSize: true } ),
					...( item.days || [] ).map( ( day ) => el( Button, { key: day, variant: 'tertiary', size: 'small', label: sprintf( /* translators: %s: date */ __( 'ลบวันที่ %s', 'hri-core' ), thaiDate( day ) ), onClick: () => setMore( m, { days: item.days.filter( ( other ) => other !== day ) } ) }, thaiDate( day ) + ' ×' ) ),
					datePopover(
						__( 'เพิ่ม/ลบวัน', 'hri-core' ),
						el( DatePicker, {
							currentDate: ( item.days || [] ).length ? item.days[ item.days.length - 1 ] : days[ days.length - 1 ],
							events: ( item.days || [] ).map( ( day ) => ( { date: new Date( `${ day }T00:00:00` ) } ) ),
							onChange: ( value ) => {
								const day = value.slice( 0, 10 );
								const list = item.days || [];
								setMore( m, { days: ( list.includes( day ) ? list.filter( ( other ) => other !== day ) : [ ...list, day ] ).sort() } );
							},
						} )
					),
					el( Button, { variant: 'link', isDestructive: true, onClick: () => update( { more: more.filter( ( other, i ) => i !== m ) } ) }, __( 'ลบ', 'hri-core' ) )
				)
			),
			el(
				'div',
				{ className: 'hri-runs-edit__row' },
				el( Button, { variant: 'tertiary', onClick: () => update( { more: [ ...more, { label: '', days: [] } ] } ) }, __( '+ กิจกรรมเพิ่มของรุ่นนี้ (Follow-up, ดูงาน, นำเสนอ)', 'hri-core' ) ),
				el( ToggleControl, { label: __( 'รู้เฉพาะวันแรกและวันสุดท้าย', 'hri-core' ), checked: !! run.span, onChange: ( span ) => update( { span } ), __nextHasNoMarginBottom: true } )
			),
			el(
				'div',
				{ className: 'hri-runs-edit__row' },
				el( ToggleControl, { label: __( 'เต็มแล้ว', 'hri-core' ), checked: !! run.full, onChange: ( full ) => update( { full } ), __nextHasNoMarginBottom: true } ),
				el( Button, { variant: 'link', isDestructive: true, onClick: remove }, __( 'ลบรอบนี้', 'hri-core' ) )
			)
		);
	};

	registerBlockType( 'hri/course-runs', {
		edit( { attributes, setAttributes } ) {
			const runs = attributes.runs || [];
			const text = field( TextControl, attributes, setAttributes );
			const number = ( name, label ) =>
				el( TextControl, { type: 'number', min: 0, label, value: attributes[ name ] || '', onChange: ( value ) => setAttributes( { [ name ]: parseInt( value, 10 ) || 0 } ), __nextHasNoMarginBottom: true, __next40pxDefaultSize: true } );
			const setRun = ( index ) => ( run ) => setAttributes( { runs: runs.map( ( item, i ) => ( i === index ? run : item ) ) } );
			const addRun = () => {
				const last = runs[ runs.length - 1 ] || {};
				const batch = parseInt( last.batch, 10 );
				setAttributes( { runs: [ ...runs, { batch: batch ? String( batch + 1 ) : '', days: [], time: last.time || '', venue: last.venue || '', note: '', full: false } ] } );
			};
			const now = currentPrice( attributes );
			const next = nextRun( runs );
			return el(
				'div',
				useBlockProps( { className: 'hri-runs hri-runs-edit' } ),
				el( 'p', { className: 'hri-runs__label' }, __( 'รอบเรียนและราคา', 'hri-core' ) ),
				el(
					'p',
					null,
					sprintf(
						/* translators: 1: price, 2: next class */
						__( 'ตอนนี้หน้าเว็บแสดง: %1$s บาท · %2$s', 'hri-core' ),
						( now.amount || 0 ).toLocaleString( 'en-US' ),
						next ? sprintf( /* translators: 1: batch, 2: first day */ __( 'รุ่นที่ %1$s เริ่ม %2$s', 'hri-core' ), next.batch || '-', next.days?.length ? thaiDate( next.days[ 0 ] ) : __( 'รอยืนยันวัน', 'hri-core' ) ) : __( 'ไม่มีรอบที่กำลังจะถึง', 'hri-core' )
					)
				),
				el( 'div', { className: 'hri-runs-edit__row' }, number( 'price', __( 'ราคาพิเศษ (บาท)', 'hri-core' ) ), number( 'priceNormal', __( 'ราคาปกติ (บาท)', 'hri-core' ) ) ),
				el(
					'div',
					{ className: 'hri-runs-edit__days' },
					el( 'span', null, attributes.earlyUntil ? sprintf( /* translators: %s: date */ __( 'ราคาพิเศษเมื่อสมัครก่อน %s', 'hri-core' ), thaiDate( attributes.earlyUntil ) ) : __( 'ราคาพิเศษไม่มีวันหมด', 'hri-core' ) ),
					datePopover( __( 'เลือกวัน', 'hri-core' ), el( DatePicker, { currentDate: attributes.earlyUntil || undefined, onChange: ( value ) => setAttributes( { earlyUntil: value.slice( 0, 10 ) } ) } ) ),
					attributes.earlyUntil && el( Button, { variant: 'link', onClick: () => setAttributes( { earlyUntil: '' } ) }, __( 'ล้าง', 'hri-core' ) )
				),
				text( 'applyUrl', __( 'ลิงก์สมัคร (ใช้กับปุ่มสมัครทุกปุ่มในหน้า)', 'hri-core' ), { type: 'url' } ),
				text( 'lineUrl', __( 'ลิงก์ LINE (เว้นว่าง = ใช้ของบริษัท)', 'hri-core' ), { type: 'url' } ),
				...runs.map( ( run, index ) => runCard( run, index, setRun( index ), () => setAttributes( { runs: runs.filter( ( item, i ) => i !== index ) } ) ) ),
				el( Button, { variant: 'primary', onClick: addRun }, __( '+ เพิ่มรอบเรียน', 'hri-core' ) )
			);
		},
		save: () => null,
	} );

	/* ---------- Public schedule: courses without a page on this site keep their dates here ---------- */
	registerBlockType( 'hri/public-schedule', {
		edit( { attributes, setAttributes } ) {
			const extra = attributes.extra || [];
			const setCourse = ( index, values ) => setAttributes( { extra: extra.map( ( item, i ) => ( i === index ? { ...item, ...values } : item ) ) } );
			const text = ( index, name, label, more ) =>
				el( TextControl, { label, value: extra[ index ][ name ] || '', onChange: ( value ) => setCourse( index, { [ name ]: value } ), __nextHasNoMarginBottom: true, __next40pxDefaultSize: true, ...more } );
			return el(
				'div',
				useBlockProps( { className: 'hri-runs hri-runs-edit' } ),
				el( 'p', { className: 'hri-runs__label' }, __( 'ตารางรอบเรียน Public', 'hri-core' ) ),
				el( 'p', null, __( 'หลักสูตรที่มีหน้าในเว็บนี้: แก้วันที่ในบล็อก "รอบเรียนและราคา" ของหน้าหลักสูตรนั้น ตารางและการ์ดในหน้านี้เปลี่ยนตามเอง', 'hri-core' ) ),
				el( 'p', null, __( 'หลักสูตรที่ไม่มีหน้าในเว็บนี้: ใส่ชื่อ (ให้ตรงกับชื่อบนการ์ด) ลิงก์ และวันที่ด้านล่าง', 'hri-core' ) ),
				...extra.map( ( course, index ) => {
					const runs = course.runs || [];
					const last = runs[ runs.length - 1 ] || {};
					const batch = parseInt( last.batch, 10 );
					return el(
						'div',
						{ key: index, className: 'hri-runs-edit__course' },
						el( 'div', { className: 'hri-runs-edit__row' }, text( index, 'title', __( 'ชื่อหลักสูตร', 'hri-core' ) ), text( index, 'link', __( 'ลิงก์', 'hri-core' ), { type: 'url' } ) ),
						...runs.map( ( run, r ) =>
							runCard(
								run,
								r,
								( value ) => setCourse( index, { runs: runs.map( ( item, i ) => ( i === r ? value : item ) ) } ),
								() => setCourse( index, { runs: runs.filter( ( item, i ) => i !== r ) } )
							)
						),
						el(
							'div',
							{ className: 'hri-runs-edit__row' },
							el( Button, { variant: 'secondary', onClick: () => setCourse( index, { runs: [ ...runs, { batch: batch ? String( batch + 1 ) : '', days: [], time: '', venue: '', note: '', full: false } ] } ) }, __( '+ เพิ่มรอบเรียน', 'hri-core' ) ),
							el( Button, { variant: 'link', isDestructive: true, onClick: () => setAttributes( { extra: extra.filter( ( item, i ) => i !== index ) } ) }, __( 'ลบหลักสูตรนี้', 'hri-core' ) )
						)
					);
				} ),
				el( Button, { variant: 'primary', onClick: () => setAttributes( { extra: [ ...extra, { title: '', link: '', runs: [] } ] } ) }, __( '+ เพิ่มหลักสูตรที่ไม่มีหน้าในเว็บนี้', 'hri-core' ) )
			);
		},
		save: () => null,
	} );

	/* ---------- Video ---------- */
	registerBlockType( 'hri/video-card', {
		edit( { attributes, setAttributes } ) {
			const id = ( attributes.url.match( /(?:youtu\.be\/|\/shorts\/|\/embed\/|[?&]v=)([\w-]{11})/ ) || [] )[ 1 ];
			const poster = attributes.mediaUrl || ( id ? `https://i.ytimg.com/vi/${ id }/hq720.jpg` : '' );
			const text = field( TextControl, attributes, setAttributes );
			return el(
				'div',
				useBlockProps( { className: 'hri-video' } ),
				el(
					InspectorControls,
					null,
					el(
						PanelBody,
						{ title: __( 'วิดีโอ', 'hri-core' ) },
						text( 'url', __( 'ลิงก์ YouTube', 'hri-core' ), { type: 'url' } ),
						text( 'label', __( 'ชื่อวิดีโอ (สำหรับโปรแกรมอ่านหน้าจอ)', 'hri-core' ) ),
						imagePicker( attributes, setAttributes )
					)
				),
				poster ? el( 'img', { src: poster, alt: '' } ) : el( 'p', { style: { padding: '24px' } }, __( 'ใส่ลิงก์ YouTube ในแผงด้านขวา', 'hri-core' ) ),
				el( 'span', { className: 'hri-video__play' } )
			);
		},
		save: () => null,
	} );

	/* ---------- Values from the price block, shown in other blocks ---------- */
	const findRuns = ( blocks ) => {
		for ( const block of blocks ) {
			const found = 'hri/course-runs' === block.name ? block : findRuns( block.innerBlocks );
			if ( found ) {
				return found;
			}
		}
		return null;
	};
	registerBlockBindingsSource( {
		name: 'hri/course',
		getValues( { select, bindings } ) {
			const course = findRuns( select( 'core/block-editor' ).getBlocks() )?.attributes;
			const run = course && nextRun( course.runs );
			const price = course && currentPrice( course );
			const values = course
				? {
						batch: run?.batch ? sprintf( /* translators: %s: batch number */ __( 'รุ่นที่ %s', 'hri-core' ), run.batch ) : '',
						price: ( price.amount || 0 ).toLocaleString( 'en-US' ),
						price_label: price.early ? __( 'บาท ราคาพิเศษ', 'hri-core' ) : __( 'บาท', 'hri-core' ),
						dates: run?.days?.length ? `${ thaiDate( firstDay( run ) ) } – ${ thaiDate( lastDay( run ) ) }` : '',
						apply_url: course.applyUrl,
				  }
				: {};
			return Object.fromEntries( Object.entries( bindings ).map( ( [ name, binding ] ) => [ name, values[ binding.args.key ] || '' ] ) );
		},
	} );

	/*
	 * "Keep on one line": a format in the text toolbar. It wraps the chosen words in span.hri-keep, which the
	 * theme never breaks across lines (Thai has no spaces between words, so a line can break mid-phrase).
	 */
	if ( wp.richText && wp.richText.registerFormatType ) {
		const KEEP = 'hri/keep';
		wp.richText.registerFormatType( KEEP, {
			title: __( 'ไม่ตัดบรรทัด', 'hri-core' ),
			tagName: 'span',
			className: 'hri-keep',
			edit: ( { isActive, value, onChange } ) =>
				el( wp.blockEditor.RichTextToolbarButton, {
					icon: 'editor-insertmore',
					title: __( 'ไม่ตัดบรรทัด', 'hri-core' ),
					isActive,
					onClick: () => onChange( wp.richText.toggleFormat( value, { type: KEEP } ) ),
				} ),
		} );
	}
} )( window.wp );
