/* Behaviour written for this page on the live site (public-training__negotiation-mastery), with class names as in the block markup. */
( function () {
(function(){var root=document.getElementById("nm4");if(!root)return;function els(){return [].slice.call(document.querySelectorAll("#nm4 .nm-fab, #nm4 .nm-mbar"))}function go(){var s=root.querySelectorAll(":scope > .t-section");if(!s.length)return;var hb=s[0].getBoundingClientRect().bottom,lt=s[s.length-1].getBoundingClientRect().top;var on=hb<60&&lt>innerHeight*0.9;els().forEach(function(b){b.style.setProperty("transition","opacity .3s,transform .3s,visibility .3s","important");b.style.setProperty("opacity",on?"1":"0","important");b.style.setProperty("visibility",on?"visible":"hidden","important");b.style.setProperty("pointer-events",on?"auto":"none","important");b.style.setProperty("transform",on?"none":"translateY(16px)","important")})}addEventListener("scroll",go,{passive:true});addEventListener("resize",go);if(document.readyState!="loading")go();else document.addEventListener("DOMContentLoaded",go);setTimeout(go,800)})();
}() );
( function () {
(function(){document.querySelectorAll('#nm4 .el-widget-button.nx-w').forEach(function(w){var a=w.querySelector('a');if(a&&!a.getAttribute('href')){w.setAttribute('role','button');w.tabIndex=0;w.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();w.click()}})}})})();
}() );
( function () {
document.querySelectorAll('#nm4 [data-nm-open]').forEach(function(b){b.addEventListener('click',function(){setTimeout(function(){var f=document.querySelector('#nm4 .nxnf input:not([type=hidden])');f&&f.focus()},80)})});
}() );
