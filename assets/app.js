// トップ: 選んだジャンルを全部ふくむ作品だけ残す。選ぶと 0 作品になるジャンルは押せなくする
(function(){
  var picks=[].slice.call(document.querySelectorAll('.chip.pick')),cards=[].slice.call(document.querySelectorAll('#grid .wcard'));
  if(!picks.length)return;
  var cnt=document.getElementById('cnt'),reset=document.getElementById('reset'),none=document.getElementById('none'),lh=document.getElementById('list-h');
  cards.forEach(function(c){c._t=c.getAttribute('data-tags').split('|')});
  function sel(){return picks.filter(function(b){return b.getAttribute('aria-pressed')==='true'}).map(function(b){return b.getAttribute('data-tag')})}
  function upd(){
    var s=sel(),n=0;
    cards.forEach(function(c){var ok=s.every(function(t){return c._t.indexOf(t)>=0});c.hidden=!ok;if(ok)n++});
    picks.forEach(function(b){var t=b.getAttribute('data-tag');if(s.indexOf(t)>=0){b.disabled=false;return}
      var m=cards.filter(function(c){return !c.hidden&&c._t.indexOf(t)>=0}).length;b.disabled=m===0;b.querySelector('i').textContent=m});
    cnt.textContent=n;reset.hidden=!s.length;none.hidden=n>0;lh.textContent=s.length?s.join(' × ')+' の作品':'作品一覧';
    try{history.replaceState(null,'',s.length?'#'+encodeURIComponent(s.join('+')):location.pathname)}catch(e){}
  }
  picks.forEach(function(b){b.addEventListener('click',function(){b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')==='true'?'false':'true');upd()})});
  reset.addEventListener('click',function(){picks.forEach(function(b){b.setAttribute('aria-pressed','false')});upd()});
  var h=decodeURIComponent(location.hash.slice(1));if(h){h.split('+').forEach(function(t){picks.forEach(function(b){if(b.getAttribute('data-tag')===t)b.setAttribute('aria-pressed','true')})});upd()}
})();
