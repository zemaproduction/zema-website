/* ZEMA parent-brand pages: header, menu and the work strip.
   Visitor counting, reveal-on-scroll and the year come from site.js, shared with Production. */
(function(){
'use strict';
var hd=document.querySelector('.zh'),hero=document.querySelector('.hero');
function onScroll(){if(hd)hd.classList.toggle('solid',!hero||window.scrollY>40)}
window.addEventListener('scroll',onScroll,{passive:true});onScroll();

var btn=document.querySelector('.zh .menu'),zm=document.querySelector('.zm');
if(btn&&zm){
  btn.addEventListener('click',function(){var o=!zm.classList.contains('open');zm.classList.toggle('open',o);btn.setAttribute('aria-expanded',o);btn.textContent=o?'Close':'Menu';document.body.style.overflow=o?'hidden':'';if(o&&hd)hd.classList.add('solid');else onScroll()});
  zm.addEventListener('click',function(e){if(e.target.closest('a'))btn.click()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&zm.classList.contains('open'))btn.click()});
}

/* sideways strip: buttons and arrow keys move one card at a time */
document.querySelectorAll('[data-strip]').forEach(function(nav){
  var s=document.getElementById(nav.getAttribute('data-strip'));if(!s)return;
  var step=function(d){var f=s.querySelector('figure');var w=f?f.getBoundingClientRect().width+14:300;s.scrollBy({left:d*w,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})};
  nav.querySelector('.p').addEventListener('click',function(){step(-1)});
  nav.querySelector('.n').addEventListener('click',function(){step(1)});
  s.addEventListener('keydown',function(e){if(e.key==='ArrowLeft'){e.preventDefault();step(-1)}if(e.key==='ArrowRight'){e.preventDefault();step(1)}});
});

/* the hero film only plays when motion is welcome */
var v=document.querySelector('.hero video');
if(v&&matchMedia('(prefers-reduced-motion: reduce)').matches){try{v.pause();v.removeAttribute('autoplay')}catch(_){}}
})();
