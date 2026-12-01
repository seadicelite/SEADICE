/* 動き（design/motion.css とセット）。apply_page_type.py が </body> の前に差し込む */
(function(){
  if(!window.IntersectionObserver||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
  var Q='.sd-stats li,.sd-bars li,.sd-icards li,.sd-lines li,.sd-ba,.card,.app,.feature,.faq-item,.sd-draw,.body>h2';
  var vh=innerHeight,els=[].slice.call(document.querySelectorAll(Q)).filter(function(e){return e.getBoundingClientRect().top>vh});
  if(!els.length)return;
  document.documentElement.classList.add('sd-m');
  var count=function(b){
    var m=/^([\d,]+)$/.exec(b.textContent.trim());if(!m)return;
    var to=+m[1].replace(/,/g,''),comma=m[1].indexOf(',')>=0,t0=0;if(to<10)return;
    var f=function(t){t0=t0||t;var p=Math.min((t-t0)/900,1),v=Math.round(to*(1-Math.pow(1-p,3)));
      b.textContent=comma?v.toLocaleString('en-US'):v;if(p<1)requestAnimationFrame(f)};
    requestAnimationFrame(f);
  };
  var io=new IntersectionObserver(function(es){es.forEach(function(e){
    if(!e.isIntersecting)return;var el=e.target;el.classList.add('sd-in');io.unobserve(el);
    if(el.closest('.sd-stats'))el.querySelectorAll('b').forEach(count);
  })},{rootMargin:'0px 0px -8% 0px'});
  els.forEach(function(e){
    var s=e.parentNode,i=0;if(s)for(var c=s.firstElementChild;c&&c!==e;c=c.nextElementSibling)if(c.matches(Q))i++;
    e.style.setProperty('--i',Math.min(i,6));e.classList.add('sd-r');io.observe(e);
  });
})();
