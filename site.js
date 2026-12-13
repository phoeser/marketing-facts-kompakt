function mfkTheme(){var r=document.documentElement,n=(r.getAttribute('data-theme')||'dark')==='light'?'dark':'light';r.setAttribute('data-theme',n);try{localStorage.setItem('mfk-theme',n)}catch(e){}}
document.addEventListener('play',function(e){document.querySelectorAll('audio').forEach(function(a){if(a!==e.target)a.pause()})},true);
(function(){var mp=document.getElementById('mp');if(!mp)return;var au=mp.querySelector('audio'),tt=mp.querySelector('.tt'),cur=null;
function sync(){document.querySelectorAll('[data-src]').forEach(function(b){var on=b.dataset.src===cur&&!au.paused;b.classList.toggle('on',on);if(b.classList.contains('play-big'))b.textContent=on?'❚❚ Pause':'▶ Jetzt anhören'})}
document.addEventListener('click',function(ev){var b=ev.target.closest('[data-src]');if(!b)return;ev.preventDefault();
if(cur===b.dataset.src){au.paused?au.play():au.pause();return}
cur=b.dataset.src;au.src=cur;tt.innerHTML='';var a=document.createElement('a');a.href=b.dataset.href;a.textContent=b.dataset.title;tt.appendChild(a);mp.classList.add('on');document.body.classList.add('mp-on');au.play()});
['play','pause','ended'].forEach(function(t){au.addEventListener(t,sync)});
window.mfkStop=function(){au.pause();mp.classList.remove('on');document.body.classList.remove('mp-on');cur=null;sync()};})();
