import{e as P,G as ee,cq as oe,cr as S,bv as I,H as v,a8 as p,a7 as _,aR as re,S as A,d as F,J as W,o as a,g as k,aO as ne,L as N,V as te,N as O,h as M,c as y,Y as h,a5 as se,K as g,$ as ie,Q as le,aG as ae,aF as ce,aE as de,aH as ue,a as H,X as fe,m as V,ah as he,ag as b,av as ge,cs as ve,n as w,bg as pe,k as be,ad as me,ay as Ce,ct as ye,bf as xe}from"./index-DLgBSjmq.js";let E=[];const j=new WeakMap;function ze(){E.forEach(e=>e(...j.get(e))),E=[]}function Ee(e,...o){j.set(e,o),!E.includes(e)&&E.push(e)===1&&requestAnimationFrame(ze)}function Se(e,o){return P(()=>{for(const n of o)if(e[n]!==void 0)return e[n];return e[o[o.length-1]]})}function Ie(e){const{lineHeight:o,borderRadius:n,fontWeightStrong:u,baseColor:s,dividerColor:l,actionColor:C,textColor1:i,textColor2:r,closeColorHover:c,closeColorPressed:f,closeIconColor:x,closeIconColorHover:z,closeIconColorPressed:d,infoColor:t,successColor:T,warningColor:$,errorColor:R,fontSize:B}=e;return{...oe,fontSize:B,lineHeight:o,titleFontWeight:u,borderRadius:n,border:`1px solid ${l}`,color:C,titleTextColor:i,iconColor:r,contentTextColor:r,closeBorderRadius:n,closeColorHover:c,closeColorPressed:f,closeIconColor:x,closeIconColorHover:z,closeIconColorPressed:d,borderInfo:`1px solid ${S(s,I(t,{alpha:.25}))}`,colorInfo:S(s,I(t,{alpha:.08})),titleTextColorInfo:i,iconColorInfo:t,contentTextColorInfo:r,closeColorHoverInfo:c,closeColorPressedInfo:f,closeIconColorInfo:x,closeIconColorHoverInfo:z,closeIconColorPressedInfo:d,borderSuccess:`1px solid ${S(s,I(T,{alpha:.25}))}`,colorSuccess:S(s,I(T,{alpha:.08})),titleTextColorSuccess:i,iconColorSuccess:T,contentTextColorSuccess:r,closeColorHoverSuccess:c,closeColorPressedSuccess:f,closeIconColorSuccess:x,closeIconColorHoverSuccess:z,closeIconColorPressedSuccess:d,borderWarning:`1px solid ${S(s,I($,{alpha:.33}))}`,colorWarning:S(s,I($,{alpha:.08})),titleTextColorWarning:i,iconColorWarning:$,contentTextColorWarning:r,closeColorHoverWarning:c,closeColorPressedWarning:f,closeIconColorWarning:x,closeIconColorHoverWarning:z,closeIconColorPressedWarning:d,borderError:`1px solid ${S(s,I(R,{alpha:.25}))}`,colorError:S(s,I(R,{alpha:.08})),titleTextColorError:i,iconColorError:R,contentTextColorError:r,closeColorHoverError:c,closeColorPressedError:f,closeIconColorError:x,closeIconColorHoverError:z,closeIconColorPressedError:d}}const ke={common:ee,self:Ie};var Pe=v("alert",`
 line-height: var(--n-line-height);
 border-radius: var(--n-border-radius);
 position: relative;
 transition: background-color .3s var(--n-bezier);
 background-color: var(--n-color);
 text-align: start;
 word-break: break-word;
`,[p("border",`
 border-radius: inherit;
 position: absolute;
 left: 0;
 right: 0;
 top: 0;
 bottom: 0;
 transition: border-color .3s var(--n-bezier);
 border: var(--n-border);
 pointer-events: none;
 `),_("closable",[v("alert-body",[p("title",`
 padding-right: 24px;
 `)])]),p("icon",{color:"var(--n-icon-color)"}),v("alert-body",{padding:"var(--n-padding)"},[p("title",{color:"var(--n-title-text-color)"}),p("content",{color:"var(--n-content-text-color)"})]),re({originalTransition:"transform .3s var(--n-bezier)",enterToProps:{transform:"scale(1)"},leaveToProps:{transform:"scale(0.9)"}}),p("icon",`
 position: absolute;
 left: 0;
 top: 0;
 align-items: center;
 justify-content: center;
 display: flex;
 width: var(--n-icon-size);
 height: var(--n-icon-size);
 font-size: var(--n-icon-size);
 margin: var(--n-icon-margin);
 `),p("close",`
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier);
 position: absolute;
 right: 0;
 top: 0;
 margin: var(--n-close-margin);
 `),_("show-icon",[v("alert-body",{paddingLeft:"calc(var(--n-icon-margin-left) + var(--n-icon-size) + var(--n-icon-margin-right))"})]),_("right-adjust",[v("alert-body",{paddingRight:"calc(var(--n-close-size) + var(--n-padding) + 2px)"})]),v("alert-body",`
 border-radius: var(--n-border-radius);
 transition: border-color .3s var(--n-bezier);
 `,[p("title",`
 transition: color .3s var(--n-bezier);
 font-size: 16px;
 line-height: 19px;
 font-weight: var(--n-title-font-weight);
 `,[A("& +",[p("content",{marginTop:"9px"})])]),p("content",{transition:"color .3s var(--n-bezier)",fontSize:"var(--n-font-size)"})]),p("icon",{transition:"color .3s var(--n-bezier)"})]);const Te={...W.props,title:String,showIcon:{type:Boolean,default:!0},type:{type:String,default:"default"},bordered:{type:Boolean,default:!0},closable:Boolean,onClose:Function,onAfterLeave:Function,onAfterHide:Function};var We=F({name:"Alert",inheritAttrs:!1,props:Te,slots:Object,setup(e){const{mergedClsPrefixRef:o,mergedBorderedRef:n,inlineThemeDisabled:u,mergedRtlRef:s}=N(e),l=W("Alert","-alert",Pe,ke,e,o),C=te("Alert",s,o),i=P(()=>{const{common:{cubicBezierEaseInOut:d},self:t}=l.value,{fontSize:T,borderRadius:$,titleFontWeight:R,lineHeight:B,iconSize:D,iconMargin:L,iconMarginRtl:K,closeIconSize:q,closeBorderRadius:G,closeSize:X,closeMargin:Y,closeMarginRtl:J,padding:Q}=t,{type:m}=e,{left:U,right:Z}=he(L);return{"--n-bezier":d,"--n-color":t[b("color",m)],"--n-close-icon-size":q,"--n-close-border-radius":G,"--n-close-color-hover":t[b("closeColorHover",m)],"--n-close-color-pressed":t[b("closeColorPressed",m)],"--n-close-icon-color":t[b("closeIconColor",m)],"--n-close-icon-color-hover":t[b("closeIconColorHover",m)],"--n-close-icon-color-pressed":t[b("closeIconColorPressed",m)],"--n-icon-color":t[b("iconColor",m)],"--n-border":t[b("border",m)],"--n-title-text-color":t[b("titleTextColor",m)],"--n-content-text-color":t[b("contentTextColor",m)],"--n-line-height":B,"--n-border-radius":$,"--n-font-size":T,"--n-title-font-weight":R,"--n-icon-size":D,"--n-icon-margin":L,"--n-icon-margin-rtl":K,"--n-close-size":X,"--n-close-margin":Y,"--n-close-margin-rtl":J,"--n-padding":Q,"--n-icon-margin-left":U,"--n-icon-margin-right":Z}}),r=u?O("alert",P(()=>e.type[0]),i,e):void 0,c=M(!0),f=()=>{const{onAfterLeave:d,onAfterHide:t}=e;d&&d(),t&&t()};return{rtlEnabled:C,mergedClsPrefix:o,mergedBordered:n,visible:c,handleCloseClick:()=>{var d;Promise.resolve((d=e.onClose)==null?void 0:d.call(e)).then(t=>{t!==!1&&(c.value=!1)})},handleAfterLeave:()=>{f()},mergedTheme:l,cssVars:u?void 0:i,themeClass:r==null?void 0:r.themeClass,onRender:r==null?void 0:r.onRender}},render(){var e;return(e=this.onRender)==null||e.call(this),a(),k(ne,{onAfterLeave:this.handleAfterLeave},{default:()=>{const{mergedClsPrefix:o,$slots:n}=this,u={class:[`${o}-alert`,this.themeClass,this.closable&&`${o}-alert--closable`,this.showIcon&&`${o}-alert--show-icon`,!this.title&&this.closable&&`${o}-alert--right-adjust`,this.rtlEnabled&&`${o}-alert--rtl`],style:this.cssVars,role:"alert"};return this.visible?(a(),y("div",V({key:1},V(this.$attrs,u)),[h(()=>this.closable&&(a(),k(se,{clsPrefix:o,class:g(`${o}-alert__close`),onClick:this.handleCloseClick},null,8,["clsPrefix","class","onClick"]))),h(()=>this.bordered&&(a(),y("div",{class:g(`${o}-alert__border`)},null,2))),h(()=>this.showIcon&&(a(),y("div",{class:g(`${o}-alert__icon`),"aria-hidden":"true"},[h(()=>ie(n.icon,()=>[(a(),k(le,{clsPrefix:o},{default:()=>{switch(this.type){case"success":return a(),k(ue,{key:3});case"info":return a(),k(de,{key:4});case"warning":return a(),k(ce,{key:5});case"error":return a(),k(ae,{key:6});default:return null}}},1032,["clsPrefix"]))]))],2))),H("div",{class:g([`${o}-alert-body`,this.mergedBordered&&`${o}-alert-body--bordered`])},[h(()=>fe(n.header,s=>{const l=s||this.title;return l?(a(),y("div",{key:2,class:g(`${o}-alert-body__title`)},[h(()=>l)],2)):null})),h(()=>n.default&&(a(),y("div",{class:g(`${o}-alert-body__content`)},[h(()=>n.default())],2)))],2)],16)):null}},1032,["onAfterLeave"])}});function Be(e,o="default",n=[]){const u=e.$slots[o];return u===void 0?n:u()}var $e=A([A("@keyframes spin-rotate",`
 from {
 transform: rotate(0);
 }
 to {
 transform: rotate(360deg);
 }
 `),v("spin-container",`
 position: relative;
 `,[v("spin-body",`
 position: absolute;
 top: 50%;
 left: 50%;
 transform: translateX(-50%) translateY(-50%);
 `,[ge()])]),v("spin-body",`
 display: inline-flex;
 align-items: center;
 justify-content: center;
 flex-direction: column;
 `),v("spin",`
 display: inline-flex;
 height: var(--n-size);
 width: var(--n-size);
 font-size: var(--n-size);
 color: var(--n-color);
 `,[_("rotate",`
 animation: spin-rotate 2s linear infinite;
 `)]),v("spin-description",`
 display: inline-block;
 font-size: var(--n-font-size);
 color: var(--n-text-color);
 transition: color .3s var(--n-bezier);
 margin-top: 8px;
 `),v("spin-content",`
 opacity: 1;
 transition: opacity .3s var(--n-bezier);
 pointer-events: all;
 `,[_("spinning",`
 user-select: none;
 -webkit-user-select: none;
 pointer-events: none;
 opacity: var(--n-opacity-spinning);
 `)])]);const Re={small:20,medium:18,large:16},_e={...W.props,contentClass:String,contentStyle:[Object,String],description:String,size:{type:[String,Number],default:"medium"},show:{type:Boolean,default:!0},rotate:{type:Boolean,default:!0},spinning:{type:Boolean,validator:()=>!0,default:void 0},delay:Number,...ve,strokeWidth:Number};var Ae=F({name:"Spin",props:_e,slots:Object,setup(e){const{mergedClsPrefixRef:o,inlineThemeDisabled:n}=N(e),u=W("Spin","-spin",$e,ye,e,o),s=P(()=>{const{size:r}=e,{common:{cubicBezierEaseInOut:c},self:f}=u.value,{opacitySpinning:x,color:z,textColor:d}=f;return{"--n-bezier":c,"--n-opacity-spinning":x,"--n-size":typeof r=="number"?xe(r):f[b("size",r)],"--n-color":z,"--n-text-color":d}}),l=n?O("spin",P(()=>{const{size:r}=e;return typeof r=="number"?String(r):r[0]}),s,e):void 0,C=Se(e,["spinning","show"]),i=M(!1);return me(r=>{let c;if(C.value){const{delay:f}=e;if(f){c=window.setTimeout(()=>{i.value=!0},f),r(()=>{clearTimeout(c)});return}}i.value=C.value}),{mergedClsPrefix:o,active:i,mergedStrokeWidth:P(()=>{const{strokeWidth:r}=e;if(r!==void 0)return r;const{size:c}=e;return Re[typeof c=="number"?"medium":c]}),cssVars:n?void 0:s,themeClass:l==null?void 0:l.themeClass,onRender:l==null?void 0:l.onRender}},render(){var C;const{$slots:e,mergedClsPrefix:o,description:n}=this,u=e.icon&&this.rotate,s=(n||e.description)&&(a(),y("div",{class:g(`${o}-spin-description`)},[h(()=>{var i;return n||((i=e.description)==null?void 0:i.call(e))})],2)),l=e.icon?(a(),y("div",{key:1,class:g([`${o}-spin-body`,this.themeClass])},[H("div",{class:g([`${o}-spin`,u&&`${o}-spin--rotate`]),style:w(e.default?"":this.cssVars)},[h(()=>e.icon())],6),h(()=>s)],2)):(a(),y("div",{key:2,class:g([`${o}-spin-body`,this.themeClass])},[(a(),k(pe,{clsPrefix:o,style:w(e.default?"":this.cssVars),stroke:this.stroke,"stroke-width":this.mergedStrokeWidth,radius:this.radius,scale:this.scale,class:g(`${o}-spin`)},null,8,["clsPrefix","style","stroke","stroke-width","radius","scale","class"])),h(()=>s)],2));return(C=this.onRender)==null||C.call(this),e.default?(a(),y("div",{key:3,class:g([`${o}-spin-container`,this.themeClass]),style:w(this.cssVars)},[H("div",{class:g([`${o}-spin-content`,this.active&&`${o}-spin-content--spinning`,this.contentClass]),style:w(this.contentStyle)},[h(()=>{var i;return(i=e.default)==null?void 0:i.call(e)})],6),be(Ce,{name:"fade-in-transition"},{default:()=>this.active?l:null},1024)],6)):l}});export{We as A,Ae as S,Ee as b,Be as g,Se as u};
