import{v as mn,x as tt,y as hn,d as Ee,z as gn,A as yn,D as xn,e as j,E as gt,G as _n,b as N,H as Vt,J as jt,K as Et,L as Nt,N as l,O as qe,o as r,k as P,m as je,P as K,Q as bt,R as Ft,S as Dt,T as pt,U as Mt,f as ge,V as Ue,W as Te,X as Xe,p as Ye,B as Ne,Y as Qe,Z as ze,$ as Y,c as h,a0 as We,a1 as Fe,a2 as Wt,a3 as yt,a4 as nt,a5 as M,a6 as wn,a7 as xt,a8 as _t,a9 as Sn,aa as Ut,ab as kn,F as oe,ac as Cn,ad as Tn,ae as Rn,af as T,ag as he,ah as zn,ai as at,aj as rt,g as Ht,ak as On,al as Pn,am as wt,an as $n,ao as Be,ap as et,aq as In,ar as Bn,as as An,at as Ln,au as Vn,u as jn,av as En,aw as Nn,w as pe,i as ne,l as ue,t as ie,a as Se,h as Re,r as Ge,C as Fn,ax as Dn,ay as Mn,n as St,I as Wn,s as Un,_ as Hn}from"./index-DlS5-k9c.js";import{t as Kn,c as Jn,T as ct}from"./Tag-CVkeNKQT.js";import{u as kt,A as it,S as qn}from"./Spin-NWZLelt5.js";import{S as Gn}from"./Select-MCaaxSyR.js";import{T as Xn}from"./Tooltip-A-easrAe.js";import{u as Yn}from"./composables-DX1wHolL.js";import{s as Qn}from"./prop-CUltvu8b.js";import{A as vt}from"./Add-DvTUnd-H.js";import{s as Zn,S as ea}from"./Space-BaMPssDv.js";import{S as Ct}from"./Switch-CSY9-24z.js";import{C as ta}from"./ChevronLeft-CNKQXMo6.js";import{C as na}from"./ChevronRight-nKJqWoMT.js";import"./Popover-BZbSP3ni.js";var aa=/\s/;function ra(e){for(var s=e.length;s--&&aa.test(e.charAt(s)););return s}var ia=/^\s+/;function oa(e){return e&&e.slice(0,ra(e)+1).replace(ia,"")}var Tt=NaN,sa=/^[-+]0x[0-9a-f]+$/i,la=/^0b[01]+$/i,da=/^0o[0-7]+$/i,ua=parseInt;function Rt(e){if(typeof e=="number")return e;if(mn(e))return Tt;if(tt(e)){var s=typeof e.valueOf=="function"?e.valueOf():e;e=tt(s)?s+"":s}if(typeof e!="string")return e===0?e:+e;e=oa(e);var u=la.test(e);return u||da.test(e)?ua(e.slice(2),u?2:8):sa.test(e)?Tt:+e}var ot=function(){return hn.Date.now()},ca="Expected a function",fa=Math.max,ba=Math.min;function pa(e,s,u){var k,b,$,y,g,L,_=0,m=!1,B=!1,q=!0;if(typeof e!="function")throw new TypeError(ca);s=Rt(s)||0,tt(u)&&(m=!!u.leading,B="maxWait"in u,$=B?fa(Rt(u.maxWait)||0,s):$,q="trailing"in u?!!u.trailing:q);function X(z){var J=k,ae=b;return k=b=void 0,_=z,y=e.apply(ae,J),y}function G(z){return _=z,g=setTimeout(D,s),m?X(z):y}function F(z){var J=z-L,ae=z-_,C=s-J;return B?ba(C,$-ae):C}function W(z){var J=z-L,ae=z-_;return L===void 0||J>=s||J<0||B&&ae>=$}function D(){var z=ot();if(W(z))return le(z);g=setTimeout(D,F(z))}function le(z){return g=void 0,q&&k?X(z):(k=b=void 0,y)}function xe(){g!==void 0&&clearTimeout(g),_=0,k=L=b=g=void 0}function ce(){return g===void 0?y:le(ot())}function Q(){var z=ot(),J=W(z);if(k=arguments,b=this,L=z,J){if(g===void 0)return G(L);if(B)return clearTimeout(g),g=setTimeout(D,s),X(L)}return g===void 0&&(g=setTimeout(D,s)),y}return Q.cancel=xe,Q.flush=ce,Q}var va="Expected a function";function ma(e,s,u){var k=!0,b=!0;if(typeof e!="function")throw new TypeError(va);return tt(u)&&(k="leading"in u?!!u.leading:k,b="trailing"in u?!!u.trailing:b),pa(e,s,{leading:k,maxWait:s,trailing:b})}const ha=gt(".v-x-scroll",{overflow:"auto",scrollbarWidth:"none"},[gt("&::-webkit-scrollbar",{width:0,height:0})]),ga=Ee({name:"XScroll",props:{disabled:Boolean,onScroll:Function},setup(){const e=j(null);function s(b){!(b.currentTarget.offsetWidth<b.currentTarget.scrollWidth)||b.deltaY===0||(b.currentTarget.scrollLeft+=b.deltaY+b.deltaX,b.preventDefault())}const u=yn();return ha.mount({id:"vueuc/x-scroll",head:!0,anchorMetaName:xn,ssr:u}),Object.assign({selfRef:e,handleWheel:s},{scrollTo(...b){var $;($=e.value)===null||$===void 0||$.scrollTo(...b)}})},render(){return gn("div",{ref:"selfRef",onScroll:this.onScroll,onWheel:this.disabled?void 0:this.handleWheel,class:"v-x-scroll"},this.$slots)}});var ya=Ee({name:"Remove",render(){return(()=>{const e=_n("a77472467b8adb0a");return e[0]||(e[0]=N("svg",{xmlns:"http://www.w3.org/2000/svg",viewBox:"0 0 512 512"},[N("line",{x1:"400",y1:"256",x2:"112",y2:"256",style:`
        fill: none;
        stroke: currentColor;
        stroke-linecap: round;
        stroke-linejoin: round;
        stroke-width: 32px;
      `})],-1))})()}});function xa(){return{inputWidth:"64px"}}const _a=Vt({name:"DynamicTags",common:Nt,peers:{Input:Et,Button:jt,Tag:Kn,Space:Zn},self:xa});var wa=l("dynamic-tags",[l("input",{minWidth:"var(--n-input-width)"})]);const Sa={...qe.props,...Jn,size:String,closable:{type:Boolean,default:!0},defaultValue:{type:Array,default:()=>[]},value:Array,inputClass:String,inputStyle:[String,Object],inputProps:Object,max:Number,tagClass:String,tagStyle:[String,Object],renderTag:Function,onCreate:{type:Function,default:e=>e},"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onChange:[Function,Array]};var ka=Ee({name:"DynamicTags",props:Sa,slots:Object,setup(e){const{mergedClsPrefixRef:s,inlineThemeDisabled:u,mergedComponentPropsRef:k}=bt(e),b=ge(()=>{var I,w;return e.size||((w=(I=k==null?void 0:k.value)==null?void 0:I.DynamicTags)==null?void 0:w.size)||"medium"}),{localeRef:$}=Ft("DynamicTags"),y=Dt(e),{mergedDisabledRef:g}=y,L=j(""),_=j(!1),m=j(!0),B=j(null),q=qe("DynamicTags","-dynamic-tags",wa,_a,e,s),X=j(e.defaultValue),G=ze(e,"value"),F=pt(G,X),W=ge(()=>$.value.add),D=ge(()=>Qn(b.value)),le=ge(()=>g.value||!!e.max&&F.value.length>=e.max);function xe(I){const{onChange:w,"onUpdate:value":H,onUpdateValue:ke}=e,{nTriggerFormInput:ve,nTriggerFormChange:$e}=y;w&&Te(w,I),ke&&Te(ke,I),H&&Te(H,I),X.value=I,ve(),$e()}function ce(I){const w=F.value.slice(0);w.splice(I,1),xe(w)}function Q(I){var w;if(!((w=B.value)!=null&&w.isCompositing))switch(I.key){case"Enter":z()}}function z(I){const w=I??L.value;if(w){const H=F.value.slice(0);H.push(e.onCreate(w)),xe(H)}_.value=!1,m.value=!0,L.value=""}function J(){z()}function ae(){_.value=!0,Ue(()=>{var I;(I=B.value)==null||I.focus(),m.value=!1})}const C=ge(()=>{const{self:{inputWidth:I}}=q.value;return{"--n-input-width":I}}),U=u?Mt("dynamic-tags",void 0,C,e):void 0;return{mergedClsPrefix:s,inputInstRef:B,localizedAdd:W,inputSize:D,mergedSize:b,inputValue:L,showInput:_,inputForceFocused:m,mergedValue:F,mergedDisabled:g,triggerDisabled:le,handleInputKeyDown:Q,handleAddClick:ae,handleInputBlur:J,handleCloseClick:ce,handleInputConfirm:z,mergedTheme:q,cssVars:u?void 0:C,themeClass:U==null?void 0:U.themeClass,onRender:U==null?void 0:U.onRender}},render(){const{mergedTheme:e,cssVars:s,mergedClsPrefix:u,onRender:k,renderTag:b}=this;return k==null||k(),r(),P(ea,{class:K([`${u}-dynamic-tags`,this.themeClass]),size:"small",style:je(s),theme:e.peers.Space,themeOverrides:e.peerOverrides.Space,itemStyle:"display: flex;"},{default:()=>{const{mergedTheme:$,tagClass:y,tagStyle:g,type:L,round:_,mergedSize:m,color:B,closable:q,mergedDisabled:X,showInput:G,inputValue:F,inputClass:W,inputStyle:D,inputSize:le,inputForceFocused:xe,triggerDisabled:ce,handleInputKeyDown:Q,handleInputBlur:z,handleAddClick:J,handleCloseClick:ae,handleInputConfirm:C,$slots:U}=this;return this.mergedValue.map((I,w)=>b?b(I,w):(r(),P(ct,{key:w,theme:$.peers.Tag,themeOverrides:$.peerOverrides.Tag,class:K(y),style:je(g),type:L,round:_,size:m,color:B,closable:q,disabled:X,onClose:()=>{ae(w)}},{default:()=>typeof I=="string"?I:I.label},1032,["theme","themeOverrides","class","style","type","round","size","color","closable","disabled","onClose"]))).concat(G?U.input?U.input({submit:C,deactivate:z}):(r(),P(Xe,Ye({key:2,placeholder:"",size:le,style:D,class:W,autosize:!0},this.inputProps,{ref:"inputInstRef",value:F,onUpdateValue:I=>{this.inputValue=I},theme:$.peers.Input,themeOverrides:$.peerOverrides.Input,onKeydown:Q,onBlur:z,internalForceFocus:xe}),null,16,["size","style","class","value","onUpdateValue","theme","themeOverrides","onKeydown","onBlur","internalForceFocus"])):U.trigger?U.trigger({activate:J,disabled:ce}):(r(),P(Ne,{key:3,dashed:!0,disabled:ce,theme:$.peers.Button,themeOverrides:$.peerOverrides.Button,size:le,onClick:J},{icon:()=>(r(),P(Qe,{clsPrefix:u},{default:()=>(r(),P(vt))},1032,["clsPrefix"]))},1032,["disabled","theme","themeOverrides","size","onClick"])))}},1032,["class","style","theme","themeOverrides"])}});function Ca(e){const{textColorDisabled:s}=e;return{iconColorDisabled:s}}const Ta=Vt({name:"InputNumber",common:Nt,peers:{Button:jt,Input:Et},self:Ca});var Ra=Y([l("input-number-suffix",`
 display: inline-block;
 margin-right: 10px;
 `),l("input-number-prefix",`
 display: inline-block;
 margin-left: 10px;
 `)]);function za(e){return e==null||typeof e=="string"&&e.trim()===""?null:Number(e)}function Oa(e){return e.includes(".")&&(/^(-)?\d+.*(\.|0)$/.test(e)||/^-?\d*$/.test(e))||e==="-"||e==="-0"}function st(e){return e==null?!0:!Number.isNaN(e)}function zt(e,s){return typeof e!="number"?"":s===void 0?String(e):e.toFixed(s)}function lt(e){if(e===null)return null;if(typeof e=="number")return e;{const s=Number(e);return Number.isNaN(s)?null:s}}const Ot=800,Pt=100,Pa={...qe.props,autofocus:Boolean,loading:{type:Boolean,default:void 0},placeholder:String,defaultValue:{type:Number,default:null},value:Number,step:{type:[Number,String],default:1},min:[Number,String],max:[Number,String],size:String,disabled:{type:Boolean,default:void 0},validator:Function,bordered:{type:Boolean,default:void 0},showButton:{type:Boolean,default:!0},buttonPlacement:{type:String,default:"right"},inputProps:Object,readonly:Boolean,clearable:Boolean,keyboard:{type:Object,default:{}},updateValueOnInput:{type:Boolean,default:!0},round:{type:Boolean,default:void 0},parse:Function,format:Function,precision:Number,status:String,"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onFocus:[Function,Array],onBlur:[Function,Array],onClear:[Function,Array],onChange:[Function,Array]};var $a=Ee({name:"InputNumber",props:Pa,slots:Object,setup(e){const{mergedBorderedRef:s,mergedClsPrefixRef:u,mergedRtlRef:k,mergedComponentPropsRef:b}=bt(e),$=qe("InputNumber","-input-number",Ra,Ta,e,u),{localeRef:y}=Ft("InputNumber"),g=Dt(e,{mergedSize:o=>{var A,ee;const{size:c}=e;if(c)return c;const{mergedSize:p}=o||{};if(p!=null&&p.value)return p.value;const E=(ee=(A=b==null?void 0:b.value)==null?void 0:A.InputNumber)==null?void 0:ee.size;return E||"medium"}}),{mergedSizeRef:L,mergedDisabledRef:_,mergedStatusRef:m}=g,B=j(null),q=j(null),X=j(null),G=j(e.defaultValue),F=ze(e,"value"),W=pt(F,G),D=j(""),le=o=>{const c=String(o).split(".")[1];return c?c.length:0},xe=o=>{const c=[e.min,e.max,e.step,o].map(p=>p===void 0?0:le(p));return Math.max(...c)},ce=We(()=>{const{placeholder:o}=e;return o!==void 0?o:y.value.placeholder}),Q=We(()=>{const o=lt(e.step);return o!==null?o===0?1:Math.abs(o):1}),z=We(()=>{const o=lt(e.min);return o!==null?o:null}),J=We(()=>{const o=lt(e.max);return o!==null?o:null}),ae=()=>{const{value:o}=W;if(st(o)){const{format:c,precision:p}=e;c?D.value=c(o):o===null||p===void 0||le(o)>p?D.value=zt(o,void 0):D.value=zt(o,p)}else D.value=String(o)};ae();const C=o=>{const{value:c}=W;if(o===c){ae();return}const{"onUpdate:value":p,onUpdateValue:E,onChange:A}=e,{nTriggerFormInput:ee,nTriggerFormChange:de}=g;A&&Te(A,o),E&&Te(E,o),p&&Te(p,o),G.value=o,ee(),de()},U=({offset:o,doUpdateIfValid:c,fixPrecision:p,isInputing:E})=>{const{value:A}=D;if(E&&Oa(A))return!1;const ee=(e.parse||za)(A);if(ee===null)return c&&C(null),null;if(st(ee)){const de=le(ee),{precision:me}=e;if(me!==void 0&&me<de&&!p)return!1;let be=Number.parseFloat((ee+o).toFixed(me??xe(ee)));if(st(be)){const{value:se}=J,{value:Je}=z;if(se!==null&&be>se){if(!c||E)return!1;be=se}if(Je!==null&&be<Je){if(!c||E)return!1;be=Je}return e.validator&&!e.validator(be)?!1:(c&&C(be),be)}}return!1},I=We(()=>U({offset:0,doUpdateIfValid:!1,isInputing:!1,fixPrecision:!1})===!1),w=We(()=>{const{value:o}=W;if(e.validator&&o===null)return!1;const{value:c}=Q;return U({offset:-c,doUpdateIfValid:!1,isInputing:!1,fixPrecision:!1})!==!1}),H=We(()=>{const{value:o}=W;if(e.validator&&o===null)return!1;const{value:c}=Q;return U({offset:+c,doUpdateIfValid:!1,isInputing:!1,fixPrecision:!1})!==!1});function ke(o){const{onFocus:c}=e,{nTriggerFormFocus:p}=g;c&&Te(c,o),p()}function ve(o){var A,ee;if(o.target===((A=B.value)==null?void 0:A.wrapperElRef))return;const c=U({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0});if(c!==!1){const de=(ee=B.value)==null?void 0:ee.inputElRef;de&&(de.value=String(c||"")),W.value===c&&ae()}else ae();const{onBlur:p}=e,{nTriggerFormBlur:E}=g;p&&Te(p,o),E(),Ue(()=>{ae()})}function $e(o){const{onClear:c}=e;c&&Te(c,o)}function Ae(){const{value:o}=H;if(!o){a();return}const{value:c}=W;if(c===null)e.validator||C(He());else{const{value:p}=Q;U({offset:p,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})}}function _e(){const{value:o}=w;if(!o){Me();return}const{value:c}=W;if(c===null)e.validator||C(He());else{const{value:p}=Q;U({offset:-p,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})}}const Ce=ke,Oe=ve;function He(){if(e.validator)return null;const{value:o}=z,{value:c}=J;return o!==null?Math.max(0,o):c!==null?Math.min(0,c):0}function De(o){$e(o),C(null)}function Ke(o){var c,p,E;(c=X.value)!=null&&c.$el.contains(o.target)&&o.preventDefault(),(p=q.value)!=null&&p.$el.contains(o.target)&&o.preventDefault(),(E=B.value)==null||E.activate()}let Le=null,Ve=null,Ie=null;function Me(){Ie&&(window.clearTimeout(Ie),Ie=null),Le&&(window.clearInterval(Le),Le=null)}let Pe=null;function a(){Pe&&(window.clearTimeout(Pe),Pe=null),Ve&&(window.clearInterval(Ve),Ve=null)}function t(){Me(),Ie=window.setTimeout(()=>{Le=window.setInterval(()=>{_e()},Pt)},Ot),yt("mouseup",document,Me,{once:!0})}function d(){a(),Pe=window.setTimeout(()=>{Ve=window.setInterval(()=>{Ae()},Pt)},Ot),yt("mouseup",document,a,{once:!0})}const v=()=>{Ve||Ae()},V=()=>{Le||_e()};function x(o){var c,p;if(o.key==="Enter"){if(o.target===((c=B.value)==null?void 0:c.wrapperElRef))return;U({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})!==!1&&((p=B.value)==null||p.deactivate())}else if(o.key==="ArrowUp"){if(!H.value||e.keyboard.ArrowUp===!1)return;o.preventDefault(),U({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})!==!1&&Ae()}else if(o.key==="ArrowDown"){if(!w.value||e.keyboard.ArrowDown===!1)return;o.preventDefault(),U({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})!==!1&&_e()}}function S(o){D.value=o,e.updateValueOnInput&&!e.format&&!e.parse&&e.precision===void 0&&U({offset:0,doUpdateIfValid:!0,isInputing:!0,fixPrecision:!1})}Fe(W,()=>{ae()});const O={focus:()=>{var o;return(o=B.value)==null?void 0:o.focus()},blur:()=>{var o;return(o=B.value)==null?void 0:o.blur()},select:()=>{var o;return(o=B.value)==null?void 0:o.select()}},Z=Wt("InputNumber",k,u);return{...O,rtlEnabled:Z,inputInstRef:B,minusButtonInstRef:q,addButtonInstRef:X,mergedClsPrefix:u,mergedBordered:s,uncontrolledValue:G,mergedValue:W,mergedPlaceholder:ce,displayedValueInvalid:I,mergedSize:L,mergedDisabled:_,displayedValue:D,addable:H,minusable:w,mergedStatus:m,handleFocus:Ce,handleBlur:Oe,handleClear:De,handleMouseDown:Ke,handleAddClick:v,handleMinusClick:V,handleAddMousedown:d,handleMinusMousedown:t,handleKeyDown:x,handleUpdateDisplayedValue:S,mergedTheme:$,inputThemeOverrides:{paddingSmall:"0 8px 0 10px",paddingMedium:"0 8px 0 12px",paddingLarge:"0 8px 0 14px"},buttonThemeOverrides:ge(()=>{const{self:{iconColorDisabled:o}}=$.value,[c,p,E,A]=wn(o);return{textColorTextDisabled:`rgb(${c}, ${p}, ${E})`,opacityDisabled:`${A}`}})}},render(){const{mergedClsPrefix:e,$slots:s}=this,u=()=>(r(),P(_t,{text:!0,disabled:!this.minusable||this.mergedDisabled||this.readonly,focusable:!1,theme:this.mergedTheme.peers.Button,themeOverrides:this.mergedTheme.peerOverrides.Button,builtinThemeOverrides:this.buttonThemeOverrides,onClick:this.handleMinusClick,onMousedown:this.handleMinusMousedown,ref:"minusButtonInstRef"},{icon:()=>xt(s["minus-icon"],()=>[(r(),P(Qe,{clsPrefix:e},{default:()=>(r(),P(ya))},1032,["clsPrefix"]))])},1032,["disabled","theme","themeOverrides","builtinThemeOverrides","onClick","onMousedown"])),k=()=>(r(),P(_t,{text:!0,disabled:!this.addable||this.mergedDisabled||this.readonly,focusable:!1,theme:this.mergedTheme.peers.Button,themeOverrides:this.mergedTheme.peerOverrides.Button,builtinThemeOverrides:this.buttonThemeOverrides,onClick:this.handleAddClick,onMousedown:this.handleAddMousedown,ref:"addButtonInstRef"},{icon:()=>xt(s["add-icon"],()=>[(r(),P(Qe,{clsPrefix:e},{default:()=>(r(),P(vt))},1032,["clsPrefix"]))])},1032,["disabled","theme","themeOverrides","builtinThemeOverrides","onClick","onMousedown"]));return r(),h("div",{class:K([`${e}-input-number`,this.rtlEnabled&&`${e}-input-number--rtl`])},[(r(),P(Xe,{ref:"inputInstRef",autofocus:this.autofocus,status:this.mergedStatus,bordered:this.mergedBordered,loading:this.loading,value:this.displayedValue,onUpdateValue:this.handleUpdateDisplayedValue,theme:this.mergedTheme.peers.Input,themeOverrides:this.mergedTheme.peerOverrides.Input,builtinThemeOverrides:this.inputThemeOverrides,size:this.mergedSize,placeholder:this.mergedPlaceholder,disabled:this.mergedDisabled,readonly:this.readonly,round:this.round,textDecoration:this.displayedValueInvalid?"line-through":void 0,onFocus:this.handleFocus,onBlur:this.handleBlur,onKeydown:this.handleKeyDown,onMousedown:this.handleMouseDown,onClear:this.handleClear,clearable:this.clearable,inputProps:this.inputProps,internalLoadingBeforeSuffix:!0},{prefix:()=>{var b;return this.showButton&&this.buttonPlacement==="both"?[u(),nt(s.prefix,$=>$?(r(),h("span",{key:1,class:K(`${e}-input-number-prefix`)},[M(()=>$)],2)):null)]:(b=s.prefix)==null?void 0:b.call(s)},suffix:()=>{var b;return this.showButton?[nt(s.suffix,$=>$?(r(),h("span",{key:2,class:K(`${e}-input-number-suffix`)},[M(()=>$)],2)):null),this.buttonPlacement==="right"?u():null,k()]:(b=s.suffix)==null?void 0:b.call(s)}},1032,["autofocus","status","bordered","loading","value","onUpdateValue","theme","themeOverrides","builtinThemeOverrides","size","placeholder","disabled","readonly","round","textDecoration","onFocus","onBlur","onKeydown","onMousedown","onClear","clearable","inputProps"]))],2)}});const mt=Sn("n-tabs"),Kt={tab:[String,Number,Object,Function],name:{type:[String,Number],required:!0},disabled:Boolean,displayDirective:{type:String,default:"if"},closable:{type:Boolean,default:void 0},tabProps:Object,label:[String,Number,Object,Function]};var Ia=Ee({__TAB_PANE__:!0,name:"TabPane",alias:["TabPanel"],props:Kt,slots:Object,setup(e){const s=Ut(mt,null);return s||kn("tab-pane","`n-tab-pane` must be placed inside `n-tabs`."),{style:s.paneStyleRef,class:s.paneClassRef,mergedClsPrefix:s.mergedClsPrefixRef}},render(){return r(),h("div",{class:K([`${this.mergedClsPrefix}-tab-pane`,this.class]),style:je(this.style)},[M(()=>{var e,s;return(s=(e=this.$slots).default)==null?void 0:s.call(e)})],6)}});const Ba=["data-name","data-disabled"],Aa={internalLeftPadded:Boolean,internalAddable:Boolean,internalCreatedByPane:Boolean,...Rn(Kt,["displayDirective"])};var ft=Ee({__TAB__:!0,inheritAttrs:!1,name:"Tab",props:Aa,setup(e){const{mergedClsPrefixRef:s,valueRef:u,typeRef:k,closableRef:b,tabStyleRef:$,addTabStyleRef:y,tabClassRef:g,addTabClassRef:L,tabChangeIdRef:_,onBeforeLeaveRef:m,triggerRef:B,handleAdd:q,activateTab:X,handleClose:G}=Ut(mt);return{trigger:B,mergedClosable:ge(()=>{if(e.internalAddable)return!1;const{closable:F}=e;return F===void 0?b.value:F}),style:$,addStyle:y,tabClass:g,addTabClass:L,clsPrefix:s,value:u,type:k,handleClose(F){F.stopPropagation(),!e.disabled&&G(e.name)},activateTab(){if(e.disabled)return;if(e.internalAddable){q();return}const{name:F}=e,W=++_.id;if(F!==u.value){const{value:D}=m;D?Promise.resolve(D(e.name,u.value)).then(le=>{le&&_.id===W&&X(F)}):X(F)}}}},render(){const{internalAddable:e,clsPrefix:s,name:u,disabled:k,label:b,tab:$,value:y,mergedClosable:g,trigger:L,$slots:{default:_}}=this,m=b??$;return r(),h("div",{class:K(`${s}-tabs-tab-wrapper`)},[this.internalLeftPadded?(r(),h("div",{key:0,class:K(`${s}-tabs-tab-pad`)},null,2)):M(()=>null),(r(),h("div",Ye({key:u,"data-name":u,"data-disabled":k?!0:void 0},Ye({class:[`${s}-tabs-tab`,y===u&&`${s}-tabs-tab--active`,k&&`${s}-tabs-tab--disabled`,g&&`${s}-tabs-tab--closable`,e&&`${s}-tabs-tab--addable`,e?this.addTabClass:this.tabClass],onClick:L==="click"?this.activateTab:void 0,onMouseenter:L==="hover"?this.activateTab:void 0,style:e?this.addStyle:this.style},this.internalCreatedByPane?this.tabProps||{}:this.$attrs)),[N("span",{class:K(`${s}-tabs-tab__label`)},[e?(r(),h(oe,{key:0},[N("div",{class:K(`${s}-tabs-tab__height-placeholder`)}," ",2),(r(),P(Qe,{clsPrefix:s},{default:()=>(r(),P(vt))},1032,["clsPrefix"]))],64)):(r(),h(oe,{key:1},[_?(r(),h(oe,{key:0},[M(()=>_())],64)):(r(),h(oe,{key:1},[typeof m=="object"?(r(),h(oe,{key:0},[M(()=>m)],64)):(r(),h(oe,{key:1},[M(()=>Cn(m??u))],64))],64))],64))],2),g&&this.type==="card"?(r(),P(Tn,{key:0,clsPrefix:s,class:K(`${s}-tabs-tab__close`),onClick:this.handleClose,disabled:k},null,8,["clsPrefix","class","onClick","disabled"])):M(()=>null)],16,Ba))],2)}}),La=l("tabs",`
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
 `,[he("prefix, suffix",`
 display: flex;
 align-items: center;
 `),he("prefix","padding-right: 16px;"),he("suffix","padding-left: 16px;")]),T("top, bottom",[Y(">",[l("tabs-nav",[l("tabs-nav-scroll-wrapper",[Y("&::before",`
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
 `,[T("disabled",{cursor:"not-allowed"}),he("close",`
 margin-inline-start: 6px;
 transition:
 background-color .3s var(--n-bezier),
 color .3s var(--n-bezier);
 `),he("label",`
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
 `),T("disabled",{color:"var(--n-tab-text-color-disabled)"})])]),l("tabs-nav",[he("prefix, suffix",`
 border-color: var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-color: var(--n-tab-border-color);
 `),T("line-type",[T("top",[he("prefix, suffix",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),l("tabs-bar",`
 bottom: -1px;
 `)]),T("left",[he("prefix, suffix",`
 border-right: 1px solid var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-right: 1px solid var(--n-tab-border-color);
 `),l("tabs-bar",`
 right: -1px;
 `)]),T("right",[he("prefix, suffix",`
 border-left: 1px solid var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-left: 1px solid var(--n-tab-border-color);
 `),l("tabs-bar",`
 left: -1px;
 `)]),T("bottom",[he("prefix, suffix",`
 border-top: 1px solid var(--n-tab-border-color);
 `),l("tabs-nav-scroll-content",`
 border-top: 1px solid var(--n-tab-border-color);
 `),l("tabs-bar",`
 top: -1px;
 `)]),he("prefix, suffix",`
 transition: border-color .3s var(--n-bezier);
 `),l("tabs-nav-scroll-content",`
 transition: border-color .3s var(--n-bezier);
 `),l("tabs-bar",`
 border-radius: 0;
 `)]),T("card-type",[he("prefix, suffix",`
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
 `,[he("height-placeholder",`
 width: 0;
 font-size: var(--n-tab-font-size);
 `),zn("disabled",[Y("&:hover",`
 color: var(--n-tab-text-color-hover);
 `)])]),T("closable","padding-inline-end: 8px;"),T("active",`
 background-color: #0000;
 font-weight: var(--n-tab-font-weight-active);
 color: var(--n-tab-text-color-active);
 `),T("disabled","color: var(--n-tab-text-color-disabled);")])]),T("left, right",`
 flex-direction: column; 
 `,[he("prefix, suffix",`
 padding: var(--n-tab-padding-vertical);
 `),l("tabs-wrapper",`
 flex-direction: column;
 `),l("tabs-tab-wrapper",`
 flex-direction: column;
 `,[l("tabs-tab-pad",`
 height: var(--n-tab-gap-vertical);
 width: 100%;
 `)])]),T("top",[T("card-type",[l("tabs-scroll-padding","border-bottom: 1px solid var(--n-tab-border-color);"),he("prefix, suffix",`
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
 `)])]),T("left",[T("card-type",[l("tabs-scroll-padding","border-right: 1px solid var(--n-tab-border-color);"),he("prefix, suffix",`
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
 `)])]),T("right",[T("card-type",[l("tabs-scroll-padding","border-left: 1px solid var(--n-tab-border-color);"),he("prefix, suffix",`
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
 `)])]),T("bottom",[T("card-type",[l("tabs-scroll-padding","border-top: 1px solid var(--n-tab-border-color);"),he("prefix, suffix",`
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
 `)])]),$t=Ee({name:"TabsButton",props:{type:{type:String,default:"next"},mergedClsPrefix:{type:String,required:!0},vertical:Boolean,disabled:Boolean,rtl:Boolean,theme:Object,themeOverrides:Object,onClick:Function},setup(e){return{handleClick:()=>{var u;e.disabled||(u=e.onClick)==null||u.call(e,e.type)}}},render(){const{mergedClsPrefix:e,disabled:s,type:u,vertical:k,rtl:b,theme:$,themeOverrides:y,handleClick:g}=this,L=u==="next",_=k?L:b?!L:L;return r(),P(Ne,{text:!0,disabled:s,size:"small",theme:$,themeOverrides:y,onClick:g,class:K([`${e}-tabs-scroll-button`,!k&&u==="prev"&&`${e}-tabs-scroll-button--start`,!k&&u==="next"&&`${e}-tabs-scroll-button--end`,k&&u==="prev"&&`${e}-tabs-scroll-button--up`,k&&u==="next"&&`${e}-tabs-scroll-button--down`])},{icon:()=>(r(),P(Qe,{clsPrefix:e,style:je(k?{transform:"rotate(90deg)"}:void 0)},{default:()=>_?(r(),P(na,{key:1})):(r(),P(ta,{key:2}))},1032,["clsPrefix","style"]))},1032,["disabled","theme","themeOverrides","onClick","class"])}});const dt=ma,Va={...qe.props,value:[String,Number],defaultValue:[String,Number],trigger:{type:String,default:"click"},type:{type:String,default:"bar"},closable:Boolean,justifyContent:String,size:String,placement:{type:String,default:"top"},tabStyle:[String,Object],tabClass:String,addTabStyle:[String,Object],addTabClass:String,barWidth:Number,paneClass:String,paneStyle:[String,Object],paneWrapperClass:String,paneWrapperStyle:[String,Object],addable:[Boolean,Object],tabsPadding:{type:Number,default:0},animated:Boolean,onBeforeLeave:Function,onAdd:Function,"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onClose:[Function,Array],labelSize:String,activeName:[String,Number],onActiveNameChange:[Function,Array],showScrollButton:Boolean,centerActiveTab:Boolean};var ja=Ee({name:"Tabs",props:Va,slots:Object,setup(e,{slots:s}){var Je,ht;const{mergedClsPrefixRef:u,inlineThemeDisabled:k,mergedComponentPropsRef:b,mergedRtlRef:$}=bt(e),y=Wt("Tabs",$,u),g=ge(()=>{const{placement:n}=e;return n==="start"?y!=null&&y.value?"right":"left":n==="end"?y!=null&&y.value?"left":"right":n}),L=qe("Tabs","-tabs",La,$n,e,u),_=j(null),m=j(null),B=j(null),q=j(null),X=j(null),G=j(null),F=j(null),W=j(!0),D=j(!0),le=kt(e,["labelSize","size"]),xe=ge(()=>{var i,f;if(le.value)return le.value;const n=(f=(i=b==null?void 0:b.value)==null?void 0:i.Tabs)==null?void 0:f.size;return n||"medium"}),ce=kt(e,["activeName","value"]),Q=j(ce.value??e.defaultValue??(s.default?(ht=(Je=at(s.default())[0])==null?void 0:Je.props)==null?void 0:ht.name:null)),z=pt(ce,Q),J={id:0},ae=ge(()=>{if(!(!e.justifyContent||e.type==="card"))return{display:"flex",justifyContent:e.justifyContent}});Fe(z,()=>{J.id=0,H(),Ue(()=>{ve()})});function C(){var i;const{value:n}=z;return n===null?null:(i=_.value)==null?void 0:i.querySelector(`[data-name="${n}"]`)}function U(n){if(e.type==="card")return;const{value:i}=B;if(!i)return;const f=i.style.opacity==="0";if(n){const R=`${u.value}-tabs-bar--disabled`,{barWidth:te}=e,fe=g.value;if(n.dataset.disabled==="true"?i.classList.add(R):i.classList.remove(R),["top","bottom"].includes(fe)){if(w(["top","maxHeight","height"]),typeof te=="number"&&n.offsetWidth>=te){const re=Math.floor((n.offsetWidth-te)/2)+n.offsetLeft;i.style.left=`${re}px`,i.style.maxWidth=`${te}px`}else i.style.left=`${n.offsetLeft}px`,i.style.maxWidth=`${n.offsetWidth}px`;i.style.width="8192px",f&&(i.style.transition="none"),i.offsetWidth,f&&(i.style.transition="",i.style.opacity="1")}else{if(w(["left","maxWidth","width"]),typeof te=="number"&&n.offsetHeight>=te){const re=Math.floor((n.offsetHeight-te)/2)+n.offsetTop;i.style.top=`${re}px`,i.style.maxHeight=`${te}px`}else i.style.top=`${n.offsetTop}px`,i.style.maxHeight=`${n.offsetHeight}px`;i.style.height="8192px",f&&(i.style.transition="none"),i.offsetHeight,f&&(i.style.transition="",i.style.opacity="1")}}}function I(){if(e.type==="card")return;const{value:n}=B;n&&(n.style.opacity="0")}function w(n){const{value:i}=B;if(i)for(const f of n)i.style[f]=""}function H(){if(e.type==="card")return;const n=C();n?U(n):I()}function ke(n,i,f,R){const te=n.getBoundingClientRect(),fe=i.getBoundingClientRect(),re=f?"left":"top",ye=f?"right":"bottom";let we=0;R?we=(fe[re]+fe[ye])/2-(te[re]+te[ye])/2:fe[re]<te[re]?we=fe[re]-te[re]:fe[ye]>te[ye]&&(we=fe[ye]-te[ye]),we!==0&&n.scrollBy({[re]:we,behavior:"smooth"})}function ve(){var f;const n=["top","bottom"].includes(g.value),i=C();if(i)if(n){const R=(f=G.value)==null?void 0:f.$el;if(!R)return;ke(R,i,n,e.centerActiveTab)}else{const{value:R}=F;if(!R)return;ke(R,i,n,e.centerActiveTab)}}const $e=j(null);let Ae=0,_e=null;function Ce(n){const i=$e.value;if(i){Ae=n.getBoundingClientRect().height;const f=`${Ae}px`,R=()=>{i.style.height=f,i.style.maxHeight=f};_e?(R(),_e(),_e=null):_e=R}}function Oe(n){const i=$e.value;if(i){const f=n.getBoundingClientRect().height,R=()=>{document.body.offsetHeight,i.style.maxHeight=`${f}px`,i.style.height=`${Math.max(Ae,f)}px`};_e?(_e(),_e=null,R()):_e=R}}function He(){const n=$e.value;if(n){n.style.maxHeight="",n.style.height="";const{paneWrapperStyle:i}=e;if(typeof i=="string")n.style.cssText=i;else if(i){const{maxHeight:f,height:R}=i;f!==void 0&&(n.style.maxHeight=f),R!==void 0&&(n.style.height=R)}}}const De={value:[]},Ke=j("next");function Le(n){const i=z.value;let f="next";for(const R of De.value){if(R===i)break;if(R===n){f="prev";break}}Ke.value=f,Ve(n)}function Ve(n){const{onActiveNameChange:i,onUpdateValue:f,"onUpdate:value":R}=e;i&&Te(i,n),f&&Te(f,n),R&&Te(R,n),Q.value=n}function Ie(n){const{onClose:i}=e;i&&Te(i,n)}function Me(n){if(["top","bottom"].includes(g.value)){const{value:i}=G;if(!i)return;const f=i.$el;if(!f)return;const R=f.offsetWidth,te=!!(y!=null&&y.value),fe=n==="next"?R:-R;f.scrollBy({left:te?-fe:fe,behavior:"smooth"})}else{const{value:i}=F;if(!i)return;const f=i.offsetHeight,R=n==="next"?i.scrollTop+f:i.scrollTop-f;i.scrollTo({top:R,left:0,behavior:"smooth"})}}let Pe=!0;function a(){const{value:n}=B;if(!n)return;Pe&&(Pe=!1);const i="transition-disabled";n.classList.add(i),H(),n.classList.remove(i)}const t=j(null);function d({transitionDisabled:n}){const i=_.value;if(!i)return;n&&i.classList.add("transition-disabled");const f=C();f&&t.value&&(t.value.style.width=`${f.offsetWidth}px`,t.value.style.height=`${f.offsetHeight}px`,t.value.style.transform=`translate(${f.offsetLeft}px, ${f.offsetTop}px)`,n&&t.value.offsetWidth),n&&i.classList.remove("transition-disabled")}Fe([z],()=>{e.type==="segment"&&Ue(()=>{d({transitionDisabled:!1})})}),Ht(()=>{e.type==="segment"&&d({transitionDisabled:!0})});let v=0;function V(n){var f;if(n.contentRect.width===0&&n.contentRect.height===0||v===n.contentRect.width)return;v=n.contentRect.width;const{type:i}=e;(i==="line"||i==="bar")&&(Pe||(f=e.justifyContent)!=null&&f.startsWith("space"))&&a(),i!=="segment"&&A(E())}const x=dt(V,64);function S(){const{type:n}=e;n==="line"||n==="bar"?a():n==="segment"&&d({transitionDisabled:!0})}Fe([()=>e.justifyContent,()=>e.size],()=>{Ue(()=>{(e.type==="line"||e.type==="bar")&&a()})}),Fe([g,()=>y==null?void 0:y.value],()=>{Ue(()=>{S(),A(E(),{instantly:!0})})}),Fe(()=>e.type,()=>{Ue(()=>{const n=m.value;n&&(n.classList.add("transition-disabled"),S(),n.offsetWidth,n.classList.remove("transition-disabled"))})});const O=j(!1);function Z(n){var ye;const{target:i,contentRect:{width:f,height:R}}=n,te=i.parentElement.parentElement.offsetWidth,fe=i.parentElement.parentElement.offsetHeight,re=g.value;if(!O.value)re==="top"||re==="bottom"?te<f&&(O.value=!0):fe<R&&(O.value=!0);else{const{value:we}=X;if(!we)return;re==="top"||re==="bottom"?te-f>we.$el.offsetWidth&&(O.value=!1):fe-R>we.$el.offsetHeight&&(O.value=!1)}A(((ye=G.value)==null?void 0:ye.$el)||null)}const o=dt(Z,64);function c(){const{onAdd:n}=e;n&&n()}const p=j(!1);function E(){var i;const n=g.value;return(n==="top"||n==="bottom"?(i=G.value)==null?void 0:i.$el:F.value)||null}function A(n,i={instantly:!1}){if(!n)return;const f=i.instantly?q.value:null;f&&f.classList.add("transition-disabled");const R=1,te=g.value;if(te==="top"||te==="bottom"){const{scrollLeft:fe,scrollWidth:re,offsetWidth:ye}=n,we=Math.abs(fe);W.value=we<=R,D.value=we+ye>=re-R,p.value=ye<re-R}else{const{scrollTop:fe,scrollHeight:re,offsetHeight:ye}=n;W.value=fe<=R,D.value=fe+ye>=re-R,p.value=ye<re-R}f&&(f.offsetWidth,f.classList.remove("transition-disabled"))}const ee=dt(n=>{A(n.target)},64);Vn(mt,{triggerRef:ze(e,"trigger"),tabStyleRef:ze(e,"tabStyle"),tabClassRef:ze(e,"tabClass"),addTabStyleRef:ze(e,"addTabStyle"),addTabClassRef:ze(e,"addTabClass"),paneClassRef:ze(e,"paneClass"),paneStyleRef:ze(e,"paneStyle"),mergedClsPrefixRef:u,typeRef:ze(e,"type"),closableRef:ze(e,"closable"),valueRef:z,tabChangeIdRef:J,onBeforeLeaveRef:ze(e,"onBeforeLeave"),activateTab:Le,handleClose:Ie,handleAdd:c}),On(()=>{H(),ve()}),Pn(()=>{const{value:n}=q;if(!n)return;const{value:i}=u,f=`${i}-tabs-nav-scroll-wrapper--shadow-start`,R=`${i}-tabs-nav-scroll-wrapper--shadow-end`;W.value?n.classList.remove(f):n.classList.add(f),D.value?n.classList.remove(R):n.classList.add(R)});const de={syncBarPosition:()=>{H()},scrollToCurrentTab:()=>{ve()}},me=()=>{d({transitionDisabled:!0})},be=ge(()=>{const{value:n}=xe,{type:i}=e,f=`${n}${{card:"Card",bar:"Bar",line:"Line",segment:"Segment"}[i]}`,{self:{barColor:R,closeIconColor:te,closeIconColorHover:fe,closeIconColorPressed:re,tabColor:ye,tabBorderColor:we,paneTextColor:Jt,tabFontWeight:qt,tabBorderRadius:Gt,tabFontWeightActive:Xt,colorSegment:Yt,fontWeightStrong:Qt,tabColorSegment:Zt,closeSize:en,closeIconSize:tn,closeColorHover:nn,closeColorPressed:an,closeBorderRadius:rn,[Be("panePadding",n)]:Ze,[Be("tabPadding",f)]:on,[Be("tabPaddingVertical",f)]:sn,[Be("tabGap",f)]:ln,[Be("tabGap",`${f}Vertical`)]:dn,[Be("tabTextColor",i)]:un,[Be("tabTextColorActive",i)]:cn,[Be("tabTextColorHover",i)]:fn,[Be("tabTextColorDisabled",i)]:bn,[Be("tabFontSize",n)]:pn},common:{cubicBezierEaseInOut:vn}}=L.value;return{"--n-bezier":vn,"--n-color-segment":Yt,"--n-bar-color":R,"--n-tab-font-size":pn,"--n-tab-text-color":un,"--n-tab-text-color-active":cn,"--n-tab-text-color-disabled":bn,"--n-tab-text-color-hover":fn,"--n-pane-text-color":Jt,"--n-tab-border-color":we,"--n-tab-border-radius":Gt,"--n-close-size":en,"--n-close-icon-size":tn,"--n-close-color-hover":nn,"--n-close-color-pressed":an,"--n-close-border-radius":rn,"--n-close-icon-color":te,"--n-close-icon-color-hover":fe,"--n-close-icon-color-pressed":re,"--n-tab-color":ye,"--n-tab-font-weight":qt,"--n-tab-font-weight-active":Xt,"--n-tab-padding":on,"--n-tab-padding-vertical":sn,"--n-tab-gap":ln,"--n-tab-gap-vertical":dn,"--n-pane-padding-left":et(Ze,"left"),"--n-pane-padding-right":et(Ze,"right"),"--n-pane-padding-top":et(Ze,"top"),"--n-pane-padding-bottom":et(Ze,"bottom"),"--n-font-weight-strong":Qt,"--n-tab-color-segment":Zt}}),se=k?Mt("tabs",ge(()=>`${xe.value[0]}${e.type[0]}`),be,e):void 0;return{mergedClsPrefix:u,mergedValue:z,renderedNames:new Set,segmentCapsuleElRef:t,tabsPaneWrapperRef:$e,tabsElRef:_,selfElRef:m,barElRef:B,addTabInstRef:X,xScrollInstRef:G,scrollWrapperElRef:q,addTabFixed:O,tabWrapperStyle:ae,handleNavResize:x,mergedSize:xe,handleScroll:ee,handleTabsResize:o,cssVars:k?void 0:be,themeClass:se==null?void 0:se.themeClass,animationDirection:Ke,renderNameListRef:De,yScrollElRef:F,handleSegmentResize:me,onAnimationBeforeLeave:Ce,onAnimationEnter:Oe,onAnimationAfterEnter:He,onRender:se==null?void 0:se.onRender,startReachedRef:W,endReachedRef:D,isOverflow:p,handleButtonClick:Me,mergedTheme:L,rtlEnabled:y,mergedPlacement:g,...de}},render(){const{mergedClsPrefix:e,type:s,mergedPlacement:u,addTabFixed:k,addable:b,mergedSize:$,renderNameListRef:y,onRender:g,paneWrapperClass:L,paneWrapperStyle:_,startReachedRef:m,endReachedRef:B,isOverflow:q,showScrollButton:X,handleButtonClick:G,mergedTheme:F,rtlEnabled:W,$slots:{default:D,prefix:le,suffix:xe}}=this;g==null||g();const ce=D?at(D()).filter(w=>w.type.__TAB_PANE__===!0):[],Q=D?at(D()).filter(w=>w.type.__TAB__===!0):[],z=!Q.length,J=s==="card",ae=s==="segment",C=!J&&!ae&&this.justifyContent;y.value=[];const U=()=>{const w=(r(),h("div",{style:je(this.tabWrapperStyle),class:K(`${e}-tabs-wrapper`)},[C?M(()=>null):(r(),h("div",{key:1,class:K(`${e}-tabs-scroll-padding`),style:je(u==="top"||u==="bottom"?{width:`${this.tabsPadding}px`}:{height:`${this.tabsPadding}px`})},null,6)),z?(r(),h(oe,{key:2},[M(()=>ce.map((H,ke)=>(y.value.push(H.props.name),ut((r(),P(ft,Ye(H.props,{internalCreatedByPane:!0,internalLeftPadded:ke!==0&&(!C||C==="center"||C==="start"||C==="end")}),wt(H.children?{default:H.children.tab}:void 0),1040,["internalLeftPadded"]))))))],64)):(r(),h(oe,{key:3},[M(()=>Q.map((H,ke)=>(y.value.push(H.props.name),ut(ke!==0&&!C?At(H):H))))],64)),!k&&b&&J?(r(),h(oe,{key:4},[M(()=>Bt(b,(z?ce.length:Q.length)!==0))],64)):M(()=>null),C?M(()=>null):(r(),h("div",{key:7,class:K(`${e}-tabs-scroll-padding`),style:je({width:`${this.tabsPadding}px`})},null,6)),J?M(()=>null):(r(),h("div",{key:9,ref:"barElRef",class:K(`${e}-tabs-bar`)},null,2))],6));return r(),h("div",{ref:"tabsElRef",class:K(`${e}-tabs-nav-scroll-content`)},[J&&b?(r(),P(rt,{key:0,onResize:this.handleTabsResize},{default:()=>w},1032,["onResize"])):(r(),h(oe,{key:1},[M(()=>w)],64)),J?(r(),h("div",{key:2,class:K(`${e}-tabs-pad`)},null,2)):M(()=>null)],2)},I=ae?"top":u;return r(),h("div",{ref:"selfElRef",class:K([`${e}-tabs`,this.themeClass,`${e}-tabs--${s}-type`,`${e}-tabs--${$}-size`,C&&`${e}-tabs--flex`,`${e}-tabs--${I}`,W&&`${e}-tabs--rtl`]),style:je(this.cssVars)},[N("div",{class:K([`${e}-tabs-nav--${s}-type`,`${e}-tabs-nav--${I}`,`${e}-tabs-nav`])},[M(()=>nt(le,w=>w&&(r(),h("div",{class:K(`${e}-tabs-nav__prefix`)},[M(()=>w)],2)))),ae?(r(),P(rt,{key:0,onResize:this.handleSegmentResize},{default:()=>(r(),h("div",{class:K(`${e}-tabs-rail`),ref:"tabsElRef"},[N("div",{class:K(`${e}-tabs-capsule`),ref:"segmentCapsuleElRef"},[N("div",{class:K(`${e}-tabs-wrapper`)},[N("div",{class:K(`${e}-tabs-tab`)},null,2)],2)],2),z?(r(),h(oe,{key:0},[M(()=>ce.map((w,H)=>(y.value.push(w.props.name),r(),P(ft,Ye(w.props,{internalCreatedByPane:!0,internalLeftPadded:H!==0}),wt(w.children?{default:w.children.tab}:void 0),1040,["internalLeftPadded"]))))],64)):(r(),h(oe,{key:1},[M(()=>Q.map((w,H)=>(y.value.push(w.props.name),H===0?w:At(w))))],64))],2))},1032,["onResize"])):(r(),h(oe,{key:1},[M(()=>X&&q&&(r(),P($t,{mergedClsPrefix:e,type:"prev",vertical:I==="left"||I==="right",disabled:m,rtl:!!W,theme:F.peers.Button,themeOverrides:F.peerOverrides.Button,onClick:G},null,8,["mergedClsPrefix","vertical","disabled","rtl","theme","themeOverrides","onClick"]))),(r(),P(rt,{onResize:this.handleNavResize},{default:()=>(r(),h("div",{class:K(`${e}-tabs-nav-scroll-wrapper`),ref:"scrollWrapperElRef"},[["top","bottom"].includes(I)?(r(),P(ga,{key:0,ref:"xScrollInstRef",onScroll:this.handleScroll},{default:U},1032,["onScroll"])):(r(),h("div",{key:1,class:K(`${e}-tabs-nav-y-scroll`),onScroll:this.handleScroll,ref:"yScrollElRef"},[M(()=>U())],42,["onScroll"]))],2))},1032,["onResize"])),M(()=>X&&q&&(r(),P($t,{mergedClsPrefix:e,type:"next",vertical:I==="left"||I==="right",disabled:B,rtl:!!W,theme:F.peers.Button,themeOverrides:F.peerOverrides.Button,onClick:G},null,8,["mergedClsPrefix","vertical","disabled","rtl","theme","themeOverrides","onClick"])))],64)),k&&b&&J?(r(),h(oe,{key:2},[M(()=>Bt(b,!0))],64)):M(()=>null),M(()=>nt(xe,w=>w&&(r(),h("div",{class:K(`${e}-tabs-nav__suffix`)},[M(()=>w)],2))))],2),M(()=>z&&(this.animated&&(I==="top"||I==="bottom")?(r(),h("div",{key:1,ref:"tabsPaneWrapperRef",style:je(_),class:K([`${e}-tabs-pane-wrapper`,L])},[M(()=>It(ce,this.mergedValue,this.renderedNames,this.onAnimationBeforeLeave,this.onAnimationEnter,this.onAnimationAfterEnter,this.animationDirection))],6)):It(ce,this.mergedValue,this.renderedNames)))],6)}});function It(e,s,u,k,b,$,y){const g=[];return e.forEach(L=>{const{name:_,displayDirective:m,"display-directive":B}=L.props,q=G=>m===G||B===G,X=s===_;if(L.key!==void 0&&(L.key=_),X||q("show")||q("show:lazy")&&u.has(_)){u.has(_)||u.add(_);const G=!q("if");g.push(G?In(L,[[Bn,X]]):L)}}),y?(r(),P(An,{name:`${y}-transition`,onBeforeLeave:k,onEnter:b,onAfterEnter:$},{default:()=>g},1032,["name","onBeforeLeave","onEnter","onAfterEnter"])):g}function Bt(e,s){return r(),P(ft,{ref:"addTabInstRef",key:"__addable",name:"__addable",internalCreatedByPane:!0,internalAddable:!0,internalLeftPadded:s,disabled:typeof e=="object"&&e.disabled},null,8,["internalLeftPadded","disabled"])}function At(e){const s=Ln(e);return s.props?s.props.internalLeftPadded=!0:s.props={internalLeftPadded:!0},s}function ut(e){return Array.isArray(e.dynamicProps)?e.dynamicProps.includes("internalLeftPadded")||e.dynamicProps.push("internalLeftPadded"):e.dynamicProps=["internalLeftPadded"],e}const Ea={class:"cfg-toolbar"},Na={class:"cfg-viewbar"},Fa={class:"cfg-viewhint"},Da={key:1,class:"search-summary"},Ma={class:"search-summary-text"},Wa=["onClick"],Ua={class:"import-title"},Ha={key:0,class:"import-list"},Ka={key:1,class:"import-ignored"},Ja={key:0},qa={class:"import-actions"},Ga={class:"group-head"},Xa={class:"group-hint"},Ya={class:"group-count"},Qa={key:0,class:"cfg-subhead"},Za={class:"cfg-subhead-title"},er={class:"cfg-subhead-count"},tr={class:"cfg-grid"},nr={class:"cfg-item-head"},ar={class:"cfg-label"},rr={class:"tip-text"},ir=["title"],or={class:"cfg-item-ctl"},sr={class:"switch-state"},lr={key:1,class:"group-hint cfg-empty"},dr={class:"actions"},Lt="humanizer-config-simple",ur=Ee({__name:"ConfigView",setup(e){const{apiGet:s,apiPost:u}=Un(),k=Yn(),b=jn(),$=Mn(),y=j(""),g=j(!0),L=j(!1),_=j({}),m=Dn({}),B=j(""),q=j(null),X={persona:"表达基调 · 一键预设",style:"表达 · 说话风格与语料",humanize:"表达 · 润色去痕",time:"感知 · 时间与节奏",emotion:"感知 · 情绪温度",proactive:"主动 · 聊天与追问",typing:"发送 · 延迟与防护"},G={persona:"一个旋钮同时决定时间/情绪/主动三域；选「自定义」才完全按细分开关工作",style:"风格档案、语料检索与真人感规则注入",humanize:"本地规则清理 AI 写作痕迹（不调用 LLM）；规则质检开关在「说话风格与语料」分组",time:"时间感知档位、间隙/节奏/历法/生活状态（墙钟由宿主提供）",emotion:"单轴连续情绪温度（热聊/安抚升温、主动未回降温）与跨天冷落弧线",proactive:"主动聊天预设、话题选择与轻追问",typing:"极简补足式打字延迟、QQ 输入状态、消息防抖与发送纪律"},F={custom:"自定义（按细分开关）",minimal:"极简（仅沉默时长）",simple:"简化",standard:"标准",full:"完整",light:"轻柔",balanced:"均衡（默认）",expressive:"明显",reserved:"克制",clingy:"黏人",natural:"自然",work:"工作",snappy:"快节奏（秒回感）",unhurried:"慢热从容",mixed:"智能 / 混选（默认）",coarse:"粗略分档",precise:"精确到分钟",history:"聊天延续",life:"生活近况",preset:"预置话题池",free:"自由发挥"};function W(a){return F[a]||a}const D={custom:"自定义",reserved:"克制",natural:"自然",clingy:"黏人",work:"工作"},le=ge(()=>{var a;return String(((a=m.persona)==null?void 0:a.preset)||"custom")}),xe=ge(()=>D[le.value]||le.value),ce=ge(()=>{const a=q.value;if(g.value||!a)return 0;let t=0;for(const d of Object.keys(m)){const v=a[d]||{};for(const V of Object.keys(m[d]))JSON.stringify(v[V])!==JSON.stringify(m[d][V])&&(t+=1)}return t}),Q=ge(()=>ce.value>0),z=j(null);function J(){const a={exported_at:new Date().toISOString(),config:JSON.parse(JSON.stringify(m))},t=new Blob([JSON.stringify(a,null,2)],{type:"application/json"}),d=URL.createObjectURL(t),v=document.createElement("a");v.href=d,v.download="humanizer-config.json",v.click(),URL.revokeObjectURL(d)}function ae(){var a;(a=z.value)==null||a.click()}const C=j(null);function U(a,t){const d=a==null?void 0:a.kind;return d==="switch"?typeof t=="boolean"?null:"需要布尔值":d==="number"?typeof t!="number"||!Number.isFinite(t)?"需要数字":a.integer&&!Number.isInteger(t)?"需要整数":typeof a.min=="number"&&t<a.min?`不能小于 ${a.min}`:typeof a.max=="number"&&t>a.max?`不能大于 ${a.max}`:null:d==="select"?typeof t!="string"?"需要字符串选项":t===""||(Array.isArray(a.options)?a.options:[]).some(V=>V.value===t)?null:"不在可选范围内":d==="text"||d==="textarea"?typeof t=="string"?null:"需要字符串":d==="tags"?Array.isArray(t)?t.every(v=>typeof v=="string")?null:"列表项必须都是字符串":"需要列表":"不支持的类型"}function I(a,t){return Array.isArray(a)?Array.isArray(t)?t.every(d=>typeof d=="string")?null:"列表项必须都是字符串":"需要列表":a!==null&&typeof a=="object"?!t||typeof t!="object"||Array.isArray(t)?"需要对象":null:typeof t==typeof a?null:"类型不符"}function w(){if(!C.value)return;let a=0;for(const t of C.value.changes)m[t.group][t.key]=t.to,a+=1;C.value=null,b.success(`已应用 ${a} 项配置，确认无误后点击「保存配置」`)}function H(a){var V;const t=a.target,d=(V=t.files)==null?void 0:V[0];if(t.value="",!d)return;const v=new FileReader;v.onload=()=>{try{const x=JSON.parse(String(v.result||"{}")),S=x&&x.config?x.config:x;if(!S||typeof S!="object")throw new Error("文件不是配置对象");const O=[],Z=[];let o=0;for(const c of Object.keys(_.value)){const p=S[c];if(!p||typeof p!="object")continue;const E=_.value[c].items||{};for(const[A,ee]of Object.entries(E)){if(!(A in p))continue;const de=p[A],me=U(ee,de),be=ee.label||A;if(me){Z.push(`${be}（${me}）`);continue}if(JSON.stringify(m[c][A])===JSON.stringify(de)){o+=1;continue}O.push({group:c,key:A,label:be,from:m[c][A],to:de})}for(const A of Object.keys(m[c]||{})){if(A in E||!(A in p))continue;const ee=m[c][A],de=p[A],me=`${A}（复杂项）`,be=I(ee,de);if(be){Z.push(`${me}（${be}）`);continue}if(JSON.stringify(ee)===JSON.stringify(de)){o+=1;continue}O.push({group:c,key:A,label:me,from:ee,to:de})}for(const A of Object.keys(p))A in(m[c]||{})||Z.push(`${c}.${A}（未知键）`)}for(const c of Object.keys(S))c in _.value||Z.push(`${c}（未知分组）`);if(!O.length&&!Z.length){C.value=null,b.warning("文件与当前配置一致，无需导入");return}C.value={changes:O,ignored:Z,same:o}}catch(x){C.value=null,b.error(`导入失败：${(x==null?void 0:x.message)||x}`)}},v.readAsText(d,"utf-8")}function ke(a){return Object.keys((a==null?void 0:a.items)||{}).length}const ve=j(""),$e={persona:["preset"],style:["enabled","active_style","active_style_autofallback","enable_retrieval","rules_enable","qc_enable"],humanize:["enabled","remove_emoji"],time:["awareness_mode","enable_gap","gap_threshold_minutes","enable_life"],emotion:["emotion_enable","emotion_mode","emotion_cold_war"],proactive:["proactive_preset","enable_proactive","silence_after_minutes","proactive_quiet_hours","proactive_active_hours","proactive_topic_mode"],typing:["enable","delay_min","delay_max","typing_preset","debounce_enable","presence_enable"]},Ae={style:[{title:"风格档案与提炼",keys:["enabled","active_style","active_style_autofallback","auto_build_default","auto_extract_on_upload","rebuild_style","extract_model","extract_timeout"]},{title:"向量检索与缓存",keys:["enable_retrieval","create_kb","embedding_provider_id","retrieve_top_k","rerank_provider_id","rerank_candidates","retrieval_timeout","retrieve_cache_enable","retrieve_cache_ttl","retrieve_cache_size"]},{title:"规则质检与语言镜像",keys:["rules_enable","qc_enable","lang_mirror_enable","lang_mirror_min_msgs","lang_mirror_topk","lang_mirror_profanity_filter","debug"]}],time:[{title:"档位与沉默时长感知",keys:["awareness_mode","enable_gap","gap_threshold_minutes","gap_granularity","include_last_chat","debug"]},{title:"活跃节律与历法",keys:["rhythm_enable","rhythm_hot_ratio","rhythm_cold_ratio","continuity_inject","include_calendar","calendar_sensitive_guard","calendar_sensitive_extra"]},{title:"虚拟日程与心情",keys:["enable_life","enable_llm_timeline","schedule","fallback_doing","day_note","mood_enabled","mood_pool","prompt_template","life_extract_model"]}],proactive:[{title:"触发节奏与时段窗口",keys:["proactive_preset","enable_proactive","proactive_track_groups","proactive_session_allowlist","silence_after_minutes","silence_fluctuation_minutes","proactive_quiet_hours","proactive_quiet_grace_minutes","proactive_active_hours"]},{title:"话题、提示词与语气",keys:["proactive_topic_mode","proactive_topic_weights","proactive_topic_pool","proactive_topic_repeat_cooldown_days","proactive_prompt","proactive_pout_on_unanswered","proactive_late_threshold_minutes"]},{title:"轻追问、防打扰与保护",keys:["proactive_max_unanswered","proactive_silence_scale_enable","proactive_silence_scale_step","proactive_silence_scale_cap_minutes","proactive_followup_enable","proactive_followup_prob","proactive_followup_delay_min_minutes","proactive_followup_delay_max_minutes","proactive_followup_max_unanswered","proactive_timeout","proactive_regen_guard"]}],typing:[{title:"节奏预设与打字延迟",keys:["typing_preset","enable","delay_min","delay_max","presence_enable","presence_interval","presence_max_seconds"]},{title:"消息防抖与合并",keys:["debounce_enable","debounce_time","enable_adaptive_debounce","adaptive_min_wait","adaptive_max_wait","adaptive_max_total_wait","adaptive_short_message_threshold","max_session_wait","command_prefixes","merge_separator","enable_recall_filter","enable_typing_detection","max_typing_wait"]},{title:"防重与发送纪律",keys:["suppress_text_after_voice","dedupe_rewrite","dedupe_rewrite_threshold","send_discipline_enabled","send_discipline_debug"]}]};function _e(a){const t=Oe(a),d=Object.keys(t);if(!d.length)return[];const v=Ae[a];if(Ce.value||ve.value.trim()||!v)return[{title:"",items:t}];const V=[],x=new Set;for(const O of v){const Z={};for(const o of O.keys)t[o]&&(Z[o]=t[o],x.add(o));Object.keys(Z).length&&V.push({title:O.title,items:Z})}const S={};for(const O of d)x.has(O)||(S[O]=t[O]);return Object.keys(S).length&&V.push({title:"其他设置",items:S}),V}const Ce=j(!0);try{Ce.value=localStorage.getItem(Lt)!=="0"}catch{Ce.value=!0}Fe(Ce,a=>{try{localStorage.setItem(Lt,a?"1":"0")}catch{}});function Oe(a){var x;const t=((x=_.value[a])==null?void 0:x.items)||{},d=ve.value.trim().toLowerCase();if(d){const S={};for(const[O,Z]of Object.entries(t))`${Z.label||""} ${O} ${Z.hint||""}`.toLowerCase().includes(d)&&(S[O]=Z);return S}if(!Ce.value)return t;const v=$e[a]||[],V={};for(const S of v)t[S]&&(V[S]=t[S]);return V}Fe(ve,a=>{if(!a.trim()||Object.keys(Oe(y.value)).length)return;const t=Object.keys(_.value).find(d=>Object.keys(Oe(d)).length>0);t&&(y.value=t)});function He(a,t){return ve.value.trim()?`${t} (${Object.keys(Oe(a)).length})`:t}const De=ge(()=>ve.value.trim()?Object.keys(_.value).map(a=>{var t;return{name:a,label:((t=_.value[a])==null?void 0:t.label)||a,count:Object.keys(Oe(a)).length}}).filter(a=>a.count>0):[]),Ke=ge(()=>De.value.reduce((a,t)=>a+t.count,0)),Le=new Set(["proactive_session_allowlist","proactive_topic_pool","proactive_prompt","schedule","emotion_soothe_words","calendar_sensitive_extra"]);function Ve(a,t){var v,V;const d=_.value[a];return((V=(v=d==null?void 0:d.items)==null?void 0:v[t])==null?void 0:V.options)||[]}async function Ie(){g.value=!0,B.value="";try{const a=await s("config");if(!a||!a.ok)throw new Error(a&&a.error||"配置读取失败");a.degraded&&(B.value=String(a.error||"后端配置不完整"));const t=a.config||{},d=a.schema_meta||{},v=a.options||{};_.value={};for(const x of Object.keys(X)){const S=t[x]||{},O=d[x]||{};_.value[x]={label:X[x]||x,hint:G[x]||"",items:{}},m[x]={};const Z=new Set(["awareness_mode","emotion_mode","proactive_preset","typing_preset"]),o=Object.keys(S),c=[...o.filter(p=>Z.has(p)),...o.filter(p=>!Z.has(p))];for(const p of c){m[x][p]=S[p];const E=O.items&&O.items[p]||{},A=typeof S[p],ee=String(E.type||"").toLowerCase();let de=A==="boolean"?"switch":A==="number"?"number":Array.isArray(S[p])&&ee==="list"?"tags":A==="string"&&(ee==="text"||Le.has(p)||String(S[p]).length>60)?"textarea":A==="string"?"text":"skip";const me=[...v[`${x}/${p}`]||[]],be=Array.isArray(E.options)?E.options.filter(se=>typeof se=="string"):[];for(const se of be)me.includes(se)||me.push(se);if(me.length){const se=m[x][p];typeof se=="string"&&se&&!me.includes(se)&&me.unshift(se),de="select"}de!=="skip"&&(_.value[x].items[p]={kind:de,integer:E.type==="int",label:E.description||p,hint:E.hint||"",min:typeof E.min=="number"?E.min:void 0,max:typeof E.max=="number"?E.max:void 0,clearable:de==="select"?be.length===0:void 0,options:de==="select"?me.map(se=>({label:W(se),value:se})):[]})}}const V=String($.query.group||"");y.value=V&&_.value[V]?V:Object.keys(_.value)[0]||"",q.value=JSON.parse(JSON.stringify(m))}catch(a){B.value=(a==null?void 0:a.message)||String(a),b.error("配置读取失败: "+a.message)}finally{g.value=!1}}async function Me(){var a;L.value=!0;try{const t={};for(const v of Object.keys(m)){const V=JSON.parse(JSON.stringify(m[v])),x=((a=_.value[v])==null?void 0:a.items)||{};for(const[S,O]of Object.entries(x)){const Z=O==null?void 0:O.kind;(Z==="select"||Z==="text"||Z==="textarea")&&V[S]==null&&(V[S]="")}t[v]=V}const d=await u("config/save",t);if(d&&d.ok)b.success("配置已保存"),await Ie();else{const v=d!=null&&d.errors?Object.entries(d.errors).slice(0,3).map(([V,x])=>`${V}: ${x}`).join("；"):"";b.error("保存失败: "+(d&&d.error||"未知错误")+(v?`（${v}）`:""))}}catch(t){b.error("保存失败: "+t.message)}finally{L.value=!1}}function Pe(a){Q.value&&(a.preventDefault(),a.returnValue="")}return En(()=>Q.value?new Promise(a=>{k.warning({title:"有未保存的配置修改",content:`当前有 ${ce.value} 项修改尚未保存，离开页面将丢失这些修改。确定离开？`,positiveText:"离开并放弃",negativeText:"留在当前页",onPositiveClick:()=>a(!0),onNegativeClick:()=>a(!1),onClose:()=>a(!1)})}):!0),Ht(()=>{window.addEventListener("beforeunload",Pe),Ie()}),Nn(()=>{window.removeEventListener("beforeunload",Pe)}),(a,t)=>(r(),P(ne(qn),{show:g.value},{default:pe(()=>[g.value?Se("",!0):(r(),h(oe,{key:0},[B.value?(r(),P(ne(it),{key:0,type:"error",bordered:!1,class:"mb-4"},{default:pe(()=>[ue(" 配置读取失败："+ie(B.value)+"。当前显示为空表单，请检查后端日志或重载插件后再试（已禁用保存，避免用不完整表单覆盖配置）。 ",1)]),_:1})):Se("",!0),N("div",Ea,[Re(ne(Xe),{value:ve.value,"onUpdate:value":t[0]||(t[0]=d=>ve.value=d),clearable:"",placeholder:"跨全部分组搜索：标签 / 键名 / 说明",class:"cfg-search"},null,8,["value"]),N("div",Na,[N("span",Fa,ie(Ce.value?"简单视图：每组常用项":"专家视图：全部配置项"),1),Re(ne(Ct),{value:Ce.value,"onUpdate:value":t[1]||(t[1]=d=>Ce.value=d),size:"small"},{checked:pe(()=>[...t[4]||(t[4]=[ue("简单",-1)])]),unchecked:pe(()=>[...t[5]||(t[5]=[ue("专家",-1)])]),_:1},8,["value"])])]),ve.value.trim()?(r(),h("div",Da,[N("span",Ma,[t[6]||(t[6]=ue(" 跨分组共找到 ",-1)),N("b",null,ie(Ke.value),1),t[7]||(t[7]=ue(" 项匹配 ",-1))]),(r(!0),h(oe,null,Ge(De.value,d=>(r(),h("button",{key:d.name,type:"button",class:St(["search-jump",{active:y.value===d.name}]),onClick:v=>y.value=d.name},ie(d.label)+" ("+ie(d.count)+") ",11,Wa))),128))])):Se("",!0),C.value?(r(),P(ne(it),{key:2,type:"info",bordered:!1,class:"import-preview"},{default:pe(()=>[N("div",Ua,[t[10]||(t[10]=ue(" 导入预览：将修改 ",-1)),N("b",null,ie(C.value.changes.length),1),t[11]||(t[11]=ue(" 项",-1)),C.value.ignored.length?(r(),h(oe,{key:0},[t[8]||(t[8]=ue("，忽略 ",-1)),N("b",null,ie(C.value.ignored.length),1),t[9]||(t[9]=ue(" 项",-1))],64)):Se("",!0),C.value.same?(r(),h(oe,{key:1},[ue("（"+ie(C.value.same)+" 项无变化）",1)],64)):Se("",!0)]),C.value.changes.length?(r(),h("ul",Ha,[(r(!0),h(oe,null,Ge(C.value.changes.slice(0,5),d=>(r(),h("li",{key:d.group+"."+d.key},ie(d.label)+"："+ie(String(d.from))+" → "+ie(String(d.to)),1))),128))])):Se("",!0),C.value.ignored.length?(r(),h("p",Ka,[ue(" 忽略示例："+ie(C.value.ignored.slice(0,3).join("；")),1),C.value.ignored.length>3?(r(),h("span",Ja," …")):Se("",!0)])):Se("",!0),N("div",qa,[Re(ne(Ne),{size:"small",type:"primary",disabled:!C.value.changes.length,onClick:w},{default:pe(()=>[...t[12]||(t[12]=[ue(" 应用导入 ",-1)])]),_:1},8,["disabled"]),Re(ne(Ne),{size:"small",tertiary:"",onClick:t[2]||(t[2]=d=>C.value=null)},{default:pe(()=>[...t[13]||(t[13]=[ue("取消",-1)])]),_:1})])]),_:1})):Se("",!0),Re(ne(Fn),{class:"cfg-card","content-style":"padding: 6px 20px 22px;"},{default:pe(()=>[Re(ne(ja),{value:y.value,"onUpdate:value":t[3]||(t[3]=d=>y.value=d),type:"line",animated:""},{default:pe(()=>[(r(!0),h(oe,null,Ge(_.value,(d,v)=>(r(),P(ne(Ia),{key:v,name:v,tab:He(v,d.label)},{default:pe(()=>[v==="persona"&&le.value!=="custom"?(r(),P(ne(it),{key:0,type:"info",bordered:!1,class:"persona-note"},{default:pe(()=>[ue(" 当前「"+ie(xe.value)+"」表达基调统一控制时间 / 情绪 / 主动三域。下方各组细分开关与域档位仍会保留，但暂不生效；切回「自定义」即可按细分开关工作。 ",1)]),_:1})):Se("",!0),N("div",Ga,[N("p",Xa,ie(d.hint),1),N("span",Ya,[ue(ie(Object.keys(Oe(v)).length)+" / "+ie(ke(d))+" 项",1),Ce.value&&!ve.value.trim()?(r(),h(oe,{key:0},[ue("（简单视图）")],64)):Se("",!0)])]),(r(!0),h(oe,null,Ge(_e(v),V=>(r(),h("div",{key:V.title||"default",class:"cfg-section"},[V.title?(r(),h("div",Qa,[N("span",Za,ie(V.title),1),N("span",er,ie(Object.keys(V.items).length)+" 项",1)])):Se("",!0),N("div",tr,[(r(!0),h(oe,null,Ge(V.items,(x,S)=>(r(),h("div",{key:S,class:St(["cfg-item",{wide:x.kind==="textarea"||x.kind==="tags"}])},[N("div",nr,[N("span",ar,ie(x.label||S),1),x.hint?(r(),P(ne(Xn),{key:0,trigger:"hover",placement:"top-start",style:{"max-width":"420px"}},{trigger:pe(()=>[Re(ne(Wn),{icon:"lucide:circle-help",class:"lbl-info"})]),default:pe(()=>[N("span",rr,ie(x.hint),1)]),_:2},1024)):Se("",!0),N("span",{class:"cfg-key",title:S},ie(S),9,ir)]),N("div",or,[x.kind==="switch"?(r(),h(oe,{key:0},[Re(ne(Ct),{value:m[v][S],"onUpdate:value":O=>m[v][S]=O},null,8,["value","onUpdate:value"]),N("span",sr,ie(m[v][S]?"已开启":"已关闭"),1)],64)):x.kind==="number"?(r(),P(ne($a),{key:1,value:m[v][S],"onUpdate:value":O=>m[v][S]=O,min:x.min,max:x.max,precision:x.integer?0:void 0,class:"ctl-number"},null,8,["value","onUpdate:value","min","max","precision"])):x.kind==="select"?(r(),P(ne(Gn),{key:2,value:m[v][S]||null,options:Ve(v,S),clearable:x.clearable!==!1,filterable:"",placeholder:"默认 / 自动","onUpdate:value":O=>m[v][S]=O==null?"":String(O)},null,8,["value","options","clearable","onUpdate:value"])):x.kind==="tags"?(r(),P(ne(ka),{key:3,value:m[v][S],"onUpdate:value":O=>m[v][S]=O},null,8,["value","onUpdate:value"])):x.kind==="textarea"?(r(),P(ne(Xe),{key:4,value:m[v][S],"onUpdate:value":O=>m[v][S]=O,type:"textarea",autosize:{minRows:3,maxRows:8}},null,8,["value","onUpdate:value"])):(r(),P(ne(Xe),{key:5,value:m[v][S],"onUpdate:value":O=>m[v][S]=O,placeholder:""},null,8,["value","onUpdate:value"]))])],2))),128))])]))),128)),Object.keys(Oe(v)).length?Se("",!0):(r(),h("p",lr," 没有匹配「"+ie(ve.value)+"」的配置项。 ",1))]),_:2},1032,["name","tab"]))),128))]),_:1},8,["value"])]),_:1}),N("div",dr,[Q.value?(r(),P(ne(ct),{key:0,type:"warning",round:"",size:"small"},{default:pe(()=>[ue(" 有 "+ie(ce.value)+" 项未保存修改 ",1)]),_:1})):(r(),P(ne(ct),{key:1,type:"success",round:"",size:"small"},{default:pe(()=>[...t[14]||(t[14]=[ue("配置已是最新",-1)])]),_:1})),t[19]||(t[19]=N("span",{class:"actions-spacer"},null,-1)),Re(ne(Ne),{tertiary:"",onClick:J},{default:pe(()=>[...t[15]||(t[15]=[ue("导出配置",-1)])]),_:1}),Re(ne(Ne),{tertiary:"",onClick:ae},{default:pe(()=>[...t[16]||(t[16]=[ue("导入配置",-1)])]),_:1}),N("input",{ref_key:"importInput",ref:z,type:"file",accept:"application/json,.json",class:"hidden-file",onChange:H},null,544),Re(ne(Ne),{tertiary:"",onClick:Ie},{default:pe(()=>[...t[17]||(t[17]=[ue("放弃修改",-1)])]),_:1}),Re(ne(Ne),{type:"primary",loading:L.value,disabled:!Q.value||!!B.value,onClick:Me},{default:pe(()=>[...t[18]||(t[18]=[ue(" 保存配置 ",-1)])]),_:1},8,["loading","disabled"])])],64))]),_:1},8,["show"]))}}),kr=Hn(ur,[["__scopeId","data-v-913ebf68"]]);export{kr as default};
