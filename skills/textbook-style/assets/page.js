(function(){
  var SYM=__SYM__, TERM=__TERM__;

  // An equation wider than the text column breaks out to the figure width. If it is still too wide, it shrinks to 79 %, then scrolls sideways.
  function fit(){
    document.querySelectorAll('.eq').forEach(function(eq){
      var b=eq.querySelector('.eq-body');
      eq.classList.remove('eq-wide'); b.style.fontSize='';
      if(b.scrollWidth<=b.clientWidth+1) return;
      eq.classList.add('eq-wide');
      var s=1;
      while(b.scrollWidth>b.clientWidth+1 && s>0.79){ s-=0.03; b.style.fontSize=s+'em'; }
    });
  }

  // Running head: the part and the unit at the top of the window.
  var here=document.getElementById('here');
  var marks=[].slice.call(document.querySelectorAll('section[data-chapter], h3[data-sec]'));
  function label(m, acc){ if(m.dataset.chapter){ acc.chap=m.dataset.chapter; acc.sec=''; } else { acc.sec=m.dataset.sec; } }
  function locate(){
    var acc={chap:'',sec:''};
    for(var i=0;i<marks.length;i++){ if(marks[i].getBoundingClientRect().top>120) break; label(marks[i], acc); }
    here.innerHTML = acc.chap ? acc.chap + (acc.sec ? ' &nbsp;<b>'+acc.sec+'</b>' : '') : '';
  }
  // Where a definition is: its equation number, and its unit or part.
  function place(dest){
    var acc={chap:'',sec:''};
    for(var i=0;i<marks.length;i++){
      var m=marks[i];
      if(!(m===dest || (m.compareDocumentPosition(dest) & 4))) break;
      label(m, acc);
    }
    var no=dest.classList.contains('eq') ? dest.querySelector('.eq-no') : null;
    var where=acc.sec || acc.chap;
    return (no ? 'in eq. '+no.textContent+(where ? ', '+where : '') : (where ? 'in '+where : 'at the start'));
  }

  // Links from a symbol or a term to its definition: a note on hover, a jump on click, and a button to go back.
  var pop=document.getElementById('pop'), back=document.getElementById('back'), saved=null, lit=null, shown=null;
  function target(el){
    var d=el.dataset.sym ? SYM[el.dataset.sym] : TERM[el.dataset.term];
    if(!d) return null;
    var dest=document.getElementById(d.id);
    if(!dest || dest.contains(el)) return null;
    return {dest:dest, meaning:d.m||'', name:el.dataset.sym ? '' : el.dataset.term, row:dest.tagName==='TR'};
  }
  function line(cls, text){ var d=document.createElement('div'); d.className=cls; if(text) d.textContent=text; pop.appendChild(d); return d; }
  function show(el){
    var t=target(el); if(!t){ hide(); return; }
    pop.textContent='';
    if(t.row){
      var cells=t.dest.children;
      line('pop-sym').innerHTML=cells[0].innerHTML;
      if(cells[1]) line('pop-def').innerHTML=cells[1].innerHTML;
      if(cells[2]) line('pop-meta').innerHTML=cells[2].innerHTML+' &middot; notation table';
    } else {
      if(t.name) line('pop-sym', t.name);
      if(t.meaning) line('pop-def', t.meaning);
      line('pop-meta', (t.meaning ? 'Defined ' : 'First defined ')+place(t.dest));
    }
    line('pop-hint','Click to go there');
    pop.hidden=false; shown=el;
    var r=el.getBoundingClientRect(), w=pop.offsetWidth, h=pop.offsetHeight;
    var x=Math.max(8, Math.min(r.left+r.width/2-w/2, document.documentElement.clientWidth-w-8));
    var y=r.top-h-10; if(y<52) y=r.bottom+10;
    pop.style.left=x+'px'; pop.style.top=y+'px';
  }
  function hide(){ pop.hidden=true; shown=null; }
  function hit(e){ return e.target.closest ? e.target.closest('[data-sym],a.term') : null; }
  document.addEventListener('mouseover',function(e){ var el=hit(e); if(el){ if(el!==shown) show(el); } else if(shown){ hide(); } });
  document.addEventListener('focusin',function(e){ var el=hit(e); if(el) show(el); });
  document.addEventListener('focusout',hide);
  document.addEventListener('click',function(e){
    var el=hit(e); if(!el) return;
    e.preventDefault();
    var t=target(el); if(!t) return;
    saved=window.scrollY; back.hidden=false;
    if(lit) lit.classList.remove('lit');
    lit=t.dest; lit.classList.add('lit');
    hide(); lit.scrollIntoView({block:'center'});
  });
  back.addEventListener('click',function(){
    if(saved!==null) window.scrollTo(0,saved);
    back.hidden=true; saved=null;
    if(lit){ lit.classList.remove('lit'); lit=null; }
  });

  var queued=false;
  window.addEventListener('scroll',function(){ if(shown) hide(); if(!queued){ queued=true; requestAnimationFrame(function(){ queued=false; locate(); }); } },{passive:true});
  window.addEventListener('resize',fit);
  window.addEventListener('load',fit);
  if(document.fonts && document.fonts.ready){ document.fonts.ready.then(fit); }
  fit(); locate();
})();
