/**
 * The words the CookieAdmin plugin writes in English, in Thai. Edit sister-sites/shared/cookie.js, then run build.sh.
 */
( () => {
	const whole = {
		'Necessary Cookies': 'คุกกี้ที่จำเป็น',
		'Functional Cookies': 'คุกกี้เพื่อการใช้งาน',
		'Analytical Cookies': 'คุกกี้วิเคราะห์การใช้งาน',
		'Advertisement Cookies': 'คุกกี้โฆษณา',
		'Unclassified Cookies': 'คุกกี้ที่ยังไม่จัดประเภท',
		'Always Active': 'เปิดตลอด',
		'None': 'ไม่มี',
		'Reject All': 'ปฏิเสธทั้งหมด',
		'Accept All': 'ยอมรับทั้งหมด',
		'Save My Preferences': 'บันทึกการตั้งค่า',
		'Save Preferences': 'บันทึกการตั้งค่า',
		'Customize': 'ตั้งค่า',
	};
	const starts = {
		'Necessary cookies enable': 'ช่วยให้ส่วนสำคัญของเว็บทำงานได้ เช่น การเข้าสู่ระบบอย่างปลอดภัย และการจำค่าความยินยอม โดยไม่เก็บข้อมูลส่วนบุคคล',
		'Functional cookies support': 'ช่วยให้ใช้ความสามารถเสริมได้ เช่น การแชร์ไปยังโซเชียลมีเดีย และเครื่องมือจากผู้ให้บริการอื่น',
		'Analytical cookies track': 'ช่วยให้เราเข้าใจว่าผู้เข้าชมใช้เว็บอย่างไร เช่น จำนวนผู้เข้าชมและแหล่งที่มา',
		'Advertisement cookies deliver': 'ใช้แสดงโฆษณาที่ตรงกับความสนใจ และวัดผลของโฆษณา',
		'Unclassified cookies are': 'คุกกี้ที่เรากำลังตรวจสอบและจัดประเภท',
	};
	const run = () => document.querySelectorAll( '[class*="cookieadmin"]' ).forEach( ( box ) => {
		const walker = document.createTreeWalker( box, NodeFilter.SHOW_TEXT );
		for ( let node = walker.nextNode(); node; node = walker.nextNode() ) {
			const text = node.nodeValue.replace( /\s+/g, ' ' ).trim();
			if ( ! text || node.parentNode.nodeName === 'SCRIPT' ) {
				continue;
			}
			const start = Object.keys( starts ).find( ( words ) => text.startsWith( words ) );
			if ( whole[ text ] || start ) {
				node.nodeValue = whole[ text ] || starts[ start ];
			}
		}
	} );
	run();
	addEventListener( 'load', run );
} )();
