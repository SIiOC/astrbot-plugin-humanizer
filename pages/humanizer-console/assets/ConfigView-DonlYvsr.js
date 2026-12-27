import{q as mn,s as tt,v as gn,d as je,x as hn,y as yn,h as L,z as xn,a as N,A as Vt,D as jt,E as Et,G as Nt,H as l,J as Je,o,g as P,n as Ve,K as H,L as bt,M as Ft,N as Dt,e as me,O as De,P as Re,m as Xe,B as Ee,Q as Ye,R as ze,S as Y,c as y,T as Fe,U as Ne,V as Mt,W as ht,X as nt,Y as F,Z as wn,$ as yt,a0 as xt,a1 as Sn,a2 as Wt,a3 as Cn,F as ae,a4 as kn,a5 as Tn,a6 as Rn,a7 as T,a8 as ve,a9 as _n,aa as at,ab as rt,ac as zn,f as Ut,ad as Pn,ae as On,af as wt,ag as Be,ah as Ze,ai as $n,aj as In,ak as Bn,al as An,am as Ln,an as Vn,w as fe,u as ee,ao as jn,j as ie,t as se,b as Te,k as _e,r as et,l as St,C as En,I as Nn,ap as Fn,p as Dn,_ as Mn}from"./index-DLgBSjmq.js";import{t as Wn,c as Un,T as ct}from"./Tag-CGH2KyXs.js";import{u as Ct,S as Hn,A as ot}from"./Spin-Dbscu1N6.js";import{I as qe}from"./Input-C6VShSV3.js";import{c as Kn,a as kt,u as Ht,b as pt,o as Jn,S as Gn}from"./Select-CMh5u0yK.js";import{s as qn,T as Xn}from"./Tooltip-BwSBO8KA.js";import{u as Yn}from"./composables-s6DtqvkT.js";import{u as Qn}from"./use-message-BfSpSW09.js";import{A as vt}from"./Add-CEuAPU7L.js";import{s as Zn,S as ea}from"./Space-DcsBHduB.js";import{S as Tt}from"./Switch-DffCf2rA.js";import{C as ta}from"./ChevronLeft-CPkGJ5n9.js";import{C as na}from"./ChevronRight-Dv3ZPTHh.js";var aa=/\s/;function ra(e){for(var s=e.length;s--&&aa.test(e.charAt(s)););return s}var oa=/^\s+/;function ia(e){return e&&e.slice(0,ra(e)+1).replace(oa,"")}var Rt=NaN,sa=/^[-+]0x[0-9a-f]+$/i,la=/^0b[01]+$/i,da=/^0o[0-7]+$/i,ua=parseInt;function _t(e){if(typeof e=="number")return e;if(mn(e))return Rt;if(tt(e)){var s=typeof e.valueOf=="function"?e.valueOf():e;e=tt(s)?s+"":s}if(typeof e!="string")return e===0?e:+e;e=ia(e);var u=la.test(e);return u||da.test(e)?ua(e.slice(2),u?2:8):sa.test(e)?Rt:+e}var it=function(){return gn.Date.now()},ca="Expected a function",fa=Math.max,ba=Math.min;function pa(e,s,u){var C,b,O,x,g,B,w=0,m=!1,I=!1,G=!0;if(typeof e!="function")throw new TypeError(ca);s=_t(s)||0,tt(u)&&(m=!!u.leading,I="maxWait"in u,O=I?fa(_t(u.maxWait)||0,s):O,G="trailing"in u?!!u.trailing:G);function X(z){var K=C,te=b;return C=b=void 0,w=z,x=e.apply(te,K),x}function q(z){return w=z,g=setTimeout(E,s),m?X(z):x}function j(z){var K=z-B,te=z-w,k=s-K;return I?ba(k,O-te):k}function D(z){var K=z-B,te=z-w;return B===void 0||K>=s||K<0||I&&te>=O}function E(){var z=it();if(D(z))return re(z);g=setTimeout(E,j(z))}function re(z){return g=void 0,G&&C?X(z):(C=b=void 0,x)}function xe(){g!==void 0&&clearTimeout(g),w=0,C=B=b=g=void 0}function le(){return g===void 0?x:re(it())}function Q(){var z=it(),K=D(z);if(C=arguments,b=this,B=z,K){if(g===void 0)return q(B);if(I)return clearTimeout(g),g=setTimeout(E,s),X(B)}return g===void 0&&(g=setTimeout(E,s)),x}return Q.cancel=xe,Q.flush=le,Q}var va="Expected a function";function ma(e,s,u){var C=!0,b=!0;if(typeof e!="function")throw new TypeError(va);return tt(u)&&(C="leading"in u?!!u.leading:C,b="trailing"in u?!!u.trailing:b),pa(e,s,{leading:C,maxWait:s,trailing:b})}const ga=kt(".v-x-scroll",{overflow:"auto",scrollbarWidth:"none"},[kt("&::-webkit-scrollbar",{width:0,height:0})]),ha=je({name:"XScroll",props:{disabled:Boolean,onScroll:Function},setup(){const e=L(null);function s(b){!(b.currentTarget.offsetWidth<b.currentTarget.scrollWidth)||b.deltaY===0||(b.currentTarget.scrollLeft+=b.deltaY+b.deltaX,b.preventDefault())}const u=yn();return ga.mount({id:"vueuc/x-scroll",head:!0,anchorMetaName:Kn,ssr:u}),Object.assign({selfRef:e,handleWheel:s},{scrollTo(...b){var O;(O=e.value)===null||O===void 0||O.scrollTo(...b)}})},render(){return hn("div",{ref:"selfRef",onScroll:this.onScroll,onWheel:this.disabled?void 0:this.handleWheel,class:"v-x-scroll"},this.$slots)}});var ya=je({name:"Remove",render(){return(()=>{const e=xn("a77472467b8adb0a");return e[0]||(e[0]=N("svg",{xmlns:"http://www.w3.org/2000/svg",viewBox:"0 0 512 512"},[N("line",{x1:"400",y1:"256",x2:"112",y2:"256",style:`
        fill: none;
        stroke: currentColor;
        stroke-linecap: round;
        stroke-linejoin: round;
        stroke-width: 32px;
      `})],-1))})()}});function xa(){return{inputWidth:"64px"}}const wa=Vt({name:"DynamicTags",common:Nt,peers:{Input:Et,Button:jt,Tag:Wn,Space:Zn},self:xa});var Sa=l("dynamic-tags",[l("input",{minWidth:"var(--n-input-width)"})]);const Ca={...Je.props,...Un,size:String,closable:{type:Boolean,default:!0},defaultValue:{type:Array,default:()=>[]},value:Array,inputClass:String,inputStyle:[String,Object],inputProps:Object,max:Number,tagClass:String,tagStyle:[String,Object],renderTag:Function,onCreate:{type:Function,default:e=>e},"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onChange:[Function,Array]};var ka=je({name:"DynamicTags",props:Ca,slots:Object,setup(e){const{mergedClsPrefixRef:s,inlineThemeDisabled:u,mergedComponentPropsRef:C}=bt(e),b=me(()=>{var $,S;return e.size||((S=($=C==null?void 0:C.value)==null?void 0:$.DynamicTags)==null?void 0:S.size)||"medium"}),{localeRef:O}=Ht("DynamicTags"),x=Ft(e),{mergedDisabledRef:g}=x,B=L(""),w=L(!1),m=L(!0),I=L(null),G=Je("DynamicTags","-dynamic-tags",Sa,wa,e,s),X=L(e.defaultValue),q=ze(e,"value"),j=pt(q,X),D=me(()=>O.value.add),E=me(()=>qn(b.value)),re=me(()=>g.value||!!e.max&&j.value.length>=e.max);function xe($){const{onChange:S,"onUpdate:value":W,onUpdateValue:ke}=e,{nTriggerFormInput:ge,nTriggerFormChange:$e}=x;S&&Re(S,$),ke&&Re(ke,$),W&&Re(W,$),X.value=$,ge(),$e()}function le($){const S=j.value.slice(0);S.splice($,1),xe(S)}function Q($){var S;if(!((S=I.value)!=null&&S.isCompositing))switch($.key){case"Enter":z()}}function z($){const S=$??B.value;if(S){const W=j.value.slice(0);W.push(e.onCreate(S)),xe(W)}w.value=!1,m.value=!0,B.value=""}function K(){z()}function te(){w.value=!0,De(()=>{var $;($=I.value)==null||$.focus(),m.value=!1})}const k=me(()=>{const{self:{inputWidth:$}}=G.value;return{"--n-input-width":$}}),M=u?Dt("dynamic-tags",void 0,k,e):void 0;return{mergedClsPrefix:s,inputInstRef:I,localizedAdd:D,inputSize:E,mergedSize:b,inputValue:B,showInput:w,inputForceFocused:m,mergedValue:j,mergedDisabled:g,triggerDisabled:re,handleInputKeyDown:Q,handleAddClick:te,handleInputBlur:K,handleCloseClick:le,handleInputConfirm:z,mergedTheme:G,cssVars:u?void 0:k,themeClass:M==null?void 0:M.themeClass,onRender:M==null?void 0:M.onRender}},render(){const{mergedTheme:e,cssVars:s,mergedClsPrefix:u,onRender:C,renderTag:b}=this;return C==null||C(),o(),P(ea,{class:H([`${u}-dynamic-tags`,this.themeClass]),size:"small",style:Ve(s),theme:e.peers.Space,themeOverrides:e.peerOverrides.Space,itemStyle:"display: flex;"},{default:()=>{const{mergedTheme:O,tagClass:x,tagStyle:g,type:B,round:w,mergedSize:m,color:I,closable:G,mergedDisabled:X,showInput:q,inputValue:j,inputClass:D,inputStyle:E,inputSize:re,inputForceFocused:xe,triggerDisabled:le,handleInputKeyDown:Q,handleInputBlur:z,handleAddClick:K,handleCloseClick:te,handleInputConfirm:k,$slots:M}=this;return this.mergedValue.map(($,S)=>b?b($,S):(o(),P(ct,{key:S,theme:O.peers.Tag,themeOverrides:O.peerOverrides.Tag,class:H(x),style:Ve(g),type:B,round:w,size:m,color:I,closable:G,disabled:X,onClose:()=>{te(S)}},{default:()=>typeof $=="string"?$:$.label},1032,["theme","themeOverrides","class","style","type","round","size","color","closable","disabled","onClose"]))).concat(q?M.input?M.input({submit:k,deactivate:z}):(o(),P(qe,Xe({key:2,placeholder:"",size:re,style:E,class:D,autosize:!0},this.inputProps,{ref:"inputInstRef",value:j,onUpdateValue:$=>{this.inputValue=$},theme:O.peers.Input,themeOverrides:O.peerOverrides.Input,onKeydown:Q,onBlur:z,internalForceFocus:xe}),null,16,["size","style","class","value","onUpdateValue","theme","themeOverrides","onKeydown","onBlur","internalForceFocus"])):M.trigger?M.trigger({activate:K,disabled:le}):(o(),P(Ee,{key:3,dashed:!0,disabled:le,theme:O.peers.Button,themeOverrides:O.peerOverrides.Button,size:re,onClick:K},{icon:()=>(o(),P(Ye,{clsPrefix:u},{default:()=>(o(),P(vt))},1032,["clsPrefix"]))},1032,["disabled","theme","themeOverrides","size","onClick"])))}},1032,["class","style","theme","themeOverrides"])}});function Ta(e){const{textColorDisabled:s}=e;return{iconColorDisabled:s}}const Ra=Vt({name:"InputNumber",common:Nt,peers:{Button:jt,Input:Et},self:Ta});var _a=Y([l("input-number-suffix",`
 display: inline-block;
 margin-right: 10px;
 `),l("input-number-prefix",`
 display: inline-block;
 margin-left: 10px;
 `)]);function za(e){return e==null||typeof e=="string"&&e.trim()===""?null:Number(e)}function Pa(e){return e.includes(".")&&(/^(-)?\d+.*(\.|0)$/.test(e)||/^-?\d*$/.test(e))||e==="-"||e==="-0"}function st(e){return e==null?!0:!Number.isNaN(e)}function zt(e,s){return typeof e!="number"?"":s===void 0?String(e):e.toFixed(s)}function lt(e){if(e===null)return null;if(typeof e=="number")return e;{const s=Number(e);return Number.isNaN(s)?null:s}}const Pt=800,Ot=100,Oa={...Je.props,autofocus:Boolean,loading:{type:Boolean,default:void 0},placeholder:String,defaultValue:{type:Number,default:null},value:Number,step:{type:[Number,String],default:1},min:[Number,String],max:[Number,String],size:String,disabled:{type:Boolean,default:void 0},validator:Function,bordered:{type:Boolean,default:void 0},showButton:{type:Boolean,default:!0},buttonPlacement:{type:String,default:"right"},inputProps:Object,readonly:Boolean,clearable:Boolean,keyboard:{type:Object,default:{}},updateValueOnInput:{type:Boolean,default:!0},round:{type:Boolean,default:void 0},parse:Function,format:Function,precision:Number,status:String,"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onFocus:[Function,Array],onBlur:[Function,Array],onClear:[Function,Array],onChange:[Function,Array]};var $a=je({name:"InputNumber",props:Oa,slots:Object,setup(e){const{mergedBorderedRef:s,mergedClsPrefixRef:u,mergedRtlRef:C,mergedComponentPropsRef:b}=bt(e),O=Je("InputNumber","-input-number",_a,Ra,e,u),{localeRef:x}=Ht("InputNumber"),g=Ft(e,{mergedSize:a=>{var V,J;const{size:f}=e;if(f)return f;const{mergedSize:p}=a||{};if(p!=null&&p.value)return p.value;const U=(J=(V=b==null?void 0:b.value)==null?void 0:V.InputNumber)==null?void 0:J.size;return U||"medium"}}),{mergedSizeRef:B,mergedDisabledRef:w,mergedStatusRef:m}=g,I=L(null),G=L(null),X=L(null),q=L(e.defaultValue),j=ze(e,"value"),D=pt(j,q),E=L(""),re=a=>{const f=String(a).split(".")[1];return f?f.length:0},xe=a=>{const f=[e.min,e.max,e.step,a].map(p=>p===void 0?0:re(p));return Math.max(...f)},le=Fe(()=>{const{placeholder:a}=e;return a!==void 0?a:x.value.placeholder}),Q=Fe(()=>{const a=lt(e.step);return a!==null?a===0?1:Math.abs(a):1}),z=Fe(()=>{const a=lt(e.min);return a!==null?a:null}),K=Fe(()=>{const a=lt(e.max);return a!==null?a:null}),te=()=>{const{value:a}=D;if(st(a)){const{format:f,precision:p}=e;f?E.value=f(a):a===null||p===void 0||re(a)>p?E.value=zt(a,void 0):E.value=zt(a,p)}else E.value=String(a)};te();const k=a=>{const{value:f}=D;if(a===f){te();return}const{"onUpdate:value":p,onUpdateValue:U,onChange:V}=e,{nTriggerFormInput:J,nTriggerFormChange:he}=g;V&&Re(V,a),U&&Re(U,a),p&&Re(p,a),q.value=a,J(),he()},M=({offset:a,doUpdateIfValid:f,fixPrecision:p,isInputing:U})=>{const{value:V}=E;if(U&&Pa(V))return!1;const J=(e.parse||za)(V);if(J===null)return f&&k(null),null;if(st(J)){const he=re(J),{precision:pe}=e;if(pe!==void 0&&pe<he&&!p)return!1;let Oe=Number.parseFloat((J+a).toFixed(pe??xe(J)));if(st(Oe)){const{value:Ie}=K,{value:Ke}=z;if(Ie!==null&&Oe>Ie){if(!f||U)return!1;Oe=Ie}if(Ke!==null&&Oe<Ke){if(!f||U)return!1;Oe=Ke}return e.validator&&!e.validator(Oe)?!1:(f&&k(Oe),Oe)}}return!1},$=Fe(()=>M({offset:0,doUpdateIfValid:!1,isInputing:!1,fixPrecision:!1})===!1),S=Fe(()=>{const{value:a}=D;if(e.validator&&a===null)return!1;const{value:f}=Q;return M({offset:-f,doUpdateIfValid:!1,isInputing:!1,fixPrecision:!1})!==!1}),W=Fe(()=>{const{value:a}=D;if(e.validator&&a===null)return!1;const{value:f}=Q;return M({offset:+f,doUpdateIfValid:!1,isInputing:!1,fixPrecision:!1})!==!1});function ke(a){const{onFocus:f}=e,{nTriggerFormFocus:p}=g;f&&Re(f,a),p()}function ge(a){var V,J;if(a.target===((V=I.value)==null?void 0:V.wrapperElRef))return;const f=M({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0});if(f!==!1){const he=(J=I.value)==null?void 0:J.inputElRef;he&&(he.value=String(f||"")),D.value===f&&te()}else te();const{onBlur:p}=e,{nTriggerFormBlur:U}=g;p&&Re(p,a),U(),De(()=>{te()})}function $e(a){const{onClear:f}=e;f&&Re(f,a)}function we(){const{value:a}=W;if(!a){d();return}const{value:f}=D;if(f===null)e.validator||k(We());else{const{value:p}=Q;M({offset:p,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})}}function ue(){const{value:a}=S;if(!a){i();return}const{value:f}=D;if(f===null)e.validator||k(We());else{const{value:p}=Q;M({offset:-p,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})}}const Ge=ke,Me=ge;function We(){if(e.validator)return null;const{value:a}=z,{value:f}=K;return a!==null?Math.max(0,a):f!==null?Math.min(0,f):0}function Ue(a){$e(a),k(null)}function He(a){var f,p,U;(f=X.value)!=null&&f.$el.contains(a.target)&&a.preventDefault(),(p=G.value)!=null&&p.$el.contains(a.target)&&a.preventDefault(),(U=I.value)==null||U.activate()}let Pe=null,Ae=null,Le=null;function i(){Le&&(window.clearTimeout(Le),Le=null),Pe&&(window.clearInterval(Pe),Pe=null)}let n=null;function d(){n&&(window.clearTimeout(n),n=null),Ae&&(window.clearInterval(Ae),Ae=null)}function v(){i(),Le=window.setTimeout(()=>{Pe=window.setInterval(()=>{ue()},Ot)},Pt),ht("mouseup",document,i,{once:!0})}function R(){d(),n=window.setTimeout(()=>{Ae=window.setInterval(()=>{we()},Ot)},Pt),ht("mouseup",document,d,{once:!0})}const h=()=>{Ae||we()},A=()=>{Pe||ue()};function be(a){var f,p;if(a.key==="Enter"){if(a.target===((f=I.value)==null?void 0:f.wrapperElRef))return;M({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})!==!1&&((p=I.value)==null||p.deactivate())}else if(a.key==="ArrowUp"){if(!W.value||e.keyboard.ArrowUp===!1)return;a.preventDefault(),M({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})!==!1&&we()}else if(a.key==="ArrowDown"){if(!S.value||e.keyboard.ArrowDown===!1)return;a.preventDefault(),M({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})!==!1&&ue()}}function oe(a){E.value=a,e.updateValueOnInput&&!e.format&&!e.parse&&e.precision===void 0&&M({offset:0,doUpdateIfValid:!0,isInputing:!0,fixPrecision:!1})}Ne(D,()=>{te()});const Se={focus:()=>{var a;return(a=I.value)==null?void 0:a.focus()},blur:()=>{var a;return(a=I.value)==null?void 0:a.blur()},select:()=>{var a;return(a=I.value)==null?void 0:a.select()}},ce=Mt("InputNumber",C,u);return{...Se,rtlEnabled:ce,inputInstRef:I,minusButtonInstRef:G,addButtonInstRef:X,mergedClsPrefix:u,mergedBordered:s,uncontrolledValue:q,mergedValue:D,mergedPlaceholder:le,displayedValueInvalid:$,mergedSize:B,mergedDisabled:w,displayedValue:E,addable:W,minusable:S,mergedStatus:m,handleFocus:Ge,handleBlur:Me,handleClear:Ue,handleMouseDown:He,handleAddClick:h,handleMinusClick:A,handleAddMousedown:R,handleMinusMousedown:v,handleKeyDown:be,handleUpdateDisplayedValue:oe,mergedTheme:O,inputThemeOverrides:{paddingSmall:"0 8px 0 10px",paddingMedium:"0 8px 0 12px",paddingLarge:"0 8px 0 14px"},buttonThemeOverrides:me(()=>{const{self:{iconColorDisabled:a}}=O.value,[f,p,U,V]=wn(a);return{textColorTextDisabled:`rgb(${f}, ${p}, ${U})`,opacityDisabled:`${V}`}})}},render(){const{mergedClsPrefix:e,$slots:s}=this,u=()=>(o(),P(xt,{text:!0,disabled:!this.minusable||this.mergedDisabled||this.readonly,focusable:!1,theme:this.mergedTheme.peers.Button,themeOverrides:this.mergedTheme.peerOverrides.Button,builtinThemeOverrides:this.buttonThemeOverrides,onClick:this.handleMinusClick,onMousedown:this.handleMinusMousedown,ref:"minusButtonInstRef"},{icon:()=>yt(s["minus-icon"],()=>[(o(),P(Ye,{clsPrefix:e},{default:()=>(o(),P(ya))},1032,["clsPrefix"]))])},1032,["disabled","theme","themeOverrides","builtinThemeOverrides","onClick","onMousedown"])),C=()=>(o(),P(xt,{text:!0,disabled:!this.addable||this.mergedDisabled||this.readonly,focusable:!1,theme:this.mergedTheme.peers.Button,themeOverrides:this.mergedTheme.peerOverrides.Button,builtinThemeOverrides:this.buttonThemeOverrides,onClick:this.handleAddClick,onMousedown:this.handleAddMousedown,ref:"addButtonInstRef"},{icon:()=>yt(s["add-icon"],()=>[(o(),P(Ye,{clsPrefix:e},{default:()=>(o(),P(vt))},1032,["clsPrefix"]))])},1032,["disabled","theme","themeOverrides","builtinThemeOverrides","onClick","onMousedown"]));return o(),y("div",{class:H([`${e}-input-number`,this.rtlEnabled&&`${e}-input-number--rtl`])},[(o(),P(qe,{ref:"inputInstRef",autofocus:this.autofocus,status:this.mergedStatus,bordered:this.mergedBordered,loading:this.loading,value:this.displayedValue,onUpdateValue:this.handleUpdateDisplayedValue,theme:this.mergedTheme.peers.Input,themeOverrides:this.mergedTheme.peerOverrides.Input,builtinThemeOverrides:this.inputThemeOverrides,size:this.mergedSize,placeholder:this.mergedPlaceholder,disabled:this.mergedDisabled,readonly:this.readonly,round:this.round,textDecoration:this.displayedValueInvalid?"line-through":void 0,onFocus:this.handleFocus,onBlur:this.handleBlur,onKeydown:this.handleKeyDown,onMousedown:this.handleMouseDown,onClear:this.handleClear,clearable:this.clearable,inputProps:this.inputProps,internalLoadingBeforeSuffix:!0},{prefix:()=>{var b;return this.showButton&&this.buttonPlacement==="both"?[u(),nt(s.prefix,O=>O?(o(),y("span",{key:1,class:H(`${e}-input-number-prefix`)},[F(()=>O)],2)):null)]:(b=s.prefix)==null?void 0:b.call(s)},suffix:()=>{var b;return this.showButton?[nt(s.suffix,O=>O?(o(),y("span",{key:2,class:H(`${e}-input-number-suffix`)},[F(()=>O)],2)):null),this.buttonPlacement==="right"?u():null,C()]:(b=s.suffix)==null?void 0:b.call(s)}},1032,["autofocus","status","bordered","loading","value","onUpdateValue","theme","themeOverrides","builtinThemeOverrides","size","placeholder","disabled","readonly","round","textDecoration","onFocus","onBlur","onKeydown","onMousedown","onClear","clearable","inputProps"]))],2)}});const mt=Sn("n-tabs"),Kt={tab:[String,Number,Object,Function],name:{type:[String,Number],required:!0},disabled:Boolean,displayDirective:{type:String,default:"if"},closable:{type:Boolean,default:void 0},tabProps:Object,label:[String,Number,Object,Function]};var Ia=je({__TAB_PANE__:!0,name:"TabPane",alias:["TabPanel"],props:Kt,slots:Object,setup(e){const s=Wt(mt,null);return s||Cn("tab-pane","`n-tab-pane` must be placed inside `n-tabs`."),{style:s.paneStyleRef,class:s.paneClassRef,mergedClsPrefix:s.mergedClsPrefixRef}},render(){return o(),y("div",{class:H([`${this.mergedClsPrefix}-tab-pane`,this.class]),style:Ve(this.style)},[F(()=>{var e,s;return(s=(e=this.$slots).default)==null?void 0:s.call(e)})],6)}});const Ba=["data-name","data-disabled"],Aa={internalLeftPadded:Boolean,internalAddable:Boolean,internalCreatedByPane:Boolean,...Rn(Kt,["displayDirective"])};var ft=je({__TAB__:!0,inheritAttrs:!1,name:"Tab",props:Aa,setup(e){const{mergedClsPrefixRef:s,valueRef:u,typeRef:C,closableRef:b,tabStyleRef:O,addTabStyleRef:x,tabClassRef:g,addTabClassRef:B,tabChangeIdRef:w,onBeforeLeaveRef:m,triggerRef:I,handleAdd:G,activateTab:X,handleClose:q}=Wt(mt);return{trigger:I,mergedClosable:me(()=>{if(e.internalAddable)return!1;const{closable:j}=e;return j===void 0?b.value:j}),style:O,addStyle:x,tabClass:g,addTabClass:B,clsPrefix:s,value:u,type:C,handleClose(j){j.stopPropagation(),!e.disabled&&q(e.name)},activateTab(){if(e.disabled)return;if(e.internalAddable){G();return}const{name:j}=e,D=++w.id;if(j!==u.value){const{value:E}=m;E?Promise.resolve(E(e.name,u.value)).then(re=>{re&&w.id===D&&X(j)}):X(j)}}}},render(){const{internalAddable:e,clsPrefix:s,name:u,disabled:C,label:b,tab:O,value:x,mergedClosable:g,trigger:B,$slots:{default:w}}=this,m=b??O;return o(),y("div",{class:H(`${s}-tabs-tab-wrapper`)},[this.internalLeftPadded?(o(),y("div",{key:0,class:H(`${s}-tabs-tab-pad`)},null,2)):F(()=>null),(o(),y("div",Xe({key:u,"data-name":u,"data-disabled":C?!0:void 0},Xe({class:[`${s}-tabs-tab`,x===u&&`${s}-tabs-tab--active`,C&&`${s}-tabs-tab--disabled`,g&&`${s}-tabs-tab--closable`,e&&`${s}-tabs-tab--addable`,e?this.addTabClass:this.tabClass],onClick:B==="click"?this.activateTab:void 0,onMouseenter:B==="hover"?this.activateTab:void 0,style:e?this.addStyle:this.style},this.internalCreatedByPane?this.tabProps||{}:this.$attrs)),[N("span",{class:H(`${s}-tabs-tab__label`)},[e?(o(),y(ae,{key:0},[N("div",{class:H(`${s}-tabs-tab__height-placeholder`)}," ",2),(o(),P(Ye,{clsPrefix:s},{default:()=>(o(),P(vt))},1032,["clsPrefix"]))],64)):(o(),y(ae,{key:1},[w?(o(),y(ae,{key:0},[F(()=>w())],64)):(o(),y(ae,{key:1},[typeof m=="object"?(o(),y(ae,{key:0},[F(()=>m)],64)):(o(),y(ae,{key:1},[F(()=>kn(m??u))],64))],64))],64))],2),g&&this.type==="card"?(o(),P(Tn,{key:0,clsPrefix:s,class:H(`${s}-tabs-tab__close`),onClick:this.handleClose,disabled:C},null,8,["clsPrefix","class","onClick","disabled"])):F(()=>null)],16,Ba))],2)}}),La=l("tabs",`
 box-sizing: border-box;
 width: 100%;
 display: flex;
 flex-direction: column;
 transition:
 background-color .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
`,[Y("&.transition-disabled",[l("tabs-tab",`
 transition: none !important;
 `),l("tabs-nav-scroll-content",`
 transition: none !important;
 `),l("tabs-tab-pad",`
 transition: none !important;
 `)]),T("segment-type",[l("tabs-rail",[Y("&.transition-disabled",[l("tabs-capsule",`
 transition: none;
 `)])])]),T("top",[l("tab-pane",`
 padding: var(--n-pane-padding-top) var(--n-pane-padding-right) var(--n-pane-padding-bottom) var(--n-pane-padding-left);
 `)]),T("left",[l("tab-pane",`
 padding: var(--n-pane-padding-right) var(--n-pane-padding-bottom) var(--n-pane-padding-left) var(--n-pane-padding-top);
 `)]),T("left, right",`
 flex-direction: row;
 `,[l("tabs-bar",`
 width: 2px;
 right: 0;
 transition:
 top .2s var(--n-bezier),
 max-height .2s var(--n-bezier),
 background-color .3s var(--n-bezier);
 `),l("tabs-tab",`
 padding: var(--n-tab-padding-vertical); 
 `)]),T("right",`
 flex-direction: row-reverse;
 `,[l("tab-pane",`
 padding: var(--n-pane-padding-left) var(--n-pane-padding-top) var(--n-pane-padding-right) var(--n-pane-padding-bottom);
 `),l("tabs-bar",`
 left: 0;
 `)]),T("bottom",`
 flex-direction: column-reverse;
 justify-content: flex-end;
 `,[l("tab-pane",`
 padding: var(--n-pane-padding-bottom) var(--n-pane-padding-right) var(--n-pane-padding-top) var(--n-pane-padding-left);
 `),l("tabs-bar",`
 top: 0;
 `)]),l("tabs-rail",`
 position: relative;
 padding: 3px;
 border-radius: var(--n-tab-border-radius);
 width: 100%;
 background-color: var(--n-color-segment);
 transition: background-color .3s var(--n-bezier);
 display: flex;
 align-items: center;
 `,[l("tabs-capsule",`
 border-radius: var(--n-tab-border-radius);
 position: absolute;
 left: 0;
 top: 0;
 pointer-events: none;
 background-color: var(--n-tab-color-segment);
 box-shadow: 0 1px 3px 0 rgba(0, 0, 0, .08);
 transition: transform 0.3s var(--n-bezier);
 `),l("tabs-tab-wrapper",`
 flex-basis: 0;
 flex-grow: 1;
 display: flex;
 align-items: center;
 justify-content: center;
 `,[l("tabs-tab",`
 overflow: hidden;
 border-radius: var(--n-tab-border-radius);
 width: 100%;
 display: flex;
 align-items: center;
 justify-content: center;
 `,[T("active",`
 font-weight: var(--n-font-weight-strong);
 color: var(--n-tab-text-color-active);
 `),Y("&:hover",`
 color: var(--n-tab-text-color-hover);
 `)])])]),T("flex",[l("tabs-nav",`
 width: 100%;
 position: relative;
 `,[l("tabs-wrapper",`
 width: 100%;
 `,[l("tabs-tab",`
 margin-right: 0;
 `)])])]),l("tabs-nav",`
 box-sizing: border-box;
 line-height: 1.5;
 display: flex;
 transition: border-color .3s var(--n-bezier);
 `,[ve("prefix, suffix",`
 display: flex;
 align-items: center;
 `),ve("prefix","padding-right: 16px;"),ve("suffix","padding-left: 16px;")]),T("top, bottom",[Y(">",[l("tabs-nav",[l("tabs-nav-scroll-wrapper",[Y("&::before",`
 top: 0;
 bottom: 0;
 left: 0;
 width: 20px;
 `),Y("&::after",`
 top: 0;
 bottom: 0;
 right: 0;
 width: 20px;
 `),T("shadow-start",[Y("&::before",`
 box-shadow: inset 10px 0 8px -8px rgba(0, 0, 0, .12);
 `)]),T("shadow-end",[Y("&::after",`
 box-shadow: inset -10px 0 8px -8px rgba(0, 0, 0, .12);
 `)])])])])]),T("left, right",[l("tabs-nav-scroll-content",`
 flex-direction: column;
 `),Y(">",[l("tabs-nav",[l("tabs-nav-scroll-wrapper",[Y("&::before",`
 top: 0;
 left: 0;
 right: 0;
 height: 20px;
 `),Y("&::after",`
 bottom: 0;
 left: 0;
 right: 0;
 height: 20px;
 `),T("shadow-start",[Y("&::before",`
 box-shadow: inset 0 10px 8px -8px rgba(0, 0, 0, .12);
 `)]),T("shadow-end",[Y("&::after",`
 box-shadow: inset 0 -10px 8px -8px rgba(0, 0, 0, .12);
 `)])])])])]),l("tabs-nav-scroll-wrapper",`
 flex: 1;
 position: relative;
 overflow: hidden;
 `,[l("tabs-nav-y-scroll",`
 height: 100%;
 width: 100%;
 overflow-y: auto; 
 scrollbar-width: none;
 `,[Y("&::-webkit-scrollbar, &::-webkit-scrollbar-track-piece, &::-webkit-scrollbar-thumb",`
 width: 0;
 height: 0;
 display: none;
 `)]),Y("&::before, &::after",`
 transition: box-shadow .3s var(--n-bezier);
 pointer-events: none;
 content: "";
 position: absolute;
 z-index: 1;
 `),Y("&.transition-disabled",[Y("&::before, &::after",`
 transition: none;
 `)])]),l("tabs-nav-scroll-content",`
 display: flex;
 position: relative;
 min-width: 100%;
 min-height: 100%;
 width: fit-content;
 box-sizing: border-box;
 `),l("tabs-wrapper",`
 display: inline-flex;
 flex-wrap: nowrap;
 position: relative;
 `),l("tabs-tab-wrapper",`
 display: flex;
 flex-wrap: nowrap;
 flex-shrink: 0;
 flex-grow: 0;
 `),l("tabs-tab",`
 cursor: pointer;
 white-space: nowrap;
 flex-wrap: nowrap;
 display: inline-flex;
 align-items: center;
 color: var(--n-tab-text-color);
 font-size: var(--n-tab-font-size);
 background-clip: padding-box;
 padding: var(--n-tab-padding);
 transition:
 box-shadow .3s var(--n-bezier),
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
 `,[T("disabled",{cursor:"not-allowed"}),ve("close",`
 margin-inline-start: 6px;
 transition:
 background-color .3s var(--n-bezier),
 color .3s var(--n-bezier);
 `),ve("label",`
 display: flex;
 align-items: center;
 z-index: 1;
 `)]),l("tabs-bar",`
 position: absolute;
 bottom: 0;
 height: 2px;
 border-radius: 1px;
 background-color: var(--n-bar-color);
 transition:
 left .2s var(--n-bezier),
 max-width .2s var(--n-bezier),
 opacity .3s var(--n-bezier),
 background-color .3s var(--n-bezier);
 `,[Y("&.transition-disabled",`
 transition: none;
 `),T("disabled",`
 background-color: var(--n-tab-text-color-disabled)
 `)]),l("tabs-pane-wrapper",`
 position: relative;
 overflow: hidden;
 transition: max-height .2s var(--n-bezier);
 `),l("tab-pane",`
 color: var(--n-pane-text-color);
 width: 100%;
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier),
 opacity .2s var(--n-bezier);
 left: 0;
 right: 0;
 top: 0;
 `,[Y("&.next-transition-leave-active, &.prev-transition-leave-active, &.next-transition-enter-active, &.prev-transition-enter-active",`
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier),
 transform .2s var(--n-bezier),
 opacity .2s var(--n-bezier);
 `),Y("&.next-transition-leave-active, &.prev-transition-leave-active",`
 position: absolute;
 `),Y("&.next-transition-enter-from, &.prev-transition-leave-to",`
 transform: translateX(32px);
 opacity: 0;
 `),Y("&.next-transition-leave-to, &.prev-transition-enter-from",`
 transform: translateX(-32px);
 opacity: 0;
 `),Y("&.next-transition-leave-from, &.next-transition-enter-to, &.prev-transition-leave-from, &.prev-transition-enter-to",`
 transform: translateX(0);
 opacity: 1;
 `)]),l("tabs-tab-pad",`
 box-sizing: border-box;
 width: var(--n-tab-gap);
 flex-grow: 0;
 flex-shrink: 0;
 `),T("line-type, bar-type",[l("tabs-tab",`
 font-weight: var(--n-tab-font-weight);
 box-sizing: border-box;
 vertical-align: bottom;
 `,[Y("&:hover",{color:"var(--n-tab-text-color-hover)"}),T("active",`
 color: var(--n-tab-text-color-active);
 font-weight: var(--n-tab-font-weight-active);
 `),T("disabled",{color:"var(--n-tab-text-color-disabled)"})])]),l("tabs-nav",[ve("prefix, suffix",`
 border-color: var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-color: var(--n-tab-border-color);
 `),T("line-type",[T("top",[ve("prefix, suffix",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),l("tabs-bar",`
 bottom: -1px;
 `)]),T("left",[ve("prefix, suffix",`
 border-right: 1px solid var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-right: 1px solid var(--n-tab-border-color);
 `),l("tabs-bar",`
 right: -1px;
 `)]),T("right",[ve("prefix, suffix",`
 border-left: 1px solid var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-left: 1px solid var(--n-tab-border-color);
 `),l("tabs-bar",`
 left: -1px;
 `)]),T("bottom",[ve("prefix, suffix",`
 border-top: 1px solid var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-top: 1px solid var(--n-tab-border-color);
 `),l("tabs-bar",`
 top: -1px;
 `)]),ve("prefix, suffix",`
 transition: border-color .3s var(--n-bezier);
 `),l("tabs-nav-scroll-content",`
 transition: border-color .3s var(--n-bezier);
 `),l("tabs-bar",`
 border-radius: 0;
 `)]),T("card-type",[ve("prefix, suffix",`
 transition: border-color .3s var(--n-bezier);
 `),l("tabs-pad",`
 flex-grow: 1;
 transition: border-color .3s var(--n-bezier);
 `),l("tabs-tab-pad",`
 transition: border-color .3s var(--n-bezier);
 `),l("tabs-tab",`
 font-weight: var(--n-tab-font-weight);
 border: 1px solid var(--n-tab-border-color);
 background-color: var(--n-tab-color);
 box-sizing: border-box;
 position: relative;
 vertical-align: bottom;
 display: flex;
 justify-content: space-between;
 font-size: var(--n-tab-font-size);
 color: var(--n-tab-text-color);
 `,[T("addable",`
 padding-left: 8px;
 padding-right: 8px;
 font-size: 16px;
 justify-content: center;
 `,[ve("height-placeholder",`
 width: 0;
 font-size: var(--n-tab-font-size);
 `),_n("disabled",[Y("&:hover",`
 color: var(--n-tab-text-color-hover);
 `)])]),T("closable","padding-inline-end: 8px;"),T("active",`
 background-color: #0000;
 font-weight: var(--n-tab-font-weight-active);
 color: var(--n-tab-text-color-active);
 `),T("disabled","color: var(--n-tab-text-color-disabled);")])]),T("left, right",`
 flex-direction: column; 
 `,[ve("prefix, suffix",`
 padding: var(--n-tab-padding-vertical);
 `),l("tabs-wrapper",`
 flex-direction: column;
 `),l("tabs-tab-wrapper",`
 flex-direction: column;
 `,[l("tabs-tab-pad",`
 height: var(--n-tab-gap-vertical);
 width: 100%;
 `)])]),T("top",[T("card-type",[l("tabs-scroll-padding","border-bottom: 1px solid var(--n-tab-border-color);"),ve("prefix, suffix",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),l("tabs-tab",`
 border-top-left-radius: var(--n-tab-border-radius);
 border-top-right-radius: var(--n-tab-border-radius);
 `,[T("active",`
 border-bottom: 1px solid #0000;
 `)]),l("tabs-tab-pad",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),l("tabs-pad",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `)])]),T("left",[T("card-type",[l("tabs-scroll-padding","border-right: 1px solid var(--n-tab-border-color);"),ve("prefix, suffix",`
 border-right: 1px solid var(--n-tab-border-color);
 `),l("tabs-tab",`
 border-top-left-radius: var(--n-tab-border-radius);
 border-bottom-left-radius: var(--n-tab-border-radius);
 `,[T("active",`
 border-right: 1px solid #0000;
 `)]),l("tabs-tab-pad",`
 border-right: 1px solid var(--n-tab-border-color);
 `),l("tabs-pad",`
 border-right: 1px solid var(--n-tab-border-color);
 `)])]),T("right",[T("card-type",[l("tabs-scroll-padding","border-left: 1px solid var(--n-tab-border-color);"),ve("prefix, suffix",`
 border-left: 1px solid var(--n-tab-border-color);
 `),l("tabs-tab",`
 border-top-right-radius: var(--n-tab-border-radius);
 border-bottom-right-radius: var(--n-tab-border-radius);
 `,[T("active",`
 border-left: 1px solid #0000;
 `)]),l("tabs-tab-pad",`
 border-left: 1px solid var(--n-tab-border-color);
 `),l("tabs-pad",`
 border-left: 1px solid var(--n-tab-border-color);
 `)])]),T("bottom",[T("card-type",[l("tabs-scroll-padding","border-top: 1px solid var(--n-tab-border-color);"),ve("prefix, suffix",`
 border-top: 1px solid var(--n-tab-border-color);
 `),l("tabs-tab",`
 border-bottom-left-radius: var(--n-tab-border-radius);
 border-bottom-right-radius: var(--n-tab-border-radius);
 `,[T("active",`
 border-top: 1px solid #0000;
 `)]),l("tabs-tab-pad",`
 border-top: 1px solid var(--n-tab-border-color);
 `),l("tabs-pad",`
 border-top: 1px solid var(--n-tab-border-color);
 `)])])]),l("tabs-scroll-button",[T("start",`
 padding-left: 10px;
 padding-right: 6px;
 `),T("end",`
 padding-right: 10px;
 padding-left: 6px;
 `),T("up",`
 padding-bottom: 10px;
 `),T("down",`
 padding-top: 10px;
 `)])]),$t=je({name:"TabsButton",props:{type:{type:String,default:"next"},mergedClsPrefix:{type:String,required:!0},vertical:Boolean,disabled:Boolean,rtl:Boolean,theme:Object,themeOverrides:Object,onClick:Function},setup(e){return{handleClick:()=>{var u;e.disabled||(u=e.onClick)==null||u.call(e,e.type)}}},render(){const{mergedClsPrefix:e,disabled:s,type:u,vertical:C,rtl:b,theme:O,themeOverrides:x,handleClick:g}=this,B=u==="next",w=C?B:b?!B:B;return o(),P(Ee,{text:!0,disabled:s,size:"small",theme:O,themeOverrides:x,onClick:g,class:H([`${e}-tabs-scroll-button`,!C&&u==="prev"&&`${e}-tabs-scroll-button--start`,!C&&u==="next"&&`${e}-tabs-scroll-button--end`,C&&u==="prev"&&`${e}-tabs-scroll-button--up`,C&&u==="next"&&`${e}-tabs-scroll-button--down`])},{icon:()=>(o(),P(Ye,{clsPrefix:e,style:Ve(C?{transform:"rotate(90deg)"}:void 0)},{default:()=>w?(o(),P(na,{key:1})):(o(),P(ta,{key:2}))},1032,["clsPrefix","style"]))},1032,["disabled","theme","themeOverrides","onClick","class"])}});const dt=ma,Va={...Je.props,value:[String,Number],defaultValue:[String,Number],trigger:{type:String,default:"click"},type:{type:String,default:"bar"},closable:Boolean,justifyContent:String,size:String,placement:{type:String,default:"top"},tabStyle:[String,Object],tabClass:String,addTabStyle:[String,Object],addTabClass:String,barWidth:Number,paneClass:String,paneStyle:[String,Object],paneWrapperClass:String,paneWrapperStyle:[String,Object],addable:[Boolean,Object],tabsPadding:{type:Number,default:0},animated:Boolean,onBeforeLeave:Function,onAdd:Function,"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onClose:[Function,Array],labelSize:String,activeName:[String,Number],onActiveNameChange:[Function,Array],showScrollButton:Boolean,centerActiveTab:Boolean};var ja=je({name:"Tabs",props:Va,slots:Object,setup(e,{slots:s}){var Ke,gt;const{mergedClsPrefixRef:u,inlineThemeDisabled:C,mergedComponentPropsRef:b,mergedRtlRef:O}=bt(e),x=Mt("Tabs",O,u),g=me(()=>{const{placement:t}=e;return t==="start"?x!=null&&x.value?"right":"left":t==="end"?x!=null&&x.value?"left":"right":t}),B=Je("Tabs","-tabs",La,zn,e,u),w=L(null),m=L(null),I=L(null),G=L(null),X=L(null),q=L(null),j=L(null),D=L(!0),E=L(!0),re=Ct(e,["labelSize","size"]),xe=me(()=>{var r,c;if(re.value)return re.value;const t=(c=(r=b==null?void 0:b.value)==null?void 0:r.Tabs)==null?void 0:c.size;return t||"medium"}),le=Ct(e,["activeName","value"]),Q=L(le.value??e.defaultValue??(s.default?(gt=(Ke=at(s.default())[0])==null?void 0:Ke.props)==null?void 0:gt.name:null)),z=pt(le,Q),K={id:0},te=me(()=>{if(!(!e.justifyContent||e.type==="card"))return{display:"flex",justifyContent:e.justifyContent}});Ne(z,()=>{K.id=0,W(),De(()=>{ge()})});function k(){var r;const{value:t}=z;return t===null?null:(r=w.value)==null?void 0:r.querySelector(`[data-name="${t}"]`)}function M(t){if(e.type==="card")return;const{value:r}=I;if(!r)return;const c=r.style.opacity==="0";if(t){const _=`${u.value}-tabs-bar--disabled`,{barWidth:Z}=e,de=g.value;if(t.dataset.disabled==="true"?r.classList.add(_):r.classList.remove(_),["top","bottom"].includes(de)){if(S(["top","maxHeight","height"]),typeof Z=="number"&&t.offsetWidth>=Z){const ne=Math.floor((t.offsetWidth-Z)/2)+t.offsetLeft;r.style.left=`${ne}px`,r.style.maxWidth=`${Z}px`}else r.style.left=`${t.offsetLeft}px`,r.style.maxWidth=`${t.offsetWidth}px`;r.style.width="8192px",c&&(r.style.transition="none"),r.offsetWidth,c&&(r.style.transition="",r.style.opacity="1")}else{if(S(["left","maxWidth","width"]),typeof Z=="number"&&t.offsetHeight>=Z){const ne=Math.floor((t.offsetHeight-Z)/2)+t.offsetTop;r.style.top=`${ne}px`,r.style.maxHeight=`${Z}px`}else r.style.top=`${t.offsetTop}px`,r.style.maxHeight=`${t.offsetHeight}px`;r.style.height="8192px",c&&(r.style.transition="none"),r.offsetHeight,c&&(r.style.transition="",r.style.opacity="1")}}}function $(){if(e.type==="card")return;const{value:t}=I;t&&(t.style.opacity="0")}function S(t){const{value:r}=I;if(r)for(const c of t)r.style[c]=""}function W(){if(e.type==="card")return;const t=k();t?M(t):$()}function ke(t,r,c,_){const Z=t.getBoundingClientRect(),de=r.getBoundingClientRect(),ne=c?"left":"top",ye=c?"right":"bottom";let Ce=0;_?Ce=(de[ne]+de[ye])/2-(Z[ne]+Z[ye])/2:de[ne]<Z[ne]?Ce=de[ne]-Z[ne]:de[ye]>Z[ye]&&(Ce=de[ye]-Z[ye]),Ce!==0&&t.scrollBy({[ne]:Ce,behavior:"smooth"})}function ge(){var c;const t=["top","bottom"].includes(g.value),r=k();if(r)if(t){const _=(c=q.value)==null?void 0:c.$el;if(!_)return;ke(_,r,t,e.centerActiveTab)}else{const{value:_}=j;if(!_)return;ke(_,r,t,e.centerActiveTab)}}const $e=L(null);let we=0,ue=null;function Ge(t){const r=$e.value;if(r){we=t.getBoundingClientRect().height;const c=`${we}px`,_=()=>{r.style.height=c,r.style.maxHeight=c};ue?(_(),ue(),ue=null):ue=_}}function Me(t){const r=$e.value;if(r){const c=t.getBoundingClientRect().height,_=()=>{document.body.offsetHeight,r.style.maxHeight=`${c}px`,r.style.height=`${Math.max(we,c)}px`};ue?(ue(),ue=null,_()):ue=_}}function We(){const t=$e.value;if(t){t.style.maxHeight="",t.style.height="";const{paneWrapperStyle:r}=e;if(typeof r=="string")t.style.cssText=r;else if(r){const{maxHeight:c,height:_}=r;c!==void 0&&(t.style.maxHeight=c),_!==void 0&&(t.style.height=_)}}}const Ue={value:[]},He=L("next");function Pe(t){const r=z.value;let c="next";for(const _ of Ue.value){if(_===r)break;if(_===t){c="prev";break}}He.value=c,Ae(t)}function Ae(t){const{onActiveNameChange:r,onUpdateValue:c,"onUpdate:value":_}=e;r&&Re(r,t),c&&Re(c,t),_&&Re(_,t),Q.value=t}function Le(t){const{onClose:r}=e;r&&Re(r,t)}function i(t){if(["top","bottom"].includes(g.value)){const{value:r}=q;if(!r)return;const c=r.$el;if(!c)return;const _=c.offsetWidth,Z=!!(x!=null&&x.value),de=t==="next"?_:-_;c.scrollBy({left:Z?-de:de,behavior:"smooth"})}else{const{value:r}=j;if(!r)return;const c=r.offsetHeight,_=t==="next"?r.scrollTop+c:r.scrollTop-c;r.scrollTo({top:_,left:0,behavior:"smooth"})}}let n=!0;function d(){const{value:t}=I;if(!t)return;n&&(n=!1);const r="transition-disabled";t.classList.add(r),W(),t.classList.remove(r)}const v=L(null);function R({transitionDisabled:t}){const r=w.value;if(!r)return;t&&r.classList.add("transition-disabled");const c=k();c&&v.value&&(v.value.style.width=`${c.offsetWidth}px`,v.value.style.height=`${c.offsetHeight}px`,v.value.style.transform=`translate(${c.offsetLeft}px, ${c.offsetTop}px)`,t&&v.value.offsetWidth),t&&r.classList.remove("transition-disabled")}Ne([z],()=>{e.type==="segment"&&De(()=>{R({transitionDisabled:!1})})}),Ut(()=>{e.type==="segment"&&R({transitionDisabled:!0})});let h=0;function A(t){var c;if(t.contentRect.width===0&&t.contentRect.height===0||h===t.contentRect.width)return;h=t.contentRect.width;const{type:r}=e;(r==="line"||r==="bar")&&(n||(c=e.justifyContent)!=null&&c.startsWith("space"))&&d(),r!=="segment"&&V(U())}const be=dt(A,64);function oe(){const{type:t}=e;t==="line"||t==="bar"?d():t==="segment"&&R({transitionDisabled:!0})}Ne([()=>e.justifyContent,()=>e.size],()=>{De(()=>{(e.type==="line"||e.type==="bar")&&d()})}),Ne([g,()=>x==null?void 0:x.value],()=>{De(()=>{oe(),V(U(),{instantly:!0})})}),Ne(()=>e.type,()=>{De(()=>{const t=m.value;t&&(t.classList.add("transition-disabled"),oe(),t.offsetWidth,t.classList.remove("transition-disabled"))})});const Se=L(!1);function ce(t){var ye;const{target:r,contentRect:{width:c,height:_}}=t,Z=r.parentElement.parentElement.offsetWidth,de=r.parentElement.parentElement.offsetHeight,ne=g.value;if(!Se.value)ne==="top"||ne==="bottom"?Z<c&&(Se.value=!0):de<_&&(Se.value=!0);else{const{value:Ce}=X;if(!Ce)return;ne==="top"||ne==="bottom"?Z-c>Ce.$el.offsetWidth&&(Se.value=!1):de-_>Ce.$el.offsetHeight&&(Se.value=!1)}V(((ye=q.value)==null?void 0:ye.$el)||null)}const a=dt(ce,64);function f(){const{onAdd:t}=e;t&&t()}const p=L(!1);function U(){var r;const t=g.value;return(t==="top"||t==="bottom"?(r=q.value)==null?void 0:r.$el:j.value)||null}function V(t,r={instantly:!1}){if(!t)return;const c=r.instantly?G.value:null;c&&c.classList.add("transition-disabled");const _=1,Z=g.value;if(Z==="top"||Z==="bottom"){const{scrollLeft:de,scrollWidth:ne,offsetWidth:ye}=t,Ce=Math.abs(de);D.value=Ce<=_,E.value=Ce+ye>=ne-_,p.value=ye<ne-_}else{const{scrollTop:de,scrollHeight:ne,offsetHeight:ye}=t;D.value=de<=_,E.value=de+ye>=ne-_,p.value=ye<ne-_}c&&(c.offsetWidth,c.classList.remove("transition-disabled"))}const J=dt(t=>{V(t.target)},64);An(mt,{triggerRef:ze(e,"trigger"),tabStyleRef:ze(e,"tabStyle"),tabClassRef:ze(e,"tabClass"),addTabStyleRef:ze(e,"addTabStyle"),addTabClassRef:ze(e,"addTabClass"),paneClassRef:ze(e,"paneClass"),paneStyleRef:ze(e,"paneStyle"),mergedClsPrefixRef:u,typeRef:ze(e,"type"),closableRef:ze(e,"closable"),valueRef:z,tabChangeIdRef:K,onBeforeLeaveRef:ze(e,"onBeforeLeave"),activateTab:Pe,handleClose:Le,handleAdd:f}),Jn(()=>{W(),ge()}),Pn(()=>{const{value:t}=G;if(!t)return;const{value:r}=u,c=`${r}-tabs-nav-scroll-wrapper--shadow-start`,_=`${r}-tabs-nav-scroll-wrapper--shadow-end`;D.value?t.classList.remove(c):t.classList.add(c),E.value?t.classList.remove(_):t.classList.add(_)});const he={syncBarPosition:()=>{W()},scrollToCurrentTab:()=>{ge()}},pe=()=>{R({transitionDisabled:!0})},Oe=me(()=>{const{value:t}=xe,{type:r}=e,c=`${t}${{card:"Card",bar:"Bar",line:"Line",segment:"Segment"}[r]}`,{self:{barColor:_,closeIconColor:Z,closeIconColorHover:de,closeIconColorPressed:ne,tabColor:ye,tabBorderColor:Ce,paneTextColor:Jt,tabFontWeight:Gt,tabBorderRadius:qt,tabFontWeightActive:Xt,colorSegment:Yt,fontWeightStrong:Qt,tabColorSegment:Zt,closeSize:en,closeIconSize:tn,closeColorHover:nn,closeColorPressed:an,closeBorderRadius:rn,[Be("panePadding",t)]:Qe,[Be("tabPadding",c)]:on,[Be("tabPaddingVertical",c)]:sn,[Be("tabGap",c)]:ln,[Be("tabGap",`${c}Vertical`)]:dn,[Be("tabTextColor",r)]:un,[Be("tabTextColorActive",r)]:cn,[Be("tabTextColorHover",r)]:fn,[Be("tabTextColorDisabled",r)]:bn,[Be("tabFontSize",t)]:pn},common:{cubicBezierEaseInOut:vn}}=B.value;return{"--n-bezier":vn,"--n-color-segment":Yt,"--n-bar-color":_,"--n-tab-font-size":pn,"--n-tab-text-color":un,"--n-tab-text-color-active":cn,"--n-tab-text-color-disabled":bn,"--n-tab-text-color-hover":fn,"--n-pane-text-color":Jt,"--n-tab-border-color":Ce,"--n-tab-border-radius":qt,"--n-close-size":en,"--n-close-icon-size":tn,"--n-close-color-hover":nn,"--n-close-color-pressed":an,"--n-close-border-radius":rn,"--n-close-icon-color":Z,"--n-close-icon-color-hover":de,"--n-close-icon-color-pressed":ne,"--n-tab-color":ye,"--n-tab-font-weight":Gt,"--n-tab-font-weight-active":Xt,"--n-tab-padding":on,"--n-tab-padding-vertical":sn,"--n-tab-gap":ln,"--n-tab-gap-vertical":dn,"--n-pane-padding-left":Ze(Qe,"left"),"--n-pane-padding-right":Ze(Qe,"right"),"--n-pane-padding-top":Ze(Qe,"top"),"--n-pane-padding-bottom":Ze(Qe,"bottom"),"--n-font-weight-strong":Qt,"--n-tab-color-segment":Zt}}),Ie=C?Dt("tabs",me(()=>`${xe.value[0]}${e.type[0]}`),Oe,e):void 0;return{mergedClsPrefix:u,mergedValue:z,renderedNames:new Set,segmentCapsuleElRef:v,tabsPaneWrapperRef:$e,tabsElRef:w,selfElRef:m,barElRef:I,addTabInstRef:X,xScrollInstRef:q,scrollWrapperElRef:G,addTabFixed:Se,tabWrapperStyle:te,handleNavResize:be,mergedSize:xe,handleScroll:J,handleTabsResize:a,cssVars:C?void 0:Oe,themeClass:Ie==null?void 0:Ie.themeClass,animationDirection:He,renderNameListRef:Ue,yScrollElRef:j,handleSegmentResize:pe,onAnimationBeforeLeave:Ge,onAnimationEnter:Me,onAnimationAfterEnter:We,onRender:Ie==null?void 0:Ie.onRender,startReachedRef:D,endReachedRef:E,isOverflow:p,handleButtonClick:i,mergedTheme:B,rtlEnabled:x,mergedPlacement:g,...he}},render(){const{mergedClsPrefix:e,type:s,mergedPlacement:u,addTabFixed:C,addable:b,mergedSize:O,renderNameListRef:x,onRender:g,paneWrapperClass:B,paneWrapperStyle:w,startReachedRef:m,endReachedRef:I,isOverflow:G,showScrollButton:X,handleButtonClick:q,mergedTheme:j,rtlEnabled:D,$slots:{default:E,prefix:re,suffix:xe}}=this;g==null||g();const le=E?at(E()).filter(S=>S.type.__TAB_PANE__===!0):[],Q=E?at(E()).filter(S=>S.type.__TAB__===!0):[],z=!Q.length,K=s==="card",te=s==="segment",k=!K&&!te&&this.justifyContent;x.value=[];const M=()=>{const S=(o(),y("div",{style:Ve(this.tabWrapperStyle),class:H(`${e}-tabs-wrapper`)},[k?F(()=>null):(o(),y("div",{key:1,class:H(`${e}-tabs-scroll-padding`),style:Ve(u==="top"||u==="bottom"?{width:`${this.tabsPadding}px`}:{height:`${this.tabsPadding}px`})},null,6)),z?(o(),y(ae,{key:2},[F(()=>le.map((W,ke)=>(x.value.push(W.props.name),ut((o(),P(ft,Xe(W.props,{internalCreatedByPane:!0,internalLeftPadded:ke!==0&&(!k||k==="center"||k==="start"||k==="end")}),wt(W.children?{default:W.children.tab}:void 0),1040,["internalLeftPadded"]))))))],64)):(o(),y(ae,{key:3},[F(()=>Q.map((W,ke)=>(x.value.push(W.props.name),ut(ke!==0&&!k?At(W):W))))],64)),!C&&b&&K?(o(),y(ae,{key:4},[F(()=>Bt(b,(z?le.length:Q.length)!==0))],64)):F(()=>null),k?F(()=>null):(o(),y("div",{key:7,class:H(`${e}-tabs-scroll-padding`),style:Ve({width:`${this.tabsPadding}px`})},null,6)),K?F(()=>null):(o(),y("div",{key:9,ref:"barElRef",class:H(`${e}-tabs-bar`)},null,2))],6));return o(),y("div",{ref:"tabsElRef",class:H(`${e}-tabs-nav-scroll-content`)},[K&&b?(o(),P(rt,{key:0,onResize:this.handleTabsResize},{default:()=>S},1032,["onResize"])):(o(),y(ae,{key:1},[F(()=>S)],64)),K?(o(),y("div",{key:2,class:H(`${e}-tabs-pad`)},null,2)):F(()=>null)],2)},$=te?"top":u;return o(),y("div",{ref:"selfElRef",class:H([`${e}-tabs`,this.themeClass,`${e}-tabs--${s}-type`,`${e}-tabs--${O}-size`,k&&`${e}-tabs--flex`,`${e}-tabs--${$}`,D&&`${e}-tabs--rtl`]),style:Ve(this.cssVars)},[N("div",{class:H([`${e}-tabs-nav--${s}-type`,`${e}-tabs-nav--${$}`,`${e}-tabs-nav`])},[F(()=>nt(re,S=>S&&(o(),y("div",{class:H(`${e}-tabs-nav__prefix`)},[F(()=>S)],2)))),te?(o(),P(rt,{key:0,onResize:this.handleSegmentResize},{default:()=>(o(),y("div",{class:H(`${e}-tabs-rail`),ref:"tabsElRef"},[N("div",{class:H(`${e}-tabs-capsule`),ref:"segmentCapsuleElRef"},[N("div",{class:H(`${e}-tabs-wrapper`)},[N("div",{class:H(`${e}-tabs-tab`)},null,2)],2)],2),z?(o(),y(ae,{key:0},[F(()=>le.map((S,W)=>(x.value.push(S.props.name),o(),P(ft,Xe(S.props,{internalCreatedByPane:!0,internalLeftPadded:W!==0}),wt(S.children?{default:S.children.tab}:void 0),1040,["internalLeftPadded"]))))],64)):(o(),y(ae,{key:1},[F(()=>Q.map((S,W)=>(x.value.push(S.props.name),W===0?S:At(S))))],64))],2))},1032,["onResize"])):(o(),y(ae,{key:1},[F(()=>X&&G&&(o(),P($t,{mergedClsPrefix:e,type:"prev",vertical:$==="left"||$==="right",disabled:m,rtl:!!D,theme:j.peers.Button,themeOverrides:j.peerOverrides.Button,onClick:q},null,8,["mergedClsPrefix","vertical","disabled","rtl","theme","themeOverrides","onClick"]))),(o(),P(rt,{onResize:this.handleNavResize},{default:()=>(o(),y("div",{class:H(`${e}-tabs-nav-scroll-wrapper`),ref:"scrollWrapperElRef"},[["top","bottom"].includes($)?(o(),P(ha,{key:0,ref:"xScrollInstRef",onScroll:this.handleScroll},{default:M},1032,["onScroll"])):(o(),y("div",{key:1,class:H(`${e}-tabs-nav-y-scroll`),onScroll:this.handleScroll,ref:"yScrollElRef"},[F(()=>M())],42,["onScroll"]))],2))},1032,["onResize"])),F(()=>X&&G&&(o(),P($t,{mergedClsPrefix:e,type:"next",vertical:$==="left"||$==="right",disabled:I,rtl:!!D,theme:j.peers.Button,themeOverrides:j.peerOverrides.Button,onClick:q},null,8,["mergedClsPrefix","vertical","disabled","rtl","theme","themeOverrides","onClick"])))],64)),C&&b&&K?(o(),y(ae,{key:2},[F(()=>Bt(b,!0))],64)):F(()=>null),F(()=>nt(xe,S=>S&&(o(),y("div",{class:H(`${e}-tabs-nav__suffix`)},[F(()=>S)],2))))],2),F(()=>z&&(this.animated&&($==="top"||$==="bottom")?(o(),y("div",{key:1,ref:"tabsPaneWrapperRef",style:Ve(w),class:H([`${e}-tabs-pane-wrapper`,B])},[F(()=>It(le,this.mergedValue,this.renderedNames,this.onAnimationBeforeLeave,this.onAnimationEnter,this.onAnimationAfterEnter,this.animationDirection))],6)):It(le,this.mergedValue,this.renderedNames)))],6)}});function It(e,s,u,C,b,O,x){const g=[];return e.forEach(B=>{const{name:w,displayDirective:m,"display-directive":I}=B.props,G=q=>m===q||I===q,X=s===w;if(B.key!==void 0&&(B.key=w),X||G("show")||G("show:lazy")&&u.has(w)){u.has(w)||u.add(w);const q=!G("if");g.push(q?On(B,[[$n,X]]):B)}}),x?(o(),P(In,{name:`${x}-transition`,onBeforeLeave:C,onEnter:b,onAfterEnter:O},{default:()=>g},1032,["name","onBeforeLeave","onEnter","onAfterEnter"])):g}function Bt(e,s){return o(),P(ft,{ref:"addTabInstRef",key:"__addable",name:"__addable",internalCreatedByPane:!0,internalAddable:!0,internalLeftPadded:s,disabled:typeof e=="object"&&e.disabled},null,8,["internalLeftPadded","disabled"])}function At(e){const s=Bn(e);return s.props?s.props.internalLeftPadded=!0:s.props={internalLeftPadded:!0},s}function ut(e){return Array.isArray(e.dynamicProps)?e.dynamicProps.includes("internalLeftPadded")||e.dynamicProps.push("internalLeftPadded"):e.dynamicProps=["internalLeftPadded"],e}const Ea={class:"cfg-toolbar"},Na={class:"cfg-viewbar"},Fa={class:"cfg-viewhint"},Da={key:1,class:"search-summary"},Ma={class:"search-summary-text"},Wa=["onClick"],Ua={class:"import-title"},Ha={key:0,class:"import-list"},Ka={key:1,class:"import-ignored"},Ja={key:0},Ga={class:"import-actions"},qa={class:"group-head"},Xa={class:"group-hint"},Ya={class:"group-count"},Qa={class:"cfg-grid"},Za={class:"cfg-item-head"},er={class:"cfg-label"},tr={class:"tip-text"},nr=["title"],ar={class:"cfg-item-ctl"},rr={class:"switch-state"},or={key:1,class:"group-hint cfg-empty"},ir={class:"actions"},Lt="humanizer-config-simple",sr=je({__name:"ConfigView",setup(e){const{apiGet:s,apiPost:u}=Dn(),C=Yn(),b=Qn(),O=jn(),x=L(""),g=L(!0),B=L(!1),w=L({}),m=Fn({}),I=L(""),G=L(null),X={persona:"表达基调 · 一键预设",style:"表达 · 说话风格与语料",humanize:"表达 · 润色去痕",time:"感知 · 时间与节奏",emotion:"感知 · 情绪温度",proactive:"主动 · 聊天与追问",typing:"发送 · 延迟与防护"},q={persona:"一个旋钮同时决定时间/情绪/主动三域；选「自定义」才完全按细分开关工作",style:"风格档案、语料检索与真人感规则注入",humanize:"本地规则清理 AI 写作痕迹（不调用 LLM）；规则质检开关在「说话风格与语料」分组",time:"时间感知档位、间隙/节奏/历法/生活状态（墙钟由宿主提供）",emotion:"单轴连续情绪温度（热聊/安抚升温、主动未回降温）与跨天冷落弧线",proactive:"主动聊天预设、话题选择与轻追问",typing:"极简补足式打字延迟、QQ 输入状态、消息防抖与发送纪律"},j={custom:"自定义（按细分开关）",simple:"简化",standard:"标准",full:"完整",light:"轻柔",balanced:"均衡（默认）",expressive:"明显",reserved:"克制",clingy:"黏人",natural:"自然",work:"工作",mixed:"智能 / 混选（默认）",coarse:"粗略分档",precise:"精确到分钟",history:"聊天延续",life:"生活近况",preset:"预置话题池",free:"自由发挥"};function D(i){return j[i]||i}const E={custom:"自定义",reserved:"克制",natural:"自然",clingy:"黏人",work:"工作"},re=me(()=>{var i;return String(((i=m.persona)==null?void 0:i.preset)||"custom")}),xe=me(()=>E[re.value]||re.value),le=me(()=>{const i=G.value;if(g.value||!i)return 0;let n=0;for(const d of Object.keys(m)){const v=i[d]||{};for(const R of Object.keys(m[d]))JSON.stringify(v[R])!==JSON.stringify(m[d][R])&&(n+=1)}return n}),Q=me(()=>le.value>0),z=L(null);function K(){const i={exported_at:new Date().toISOString(),config:JSON.parse(JSON.stringify(m))},n=new Blob([JSON.stringify(i,null,2)],{type:"application/json"}),d=URL.createObjectURL(n),v=document.createElement("a");v.href=d,v.download="humanizer-config.json",v.click(),URL.revokeObjectURL(d)}function te(){var i;(i=z.value)==null||i.click()}const k=L(null);function M(i,n){const d=i==null?void 0:i.kind;return d==="switch"?typeof n=="boolean"?null:"需要布尔值":d==="number"?typeof n!="number"||!Number.isFinite(n)?"需要数字":i.integer&&!Number.isInteger(n)?"需要整数":typeof i.min=="number"&&n<i.min?`不能小于 ${i.min}`:typeof i.max=="number"&&n>i.max?`不能大于 ${i.max}`:null:d==="select"?typeof n!="string"?"需要字符串选项":n===""||(Array.isArray(i.options)?i.options:[]).some(R=>R.value===n)?null:"不在可选范围内":d==="text"||d==="textarea"?typeof n=="string"?null:"需要字符串":d==="tags"?Array.isArray(n)?n.every(v=>typeof v=="string")?null:"列表项必须都是字符串":"需要列表":"不支持的类型"}function $(i,n){return Array.isArray(i)?Array.isArray(n)?n.every(d=>typeof d=="string")?null:"列表项必须都是字符串":"需要列表":i!==null&&typeof i=="object"?!n||typeof n!="object"||Array.isArray(n)?"需要对象":null:typeof n==typeof i?null:"类型不符"}function S(){if(!k.value)return;let i=0;for(const n of k.value.changes)m[n.group][n.key]=n.to,i+=1;k.value=null,b.success(`已应用 ${i} 项配置，确认无误后点击「保存配置」`)}function W(i){var R;const n=i.target,d=(R=n.files)==null?void 0:R[0];if(n.value="",!d)return;const v=new FileReader;v.onload=()=>{try{const h=JSON.parse(String(v.result||"{}")),A=h&&h.config?h.config:h;if(!A||typeof A!="object")throw new Error("文件不是配置对象");const be=[],oe=[];let Se=0;for(const ce of Object.keys(w.value)){const a=A[ce];if(!a||typeof a!="object")continue;const f=w.value[ce].items||{};for(const[p,U]of Object.entries(f)){if(!(p in a))continue;const V=a[p],J=M(U,V),he=U.label||p;if(J){oe.push(`${he}（${J}）`);continue}if(JSON.stringify(m[ce][p])===JSON.stringify(V)){Se+=1;continue}be.push({group:ce,key:p,label:he,from:m[ce][p],to:V})}for(const p of Object.keys(m[ce]||{})){if(p in f||!(p in a))continue;const U=m[ce][p],V=a[p],J=`${p}（复杂项）`,he=$(U,V);if(he){oe.push(`${J}（${he}）`);continue}if(JSON.stringify(U)===JSON.stringify(V)){Se+=1;continue}be.push({group:ce,key:p,label:J,from:U,to:V})}for(const p of Object.keys(a))p in(m[ce]||{})||oe.push(`${ce}.${p}（未知键）`)}for(const ce of Object.keys(A))ce in w.value||oe.push(`${ce}（未知分组）`);if(!be.length&&!oe.length){k.value=null,b.warning("文件与当前配置一致，无需导入");return}k.value={changes:be,ignored:oe,same:Se}}catch(h){k.value=null,b.error(`导入失败：${(h==null?void 0:h.message)||h}`)}},v.readAsText(d,"utf-8")}function ke(i){return Object.keys((i==null?void 0:i.items)||{}).length}const ge=L(""),$e={persona:["preset"],style:["enabled","active_style","active_style_autofallback","enable_retrieval","rules_enable","qc_enable"],humanize:["enabled","remove_emoji"],time:["awareness_mode","enable_gap","gap_threshold_minutes","enable_life"],emotion:["emotion_enable","emotion_mode","emotion_cold_war"],proactive:["proactive_preset","enable_proactive","proactive_quiet_hours","proactive_active_hours"],typing:["enable","delay_min","delay_max","debounce_enable","presence_enable"]},we=L(!0);try{we.value=localStorage.getItem(Lt)!=="0"}catch{we.value=!0}Ne(we,i=>{try{localStorage.setItem(Lt,i?"1":"0")}catch{}});function ue(i){var h;const n=((h=w.value[i])==null?void 0:h.items)||{},d=ge.value.trim().toLowerCase();if(d){const A={};for(const[be,oe]of Object.entries(n))`${oe.label||""} ${be} ${oe.hint||""}`.toLowerCase().includes(d)&&(A[be]=oe);return A}if(!we.value)return n;const v=$e[i]||[],R={};for(const A of v)n[A]&&(R[A]=n[A]);return R}Ne(ge,i=>{if(!i.trim()||Object.keys(ue(x.value)).length)return;const n=Object.keys(w.value).find(d=>Object.keys(ue(d)).length>0);n&&(x.value=n)});function Ge(i,n){return ge.value.trim()?`${n} (${Object.keys(ue(i)).length})`:n}const Me=me(()=>ge.value.trim()?Object.keys(w.value).map(i=>{var n;return{name:i,label:((n=w.value[i])==null?void 0:n.label)||i,count:Object.keys(ue(i)).length}}).filter(i=>i.count>0):[]),We=me(()=>Me.value.reduce((i,n)=>i+n.count,0)),Ue=new Set(["proactive_session_allowlist","proactive_topic_pool","proactive_prompt","schedule","emotion_soothe_words","calendar_sensitive_extra"]);function He(i,n){var v,R;const d=w.value[i];return((R=(v=d==null?void 0:d.items)==null?void 0:v[n])==null?void 0:R.options)||[]}async function Pe(){g.value=!0,I.value="";try{const i=await s("config");if(!i||!i.ok)throw new Error(i&&i.error||"配置读取失败");i.degraded&&(I.value=String(i.error||"后端配置不完整"));const n=i.config||{},d=i.schema_meta||{},v=i.options||{};w.value={};for(const h of Object.keys(X)){const A=n[h]||{},be=d[h]||{};w.value[h]={label:X[h]||h,hint:q[h]||"",items:{}},m[h]={};const oe=new Set(["awareness_mode","emotion_mode","proactive_preset"]),Se=Object.keys(A),ce=[...Se.filter(a=>oe.has(a)),...Se.filter(a=>!oe.has(a))];for(const a of ce){m[h][a]=A[a];const f=be.items&&be.items[a]||{},p=typeof A[a],U=String(f.type||"").toLowerCase();let V=p==="boolean"?"switch":p==="number"?"number":Array.isArray(A[a])&&U==="list"?"tags":p==="string"&&(U==="text"||Ue.has(a)||String(A[a]).length>60)?"textarea":p==="string"?"text":"skip";const J=[...v[`${h}/${a}`]||[]],he=Array.isArray(f.options)?f.options.filter(pe=>typeof pe=="string"):[];for(const pe of he)J.includes(pe)||J.push(pe);if(J.length){const pe=m[h][a];typeof pe=="string"&&pe&&!J.includes(pe)&&J.unshift(pe),V="select"}V!=="skip"&&(w.value[h].items[a]={kind:V,integer:f.type==="int",label:f.description||a,hint:f.hint||"",min:typeof f.min=="number"?f.min:void 0,max:typeof f.max=="number"?f.max:void 0,clearable:V==="select"?he.length===0:void 0,options:V==="select"?J.map(pe=>({label:D(pe),value:pe})):[]})}}const R=String(O.query.group||"");x.value=R&&w.value[R]?R:Object.keys(w.value)[0]||"",G.value=JSON.parse(JSON.stringify(m))}catch(i){I.value=(i==null?void 0:i.message)||String(i),b.error("配置读取失败: "+i.message)}finally{g.value=!1}}async function Ae(){var i;B.value=!0;try{const n={};for(const v of Object.keys(m)){const R=JSON.parse(JSON.stringify(m[v])),h=((i=w.value[v])==null?void 0:i.items)||{};for(const[A,be]of Object.entries(h)){const oe=be==null?void 0:be.kind;(oe==="select"||oe==="text"||oe==="textarea")&&R[A]==null&&(R[A]="")}n[v]=R}const d=await u("config/save",n);if(d&&d.ok)b.success("配置已保存"),await Pe();else{const v=d!=null&&d.errors?Object.entries(d.errors).slice(0,3).map(([R,h])=>`${R}: ${h}`).join("；"):"";b.error("保存失败: "+(d&&d.error||"未知错误")+(v?`（${v}）`:""))}}catch(n){b.error("保存失败: "+n.message)}finally{B.value=!1}}function Le(i){Q.value&&(i.preventDefault(),i.returnValue="")}return Ln(()=>Q.value?new Promise(i=>{C.warning({title:"有未保存的配置修改",content:`当前有 ${le.value} 项修改尚未保存，离开页面将丢失这些修改。确定离开？`,positiveText:"离开并放弃",negativeText:"留在当前页",onPositiveClick:()=>i(!0),onNegativeClick:()=>i(!1),onClose:()=>i(!1)})}):!0),Ut(()=>{window.addEventListener("beforeunload",Le),Pe()}),Vn(()=>{window.removeEventListener("beforeunload",Le)}),(i,n)=>(o(),P(ee(Hn),{show:g.value},{default:fe(()=>[g.value?Te("",!0):(o(),y(ae,{key:0},[I.value?(o(),P(ee(ot),{key:0,type:"error",bordered:!1,class:"mb-4"},{default:fe(()=>[ie(" 配置读取失败："+se(I.value)+"。当前显示为空表单，请检查后端日志或重载插件后再试（已禁用保存，避免用不完整表单覆盖配置）。 ",1)]),_:1})):Te("",!0),N("div",Ea,[_e(ee(qe),{value:ge.value,"onUpdate:value":n[0]||(n[0]=d=>ge.value=d),clearable:"",placeholder:"跨全部分组搜索：标签 / 键名 / 说明",class:"cfg-search"},null,8,["value"]),N("div",Na,[N("span",Fa,se(we.value?"简单视图：每组常用项":"专家视图：全部配置项"),1),_e(ee(Tt),{value:we.value,"onUpdate:value":n[1]||(n[1]=d=>we.value=d),size:"small"},{checked:fe(()=>[...n[4]||(n[4]=[ie("简单",-1)])]),unchecked:fe(()=>[...n[5]||(n[5]=[ie("专家",-1)])]),_:1},8,["value"])])]),ge.value.trim()?(o(),y("div",Da,[N("span",Ma,[n[6]||(n[6]=ie(" 跨分组共找到 ",-1)),N("b",null,se(We.value),1),n[7]||(n[7]=ie(" 项匹配 ",-1))]),(o(!0),y(ae,null,et(Me.value,d=>(o(),y("button",{key:d.name,type:"button",class:St(["search-jump",{active:x.value===d.name}]),onClick:v=>x.value=d.name},se(d.label)+" ("+se(d.count)+") ",11,Wa))),128))])):Te("",!0),k.value?(o(),P(ee(ot),{key:2,type:"info",bordered:!1,class:"import-preview"},{default:fe(()=>[N("div",Ua,[n[10]||(n[10]=ie(" 导入预览：将修改 ",-1)),N("b",null,se(k.value.changes.length),1),n[11]||(n[11]=ie(" 项",-1)),k.value.ignored.length?(o(),y(ae,{key:0},[n[8]||(n[8]=ie("，忽略 ",-1)),N("b",null,se(k.value.ignored.length),1),n[9]||(n[9]=ie(" 项",-1))],64)):Te("",!0),k.value.same?(o(),y(ae,{key:1},[ie("（"+se(k.value.same)+" 项无变化）",1)],64)):Te("",!0)]),k.value.changes.length?(o(),y("ul",Ha,[(o(!0),y(ae,null,et(k.value.changes.slice(0,5),d=>(o(),y("li",{key:d.group+"."+d.key},se(d.label)+"："+se(String(d.from))+" → "+se(String(d.to)),1))),128))])):Te("",!0),k.value.ignored.length?(o(),y("p",Ka,[ie(" 忽略示例："+se(k.value.ignored.slice(0,3).join("；")),1),k.value.ignored.length>3?(o(),y("span",Ja," …")):Te("",!0)])):Te("",!0),N("div",Ga,[_e(ee(Ee),{size:"small",type:"primary",disabled:!k.value.changes.length,onClick:S},{default:fe(()=>[...n[12]||(n[12]=[ie(" 应用导入 ",-1)])]),_:1},8,["disabled"]),_e(ee(Ee),{size:"small",tertiary:"",onClick:n[2]||(n[2]=d=>k.value=null)},{default:fe(()=>[...n[13]||(n[13]=[ie("取消",-1)])]),_:1})])]),_:1})):Te("",!0),_e(ee(En),{class:"cfg-card","content-style":"padding: 6px 20px 22px;"},{default:fe(()=>[_e(ee(ja),{value:x.value,"onUpdate:value":n[3]||(n[3]=d=>x.value=d),type:"line",animated:""},{default:fe(()=>[(o(!0),y(ae,null,et(w.value,(d,v)=>(o(),P(ee(Ia),{key:v,name:v,tab:Ge(v,d.label)},{default:fe(()=>[v==="persona"&&re.value!=="custom"?(o(),P(ee(ot),{key:0,type:"info",bordered:!1,class:"persona-note"},{default:fe(()=>[ie(" 当前「"+se(xe.value)+"」表达基调统一控制时间 / 情绪 / 主动三域。下方各组细分开关与域档位仍会保留，但暂不生效；切回「自定义」即可按细分开关工作。 ",1)]),_:1})):Te("",!0),N("div",qa,[N("p",Xa,se(d.hint),1),N("span",Ya,[ie(se(Object.keys(ue(v)).length)+" / "+se(ke(d))+" 项",1),we.value&&!ge.value.trim()?(o(),y(ae,{key:0},[ie("（简单视图）")],64)):Te("",!0)])]),N("div",Qa,[(o(!0),y(ae,null,et(ue(v),(R,h)=>(o(),y("div",{key:h,class:St(["cfg-item",{wide:R.kind==="textarea"||R.kind==="tags"}])},[N("div",Za,[N("span",er,se(R.label||h),1),R.hint?(o(),P(ee(Xn),{key:0,trigger:"hover",placement:"top-start",style:{"max-width":"420px"}},{trigger:fe(()=>[_e(ee(Nn),{icon:"lucide:circle-help",class:"lbl-info"})]),default:fe(()=>[N("span",tr,se(R.hint),1)]),_:2},1024)):Te("",!0),N("span",{class:"cfg-key",title:h},se(h),9,nr)]),N("div",ar,[R.kind==="switch"?(o(),y(ae,{key:0},[_e(ee(Tt),{value:m[v][h],"onUpdate:value":A=>m[v][h]=A},null,8,["value","onUpdate:value"]),N("span",rr,se(m[v][h]?"已开启":"已关闭"),1)],64)):R.kind==="number"?(o(),P(ee($a),{key:1,value:m[v][h],"onUpdate:value":A=>m[v][h]=A,min:R.min,max:R.max,precision:R.integer?0:void 0,class:"ctl-number"},null,8,["value","onUpdate:value","min","max","precision"])):R.kind==="select"?(o(),P(ee(Gn),{key:2,value:m[v][h]||null,options:He(v,h),clearable:R.clearable!==!1,filterable:"",placeholder:"默认 / 自动","onUpdate:value":A=>m[v][h]=A==null?"":String(A)},null,8,["value","options","clearable","onUpdate:value"])):R.kind==="tags"?(o(),P(ee(ka),{key:3,value:m[v][h],"onUpdate:value":A=>m[v][h]=A},null,8,["value","onUpdate:value"])):R.kind==="textarea"?(o(),P(ee(qe),{key:4,value:m[v][h],"onUpdate:value":A=>m[v][h]=A,type:"textarea",autosize:{minRows:3,maxRows:8}},null,8,["value","onUpdate:value"])):(o(),P(ee(qe),{key:5,value:m[v][h],"onUpdate:value":A=>m[v][h]=A,placeholder:""},null,8,["value","onUpdate:value"]))])],2))),128))]),Object.keys(ue(v)).length?Te("",!0):(o(),y("p",or," 没有匹配「"+se(ge.value)+"」的配置项。 ",1))]),_:2},1032,["name","tab"]))),128))]),_:1},8,["value"])]),_:1}),N("div",ir,[Q.value?(o(),P(ee(ct),{key:0,type:"warning",round:"",size:"small"},{default:fe(()=>[ie(" 有 "+se(le.value)+" 项未保存修改 ",1)]),_:1})):(o(),P(ee(ct),{key:1,type:"success",round:"",size:"small"},{default:fe(()=>[...n[14]||(n[14]=[ie("配置已是最新",-1)])]),_:1})),n[19]||(n[19]=N("span",{class:"actions-spacer"},null,-1)),_e(ee(Ee),{tertiary:"",onClick:K},{default:fe(()=>[...n[15]||(n[15]=[ie("导出配置",-1)])]),_:1}),_e(ee(Ee),{tertiary:"",onClick:te},{default:fe(()=>[...n[16]||(n[16]=[ie("导入配置",-1)])]),_:1}),N("input",{ref_key:"importInput",ref:z,type:"file",accept:"application/json,.json",class:"hidden-file",onChange:W},null,544),_e(ee(Ee),{tertiary:"",onClick:Pe},{default:fe(()=>[...n[17]||(n[17]=[ie("放弃修改",-1)])]),_:1}),_e(ee(Ee),{type:"primary",loading:B.value,disabled:!Q.value||!!I.value,onClick:Ae},{default:fe(()=>[...n[18]||(n[18]=[ie(" 保存配置 ",-1)])]),_:1},8,["loading","disabled"])])],64))]),_:1},8,["show"]))}}),wr=Mn(sr,[["__scopeId","data-v-94eff040"]]);export{wr as default};
