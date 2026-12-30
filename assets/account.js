// Auth header + guest checkout + account panel. Buy click goes straight
// to Waffo checkout (no sign-in wall); guests claim by signing in with
// the checkout email. Buttons stay honest until /api/pay/status ready.
(function(){
 var status=null,me=null;
 function els(s){return Array.prototype.slice.call(document.querySelectorAll(s));}
 function refresh(){
  els("[data-buy]").forEach(function(btn){
   var base=btn.getAttribute("data-label")||btn.textContent;btn.setAttribute("data-label",base);
   if(!status||!status.ready){btn.disabled=true;btn.textContent=status&&status.test_mode?"Checkout in test setup":"Checkout opening soon";}
   else{btn.disabled=false;btn.textContent=base;}
  });
  var note=document.querySelector("[data-pay-note]");
  if(note&&status)note.textContent=!status.ready?(status.test_mode?"Checkout is in test mode (owner verification). No real payment is taken yet.":"Checkout is being finished. No money is taken yet."):(status.test_mode?"Test mode: owner verification only.":"Secure checkout by Waffo — no account needed to pay; sign in afterwards with the checkout email to access Pro. Cancel anytime; access continues to period end.");
  var slot=document.querySelector("#auth-slot");
  if(slot){
   if(me&&me.signedIn){var u=me.user||me;slot.innerHTML='<a href="/account/">'+(u.name||u.email)+' · <b>'+u.plan_label+'</b></a>';}
   else if(status&&status.sign_in_ready)slot.innerHTML='<a href="/api/auth/google/start?returnTo='+encodeURIComponent(location.pathname)+'">Sign in</a>';
   else slot.innerHTML='<a href="/account/">Account</a>';
  }
  var badge=document.querySelector("#plan-badge");
  if(badge){var bu=me&&me.signedIn?(me.user||me):null;badge.textContent=bu?(bu.pro_active?(bu.priority_queue?"Pro Yearly · active":"Pro · active"):"Free plan"):"Free · no sign-in";}
  var box=document.querySelector("#account-box");
  if(box){
   if(!me||!me.signedIn){
    var paid=new URLSearchParams(location.search).get("waffo_success");
    box.innerHTML=status&&status.sign_in_ready?((paid?'<p><b>Payment received.</b> Sign in with Google using the <b>same email you entered at checkout</b> — Pro is attached to that email.</p>':'<p>Sign in with Google to see your plan and expiry. Paid as guest? Use the checkout email.</p>')+'<p><a class="btn" href="/api/auth/google/start?returnTo=/account/">Sign in with Google</a></p>'):"<p>Google sign-in is being connected. Free conversion needs no account. Questions: hello@epubtoaudiobook.online</p>";
   }else{
    var u=me.user||me,until=u.pro_active?new Date(u.pro_until).toLocaleDateString():"";
    box.innerHTML="<p><b>"+(u.name||"")+"</b> "+u.email+"</p><p>Plan: <b>"+u.plan_label+"</b>"+(until?" · until "+until:"")+"</p>"+
    (u.pro_active?"<p>Pro active: no character cap · all 8 voices · commercial use. Coming soon (planned): cloud conversion, batch queue, pronunciation dictionary"+(u.priority_queue?", priority queue":"")+"</p>":"<p>Free plan: up to 150,000 characters per conversion, 4 core voices. <a href='/pricing/'>Upgrade to Pro</a> to remove the character cap.</p>")+
    (u.pro_active?'<p>Cancel: email <a href="mailto:hello@epubtoaudiobook.online?subject=Cancel%20Pro">hello@epubtoaudiobook.online</a> subject “Cancel Pro”, at least 24 hours before renewal. Access continues to period end.</p>':"")+
    '<p><a href="/api/auth/logout">Sign out</a></p>';
   }
  }
 }
 els("[data-buy]").forEach(function(btn){btn.addEventListener("click",function(){
  btn.disabled=true;
  fetch("/api/waffo/checkout",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({plan:btn.getAttribute("data-buy")})})
  .then(function(r){return r.json();}).then(function(d){
   if(d.checkout_url)location.href=d.checkout_url;
   else{alert("Checkout is not ready yet ("+(d.error||"unknown")+"). Email hello@epubtoaudiobook.online");btn.disabled=false;}
  }).catch(function(){alert("Network error — please retry.");btn.disabled=false;});
 });});
 Promise.all([
  fetch("/api/pay/status").then(function(r){return r.json();}).catch(function(){return null;}),
  fetch("/api/auth/config").then(function(r){return r.json();}).catch(function(){return null;}),
  fetch("/api/auth/me").then(function(r){return r.ok?r.json():null;}).catch(function(){return null;})
 ]).then(function(a){status=a[0]||{};if(a[1])status.sign_in_ready=a[1].sign_in_ready;me=a[2];refresh();});
})();
