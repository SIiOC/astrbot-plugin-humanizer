import{v as mn,x as nt,y as gn,d as Ee,z as hn,A as yn,D as xn,e as B,E as ht,G as _n,b as L,H as Vt,J as jt,K as Et,L as Nt,N as c,O as qe,o,k as R,m as Ve,P as K,Q as pt,R as Dt,S as Ft,T as vt,U as Mt,f as be,V as Me,W as ke,X as Ye,p as Qe,B as Le,Y as Ze,Z as Te,$ as ee,c as h,a0 as Fe,a1 as je,a2 as Wt,a3 as yt,a4 as at,a5 as M,a6 as wn,a7 as xt,a8 as _t,a9 as Sn,aa as Ut,ab as kn,F as te,ac as Cn,ad as Tn,ae as Rn,af as C,ag as fe,ah as On,ai as rt,aj as it,g as Ht,ak as zn,al as $n,am as wt,an as Pn,ao as Pe,ap as tt,aq as In,ar as Bn,as as An,at as Ln,au as Vn,u as jn,av as En,aw as Nn,w as ce,i as Z,l as ie,t as oe,a as ye,h as Ce,r as Xe,C as Dn,ax as Fn,ay as Mn,n as St,I as Wn,s as Un,_ as Hn}from"./index-N_71KXuz.js";import{t as Jn,c as Kn,T as ft}from"./Tag-CV5HvhYE.js";import{u as kt,A as ot,S as qn}from"./Spin-DnxAO9ee.js";import{S as Gn}from"./Select-Dfyr6TH1.js";import{T as Xn}from"./Tooltip-D68pcXvX.js";import{u as Yn}from"./composables-DWxCPVdl.js";import{s as Qn}from"./prop-CUltvu8b.js";import{A as mt}from"./Add-CADDxg7R.js";import{s as Zn,S as ea}from"./Space-D0nIox1Z.js";import{S as Ct}from"./Switch-DH5ykkEX.js";import{C as ta}from"./ChevronLeft-CQkHB5aJ.js";import{C as na}from"./ChevronRight-B-GuDpyp.js";import"./Popover-CZQQ2sgP.js";var aa=/\s/;function ra(e){for(var l=e.length;l--&&aa.test(e.charAt(l)););return l}var ia=/^\s+/;function oa(e){return e&&e.slice(0,ra(e)+1).replace(ia,"")}var Tt=NaN,sa=/^[-+]0x[0-9a-f]+$/i,la=/^0b[01]+$/i,da=/^0o[0-7]+$/i,ua=parseInt;function Rt(e){if(typeof e=="number")return e;if(mn(e))return Tt;if(nt(e)){var l=typeof e.valueOf=="function"?e.valueOf():e;e=nt(l)?l+"":l}if(typeof e!="string")return e===0?e:+e;e=oa(e);var p=la.test(e);return p||da.test(e)?ua(e.slice(2),p?2:8):sa.test(e)?Tt:+e}var st=function(){return gn.Date.now()},ca="Expected a function",fa=Math.max,ba=Math.min;function pa(e,l,p){var k,v,z,_,y,P,w=0,g=!1,$=!1,D=!0;if(typeof e!="function")throw new TypeError(ca);l=Rt(l)||0,nt(p)&&(g=!!p.leading,$="maxWait"in p,z=$?fa(Rt(p.maxWait)||0,l):z,D="trailing"in p?!!p.trailing:D);function X(x){var F=k,Q=v;return k=v=void 0,w=x,_=e.apply(Q,F),_}function G(x){return w=x,y=setTimeout(j,l),g?X(x):_}function V(x){var F=x-P,Q=x-w,q=l-F;return $?ba(q,z-Q):q}function W(x){var F=x-P,Q=x-w;return P===void 0||F>=l||F<0||$&&Q>=z}function j(){var x=st();if(W(x))return de(x);y=setTimeout(j,V(x))}function de(x){return y=void 0,D&&k?X(x):(k=v=void 0,_)}function me(){y!==void 0&&clearTimeout(y),w=0,k=P=v=y=void 0}function se(){return y===void 0?_:de(st())}function Y(){var x=st(),F=W(x);if(k=arguments,v=this,P=x,F){if(y===void 0)return G(P);if($)return clearTimeout(y),y=setTimeout(j,l),X(P)}return y===void 0&&(y=setTimeout(j,l)),_}return Y.cancel=me,Y.flush=se,Y}var va="Expected a function";function ma(e,l,p){var k=!0,v=!0;if(typeof e!="function")throw new TypeError(va);return nt(p)&&(k="leading"in p?!!p.leading:k,v="trailing"in p?!!p.trailing:v),pa(e,l,{leading:k,maxWait:l,trailing:v})}const ga=ht(".v-x-scroll",{overflow:"auto",scrollbarWidth:"none"},[ht("&::-webkit-scrollbar",{width:0,height:0})]),ha=Ee({name:"XScroll",props:{disabled:Boolean,onScroll:Function},setup(){const e=B(null);function l(v){!(v.currentTarget.offsetWidth<v.currentTarget.scrollWidth)||v.deltaY===0||(v.currentTarget.scrollLeft+=v.deltaY+v.deltaX,v.preventDefault())}const p=yn();return ga.mount({id:"vueuc/x-scroll",head:!0,anchorMetaName:xn,ssr:p}),Object.assign({selfRef:e,handleWheel:l},{scrollTo(...v){var z;(z=e.value)===null||z===void 0||z.scrollTo(...v)}})},render(){return hn("div",{ref:"selfRef",onScroll:this.onScroll,onWheel:this.disabled?void 0:this.handleWheel,class:"v-x-scroll"},this.$slots)}});var ya=Ee({name:"Remove",render(){return(()=>{const e=_n("a77472467b8adb0a");return e[0]||(e[0]=L("svg",{xmlns:"http://www.w3.org/2000/svg",viewBox:"0 0 512 512"},[L("line",{x1:"400",y1:"256",x2:"112",y2:"256",style:`
        fill: none;
        stroke: currentColor;
        stroke-linecap: round;
        stroke-linejoin: round;
        stroke-width: 32px;
      `})],-1))})()}});function xa(){return{inputWidth:"64px"}}const _a=Vt({name:"DynamicTags",common:Nt,peers:{Input:Et,Button:jt,Tag:Jn,Space:Zn},self:xa});var wa=c("dynamic-tags",[c("input",{minWidth:"var(--n-input-width)"})]);const Sa={...qe.props,...Kn,size:String,closable:{type:Boolean,default:!0},defaultValue:{type:Array,default:()=>[]},value:Array,inputClass:String,inputStyle:[String,Object],inputProps:Object,max:Number,tagClass:String,tagStyle:[String,Object],renderTag:Function,onCreate:{type:Function,default:e=>e},"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onChange:[Function,Array]};var ka=Ee({name:"DynamicTags",props:Sa,slots:Object,setup(e){const{mergedClsPrefixRef:l,inlineThemeDisabled:p,mergedComponentPropsRef:k}=pt(e),v=be(()=>{var O,S;return e.size||((S=(O=k==null?void 0:k.value)==null?void 0:O.DynamicTags)==null?void 0:S.size)||"medium"}),{localeRef:z}=Dt("DynamicTags"),_=Ft(e),{mergedDisabledRef:y}=_,P=B(""),w=B(!1),g=B(!0),$=B(null),D=qe("DynamicTags","-dynamic-tags",wa,_a,e,l),X=B(e.defaultValue),G=Te(e,"value"),V=vt(G,X),W=be(()=>z.value.add),j=be(()=>Qn(v.value)),de=be(()=>y.value||!!e.max&&V.value.length>=e.max);function me(O){const{onChange:S,"onUpdate:value":H,onUpdateValue:E}=e,{nTriggerFormInput:Ie,nTriggerFormChange:Re}=_;S&&ke(S,O),E&&ke(E,O),H&&ke(H,O),X.value=O,Ie(),Re()}function se(O){const S=V.value.slice(0);S.splice(O,1),me(S)}function Y(O){var S;if(!((S=$.value)!=null&&S.isCompositing))switch(O.key){case"Enter":x()}}function x(O){const S=O??P.value;if(S){const H=V.value.slice(0);H.push(e.onCreate(S)),me(H)}w.value=!1,g.value=!0,P.value=""}function F(){x()}function Q(){w.value=!0,Me(()=>{var O;(O=$.value)==null||O.focus(),g.value=!1})}const q=be(()=>{const{self:{inputWidth:O}}=D.value;return{"--n-input-width":O}}),U=p?Mt("dynamic-tags",void 0,q,e):void 0;return{mergedClsPrefix:l,inputInstRef:$,localizedAdd:W,inputSize:j,mergedSize:v,inputValue:P,showInput:w,inputForceFocused:g,mergedValue:V,mergedDisabled:y,triggerDisabled:de,handleInputKeyDown:Y,handleAddClick:Q,handleInputBlur:F,handleCloseClick:se,handleInputConfirm:x,mergedTheme:D,cssVars:p?void 0:q,themeClass:U==null?void 0:U.themeClass,onRender:U==null?void 0:U.onRender}},render(){const{mergedTheme:e,cssVars:l,mergedClsPrefix:p,onRender:k,renderTag:v}=this;return k==null||k(),o(),R(ea,{class:K([`${p}-dynamic-tags`,this.themeClass]),size:"small",style:Ve(l),theme:e.peers.Space,themeOverrides:e.peerOverrides.Space,itemStyle:"display: flex;"},{default:()=>{const{mergedTheme:z,tagClass:_,tagStyle:y,type:P,round:w,mergedSize:g,color:$,closable:D,mergedDisabled:X,showInput:G,inputValue:V,inputClass:W,inputStyle:j,inputSize:de,inputForceFocused:me,triggerDisabled:se,handleInputKeyDown:Y,handleInputBlur:x,handleAddClick:F,handleCloseClick:Q,handleInputConfirm:q,$slots:U}=this;return this.mergedValue.map((O,S)=>v?v(O,S):(o(),R(ft,{key:S,theme:z.peers.Tag,themeOverrides:z.peerOverrides.Tag,class:K(_),style:Ve(y),type:P,round:w,size:g,color:$,closable:D,disabled:X,onClose:()=>{Q(S)}},{default:()=>typeof O=="string"?O:O.label},1032,["theme","themeOverrides","class","style","type","round","size","color","closable","disabled","onClose"]))).concat(G?U.input?U.input({submit:q,deactivate:x}):(o(),R(Ye,Qe({key:2,placeholder:"",size:de,style:j,class:W,autosize:!0},this.inputProps,{ref:"inputInstRef",value:V,onUpdateValue:O=>{this.inputValue=O},theme:z.peers.Input,themeOverrides:z.peerOverrides.Input,onKeydown:Y,onBlur:x,internalForceFocus:me}),null,16,["size","style","class","value","onUpdateValue","theme","themeOverrides","onKeydown","onBlur","internalForceFocus"])):U.trigger?U.trigger({activate:F,disabled:se}):(o(),R(Le,{key:3,dashed:!0,disabled:se,theme:z.peers.Button,themeOverrides:z.peerOverrides.Button,size:de,onClick:F},{icon:()=>(o(),R(Ze,{clsPrefix:p},{default:()=>(o(),R(mt))},1032,["clsPrefix"]))},1032,["disabled","theme","themeOverrides","size","onClick"])))}},1032,["class","style","theme","themeOverrides"])}});function Ca(e){const{textColorDisabled:l}=e;return{iconColorDisabled:l}}const Ta=Vt({name:"InputNumber",common:Nt,peers:{Button:jt,Input:Et},self:Ca});var Ra=ee([c("input-number-suffix",`
 display: inline-block;
 margin-right: 10px;
 `),c("input-number-prefix",`
 display: inline-block;
 margin-left: 10px;
 `)]);function Oa(e){return e==null||typeof e=="string"&&e.trim()===""?null:Number(e)}function za(e){return e.includes(".")&&(/^(-)?\d+.*(\.|0)$/.test(e)||/^-?\d*$/.test(e))||e==="-"||e==="-0"}function lt(e){return e==null?!0:!Number.isNaN(e)}function Ot(e,l){return typeof e!="number"?"":l===void 0?String(e):e.toFixed(l)}function dt(e){if(e===null)return null;if(typeof e=="number")return e;{const l=Number(e);return Number.isNaN(l)?null:l}}const zt=800,$t=100,$a={...qe.props,autofocus:Boolean,loading:{type:Boolean,default:void 0},placeholder:String,defaultValue:{type:Number,default:null},value:Number,step:{type:[Number,String],default:1},min:[Number,String],max:[Number,String],size:String,disabled:{type:Boolean,default:void 0},validator:Function,bordered:{type:Boolean,default:void 0},showButton:{type:Boolean,default:!0},buttonPlacement:{type:String,default:"right"},inputProps:Object,readonly:Boolean,clearable:Boolean,keyboard:{type:Object,default:{}},updateValueOnInput:{type:Boolean,default:!0},round:{type:Boolean,default:void 0},parse:Function,format:Function,precision:Number,status:String,"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onFocus:[Function,Array],onBlur:[Function,Array],onClear:[Function,Array],onChange:[Function,Array]};var Pa=Ee({name:"InputNumber",props:$a,slots:Object,setup(e){const{mergedBorderedRef:l,mergedClsPrefixRef:p,mergedRtlRef:k,mergedComponentPropsRef:v}=pt(e),z=qe("InputNumber","-input-number",Ra,Ta,e,p),{localeRef:_}=Dt("InputNumber"),y=Ft(e,{mergedSize:r=>{var I,N;const{size:s}=e;if(s)return s;const{mergedSize:u}=r||{};if(u!=null&&u.value)return u.value;const m=(N=(I=v==null?void 0:v.value)==null?void 0:I.InputNumber)==null?void 0:N.size;return m||"medium"}}),{mergedSizeRef:P,mergedDisabledRef:w,mergedStatusRef:g}=y,$=B(null),D=B(null),X=B(null),G=B(e.defaultValue),V=Te(e,"value"),W=vt(V,G),j=B(""),de=r=>{const s=String(r).split(".")[1];return s?s.length:0},me=r=>{const s=[e.min,e.max,e.step,r].map(u=>u===void 0?0:de(u));return Math.max(...s)},se=Fe(()=>{const{placeholder:r}=e;return r!==void 0?r:_.value.placeholder}),Y=Fe(()=>{const r=dt(e.step);return r!==null?r===0?1:Math.abs(r):1}),x=Fe(()=>{const r=dt(e.min);return r!==null?r:null}),F=Fe(()=>{const r=dt(e.max);return r!==null?r:null}),Q=()=>{const{value:r}=W;if(lt(r)){const{format:s,precision:u}=e;s?j.value=s(r):r===null||u===void 0||de(r)>u?j.value=Ot(r,void 0):j.value=Ot(r,u)}else j.value=String(r)};Q();const q=r=>{const{value:s}=W;if(r===s){Q();return}const{"onUpdate:value":u,onUpdateValue:m,onChange:I}=e,{nTriggerFormInput:N,nTriggerFormChange:ne}=y;I&&ke(I,r),m&&ke(m,r),u&&ke(u,r),G.value=r,N(),ne()},U=({offset:r,doUpdateIfValid:s,fixPrecision:u,isInputing:m})=>{const{value:I}=j;if(m&&za(I))return!1;const N=(e.parse||Oa)(I);if(N===null)return s&&q(null),null;if(lt(N)){const ne=de(N),{precision:J}=e;if(J!==void 0&&J<ne&&!u)return!1;let ae=Number.parseFloat((N+r).toFixed(J??me(N)));if(lt(ae)){const{value:A}=F,{value:ge}=x;if(A!==null&&ae>A){if(!s||m)return!1;ae=A}if(ge!==null&&ae<ge){if(!s||m)return!1;ae=ge}return e.validator&&!e.validator(ae)?!1:(s&&q(ae),ae)}}return!1},O=Fe(()=>U({offset:0,doUpdateIfValid:!1,isInputing:!1,fixPrecision:!1})===!1),S=Fe(()=>{const{value:r}=W;if(e.validator&&r===null)return!1;const{value:s}=Y;return U({offset:-s,doUpdateIfValid:!1,isInputing:!1,fixPrecision:!1})!==!1}),H=Fe(()=>{const{value:r}=W;if(e.validator&&r===null)return!1;const{value:s}=Y;return U({offset:+s,doUpdateIfValid:!1,isInputing:!1,fixPrecision:!1})!==!1});function E(r){const{onFocus:s}=e,{nTriggerFormFocus:u}=y;s&&ke(s,r),u()}function Ie(r){var I,N;if(r.target===((I=$.value)==null?void 0:I.wrapperElRef))return;const s=U({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0});if(s!==!1){const ne=(N=$.value)==null?void 0:N.inputElRef;ne&&(ne.value=String(s||"")),W.value===s&&Q()}else Q();const{onBlur:u}=e,{nTriggerFormBlur:m}=y;u&&ke(u,r),m(),Me(()=>{Q()})}function Re(r){const{onClear:s}=e;s&&ke(s,r)}function Be(){const{value:r}=H;if(!r){Ae();return}const{value:s}=W;if(s===null)e.validator||q(We());else{const{value:u}=Y;U({offset:u,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})}}function _e(){const{value:r}=S;if(!r){De();return}const{value:s}=W;if(s===null)e.validator||q(We());else{const{value:u}=Y;U({offset:-u,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})}}const Ge=E,we=Ie;function We(){if(e.validator)return null;const{value:r}=x,{value:s}=F;return r!==null?Math.max(0,r):s!==null?Math.min(0,s):0}function Ue(r){Re(r),q(null)}function He(r){var s,u,m;(s=X.value)!=null&&s.$el.contains(r.target)&&r.preventDefault(),(u=D.value)!=null&&u.$el.contains(r.target)&&r.preventDefault(),(m=$.value)==null||m.activate()}let pe=null,xe=null,Ne=null;function De(){Ne&&(window.clearTimeout(Ne),Ne=null),pe&&(window.clearInterval(pe),pe=null)}let Oe=null;function Ae(){Oe&&(window.clearTimeout(Oe),Oe=null),xe&&(window.clearInterval(xe),xe=null)}function ze(){De(),Ne=window.setTimeout(()=>{pe=window.setInterval(()=>{_e()},$t)},zt),yt("mouseup",document,De,{once:!0})}function $e(){Ae(),Oe=window.setTimeout(()=>{xe=window.setInterval(()=>{Be()},$t)},zt),yt("mouseup",document,Ae,{once:!0})}const Je=()=>{xe||Be()},Ke=()=>{pe||_e()};function a(r){var s,u;if(r.key==="Enter"){if(r.target===((s=$.value)==null?void 0:s.wrapperElRef))return;U({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})!==!1&&((u=$.value)==null||u.deactivate())}else if(r.key==="ArrowUp"){if(!H.value||e.keyboard.ArrowUp===!1)return;r.preventDefault(),U({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})!==!1&&Be()}else if(r.key==="ArrowDown"){if(!S.value||e.keyboard.ArrowDown===!1)return;r.preventDefault(),U({offset:0,doUpdateIfValid:!0,isInputing:!1,fixPrecision:!0})!==!1&&_e()}}function t(r){j.value=r,e.updateValueOnInput&&!e.format&&!e.parse&&e.precision===void 0&&U({offset:0,doUpdateIfValid:!0,isInputing:!0,fixPrecision:!1})}je(W,()=>{Q()});const d={focus:()=>{var r;return(r=$.value)==null?void 0:r.focus()},blur:()=>{var r;return(r=$.value)==null?void 0:r.blur()},select:()=>{var r;return(r=$.value)==null?void 0:r.select()}},b=Wt("InputNumber",k,p);return{...d,rtlEnabled:b,inputInstRef:$,minusButtonInstRef:D,addButtonInstRef:X,mergedClsPrefix:p,mergedBordered:l,uncontrolledValue:G,mergedValue:W,mergedPlaceholder:se,displayedValueInvalid:O,mergedSize:P,mergedDisabled:w,displayedValue:j,addable:H,minusable:S,mergedStatus:g,handleFocus:Ge,handleBlur:we,handleClear:Ue,handleMouseDown:He,handleAddClick:Je,handleMinusClick:Ke,handleAddMousedown:$e,handleMinusMousedown:ze,handleKeyDown:a,handleUpdateDisplayedValue:t,mergedTheme:z,inputThemeOverrides:{paddingSmall:"0 8px 0 10px",paddingMedium:"0 8px 0 12px",paddingLarge:"0 8px 0 14px"},buttonThemeOverrides:be(()=>{const{self:{iconColorDisabled:r}}=z.value,[s,u,m,I]=wn(r);return{textColorTextDisabled:`rgb(${s}, ${u}, ${m})`,opacityDisabled:`${I}`}})}},render(){const{mergedClsPrefix:e,$slots:l}=this,p=()=>(o(),R(_t,{text:!0,disabled:!this.minusable||this.mergedDisabled||this.readonly,focusable:!1,theme:this.mergedTheme.peers.Button,themeOverrides:this.mergedTheme.peerOverrides.Button,builtinThemeOverrides:this.buttonThemeOverrides,onClick:this.handleMinusClick,onMousedown:this.handleMinusMousedown,ref:"minusButtonInstRef"},{icon:()=>xt(l["minus-icon"],()=>[(o(),R(Ze,{clsPrefix:e},{default:()=>(o(),R(ya))},1032,["clsPrefix"]))])},1032,["disabled","theme","themeOverrides","builtinThemeOverrides","onClick","onMousedown"])),k=()=>(o(),R(_t,{text:!0,disabled:!this.addable||this.mergedDisabled||this.readonly,focusable:!1,theme:this.mergedTheme.peers.Button,themeOverrides:this.mergedTheme.peerOverrides.Button,builtinThemeOverrides:this.buttonThemeOverrides,onClick:this.handleAddClick,onMousedown:this.handleAddMousedown,ref:"addButtonInstRef"},{icon:()=>xt(l["add-icon"],()=>[(o(),R(Ze,{clsPrefix:e},{default:()=>(o(),R(mt))},1032,["clsPrefix"]))])},1032,["disabled","theme","themeOverrides","builtinThemeOverrides","onClick","onMousedown"]));return o(),h("div",{class:K([`${e}-input-number`,this.rtlEnabled&&`${e}-input-number--rtl`])},[(o(),R(Ye,{ref:"inputInstRef",autofocus:this.autofocus,status:this.mergedStatus,bordered:this.mergedBordered,loading:this.loading,value:this.displayedValue,onUpdateValue:this.handleUpdateDisplayedValue,theme:this.mergedTheme.peers.Input,themeOverrides:this.mergedTheme.peerOverrides.Input,builtinThemeOverrides:this.inputThemeOverrides,size:this.mergedSize,placeholder:this.mergedPlaceholder,disabled:this.mergedDisabled,readonly:this.readonly,round:this.round,textDecoration:this.displayedValueInvalid?"line-through":void 0,onFocus:this.handleFocus,onBlur:this.handleBlur,onKeydown:this.handleKeyDown,onMousedown:this.handleMouseDown,onClear:this.handleClear,clearable:this.clearable,inputProps:this.inputProps,internalLoadingBeforeSuffix:!0},{prefix:()=>{var v;return this.showButton&&this.buttonPlacement==="both"?[p(),at(l.prefix,z=>z?(o(),h("span",{key:1,class:K(`${e}-input-number-prefix`)},[M(()=>z)],2)):null)]:(v=l.prefix)==null?void 0:v.call(l)},suffix:()=>{var v;return this.showButton?[at(l.suffix,z=>z?(o(),h("span",{key:2,class:K(`${e}-input-number-suffix`)},[M(()=>z)],2)):null),this.buttonPlacement==="right"?p():null,k()]:(v=l.suffix)==null?void 0:v.call(l)}},1032,["autofocus","status","bordered","loading","value","onUpdateValue","theme","themeOverrides","builtinThemeOverrides","size","placeholder","disabled","readonly","round","textDecoration","onFocus","onBlur","onKeydown","onMousedown","onClear","clearable","inputProps"]))],2)}});const gt=Sn("n-tabs"),Jt={tab:[String,Number,Object,Function],name:{type:[String,Number],required:!0},disabled:Boolean,displayDirective:{type:String,default:"if"},closable:{type:Boolean,default:void 0},tabProps:Object,label:[String,Number,Object,Function]};var Ia=Ee({__TAB_PANE__:!0,name:"TabPane",alias:["TabPanel"],props:Jt,slots:Object,setup(e){const l=Ut(gt,null);return l||kn("tab-pane","`n-tab-pane` must be placed inside `n-tabs`."),{style:l.paneStyleRef,class:l.paneClassRef,mergedClsPrefix:l.mergedClsPrefixRef}},render(){return o(),h("div",{class:K([`${this.mergedClsPrefix}-tab-pane`,this.class]),style:Ve(this.style)},[M(()=>{var e,l;return(l=(e=this.$slots).default)==null?void 0:l.call(e)})],6)}});const Ba=["data-name","data-disabled"],Aa={internalLeftPadded:Boolean,internalAddable:Boolean,internalCreatedByPane:Boolean,...Rn(Jt,["displayDirective"])};var bt=Ee({__TAB__:!0,inheritAttrs:!1,name:"Tab",props:Aa,setup(e){const{mergedClsPrefixRef:l,valueRef:p,typeRef:k,closableRef:v,tabStyleRef:z,addTabStyleRef:_,tabClassRef:y,addTabClassRef:P,tabChangeIdRef:w,onBeforeLeaveRef:g,triggerRef:$,handleAdd:D,activateTab:X,handleClose:G}=Ut(gt);return{trigger:$,mergedClosable:be(()=>{if(e.internalAddable)return!1;const{closable:V}=e;return V===void 0?v.value:V}),style:z,addStyle:_,tabClass:y,addTabClass:P,clsPrefix:l,value:p,type:k,handleClose(V){V.stopPropagation(),!e.disabled&&G(e.name)},activateTab(){if(e.disabled)return;if(e.internalAddable){D();return}const{name:V}=e,W=++w.id;if(V!==p.value){const{value:j}=g;j?Promise.resolve(j(e.name,p.value)).then(de=>{de&&w.id===W&&X(V)}):X(V)}}}},render(){const{internalAddable:e,clsPrefix:l,name:p,disabled:k,label:v,tab:z,value:_,mergedClosable:y,trigger:P,$slots:{default:w}}=this,g=v??z;return o(),h("div",{class:K(`${l}-tabs-tab-wrapper`)},[this.internalLeftPadded?(o(),h("div",{key:0,class:K(`${l}-tabs-tab-pad`)},null,2)):M(()=>null),(o(),h("div",Qe({key:p,"data-name":p,"data-disabled":k?!0:void 0},Qe({class:[`${l}-tabs-tab`,_===p&&`${l}-tabs-tab--active`,k&&`${l}-tabs-tab--disabled`,y&&`${l}-tabs-tab--closable`,e&&`${l}-tabs-tab--addable`,e?this.addTabClass:this.tabClass],onClick:P==="click"?this.activateTab:void 0,onMouseenter:P==="hover"?this.activateTab:void 0,style:e?this.addStyle:this.style},this.internalCreatedByPane?this.tabProps||{}:this.$attrs)),[L("span",{class:K(`${l}-tabs-tab__label`)},[e?(o(),h(te,{key:0},[L("div",{class:K(`${l}-tabs-tab__height-placeholder`)}," ",2),(o(),R(Ze,{clsPrefix:l},{default:()=>(o(),R(mt))},1032,["clsPrefix"]))],64)):(o(),h(te,{key:1},[w?(o(),h(te,{key:0},[M(()=>w())],64)):(o(),h(te,{key:1},[typeof g=="object"?(o(),h(te,{key:0},[M(()=>g)],64)):(o(),h(te,{key:1},[M(()=>Cn(g??p))],64))],64))],64))],2),y&&this.type==="card"?(o(),R(Tn,{key:0,clsPrefix:l,class:K(`${l}-tabs-tab__close`),onClick:this.handleClose,disabled:k},null,8,["clsPrefix","class","onClick","disabled"])):M(()=>null)],16,Ba))],2)}}),La=c("tabs",`
 box-sizing: border-box;
 width: 100%;
 display: flex;
 flex-direction: column;
 transition:
 background-color .3s var(--n-bezier),
 border-color .3s var(--n-bezier);
`,[ee("&.transition-disabled",[c("tabs-tab",`
 transition: none !important;
 `),c("tabs-nav-scroll-content",`
 transition: none !important;
 `),c("tabs-tab-pad",`
 transition: none !important;
 `)]),C("segment-type",[c("tabs-rail",[ee("&.transition-disabled",[c("tabs-capsule",`
 transition: none;
 `)])])]),C("top",[c("tab-pane",`
 padding: var(--n-pane-padding-top) var(--n-pane-padding-right) var(--n-pane-padding-bottom) var(--n-pane-padding-left);
 `)]),C("left",[c("tab-pane",`
 padding: var(--n-pane-padding-right) var(--n-pane-padding-bottom) var(--n-pane-padding-left) var(--n-pane-padding-top);
 `)]),C("left, right",`
 flex-direction: row;
 `,[c("tabs-bar",`
 width: 2px;
 right: 0;
 transition:
 top .2s var(--n-bezier),
 max-height .2s var(--n-bezier),
 background-color .3s var(--n-bezier);
 `),c("tabs-tab",`
 padding: var(--n-tab-padding-vertical); 
 `)]),C("right",`
 flex-direction: row-reverse;
 `,[c("tab-pane",`
 padding: var(--n-pane-padding-left) var(--n-pane-padding-top) var(--n-pane-padding-right) var(--n-pane-padding-bottom);
 `),c("tabs-bar",`
 left: 0;
 `)]),C("bottom",`
 flex-direction: column-reverse;
 justify-content: flex-end;
 `,[c("tab-pane",`
 padding: var(--n-pane-padding-bottom) var(--n-pane-padding-right) var(--n-pane-padding-top) var(--n-pane-padding-left);
 `),c("tabs-bar",`
 top: 0;
 `)]),c("tabs-rail",`
 position: relative;
 padding: 3px;
 border-radius: var(--n-tab-border-radius);
 width: 100%;
 background-color: var(--n-color-segment);
 transition: background-color .3s var(--n-bezier);
 display: flex;
 align-items: center;
 `,[c("tabs-capsule",`
 border-radius: var(--n-tab-border-radius);
 position: absolute;
 left: 0;
 top: 0;
 pointer-events: none;
 background-color: var(--n-tab-color-segment);
 box-shadow: 0 1px 3px 0 rgba(0, 0, 0, .08);
 transition: transform 0.3s var(--n-bezier);
 `),c("tabs-tab-wrapper",`
 flex-basis: 0;
 flex-grow: 1;
 display: flex;
 align-items: center;
 justify-content: center;
 `,[c("tabs-tab",`
 overflow: hidden;
 border-radius: var(--n-tab-border-radius);
 width: 100%;
 display: flex;
 align-items: center;
 justify-content: center;
 `,[C("active",`
 font-weight: var(--n-font-weight-strong);
 color: var(--n-tab-text-color-active);
 `),ee("&:hover",`
 color: var(--n-tab-text-color-hover);
 `)])])]),C("flex",[c("tabs-nav",`
 width: 100%;
 position: relative;
 `,[c("tabs-wrapper",`
 width: 100%;
 `,[c("tabs-tab",`
 margin-right: 0;
 `)])])]),c("tabs-nav",`
 box-sizing: border-box;
 line-height: 1.5;
 display: flex;
 transition: border-color .3s var(--n-bezier);
 `,[fe("prefix, suffix",`
 display: flex;
 align-items: center;
 `),fe("prefix","padding-right: 16px;"),fe("suffix","padding-left: 16px;")]),C("top, bottom",[ee(">",[c("tabs-nav",[c("tabs-nav-scroll-wrapper",[ee("&::before",`
 top: 0;
 bottom: 0;
 left: 0;
 width: 20px;
 `),ee("&::after",`
 top: 0;
 bottom: 0;
 right: 0;
 width: 20px;
 `),C("shadow-start",[ee("&::before",`
 box-shadow: inset 10px 0 8px -8px rgba(0, 0, 0, .12);
 `)]),C("shadow-end",[ee("&::after",`
 box-shadow: inset -10px 0 8px -8px rgba(0, 0, 0, .12);
 `)])])])])]),C("left, right",[c("tabs-nav-scroll-content",`
 flex-direction: column;
 `),ee(">",[c("tabs-nav",[c("tabs-nav-scroll-wrapper",[ee("&::before",`
 top: 0;
 left: 0;
 right: 0;
 height: 20px;
 `),ee("&::after",`
 bottom: 0;
 left: 0;
 right: 0;
 height: 20px;
 `),C("shadow-start",[ee("&::before",`
 box-shadow: inset 0 10px 8px -8px rgba(0, 0, 0, .12);
 `)]),C("shadow-end",[ee("&::after",`
 box-shadow: inset 0 -10px 8px -8px rgba(0, 0, 0, .12);
 `)])])])])]),c("tabs-nav-scroll-wrapper",`
 flex: 1;
 position: relative;
 overflow: hidden;
 `,[c("tabs-nav-y-scroll",`
 height: 100%;
 width: 100%;
 overflow-y: auto; 
 scrollbar-width: none;
 `,[ee("&::-webkit-scrollbar, &::-webkit-scrollbar-track-piece, &::-webkit-scrollbar-thumb",`
 width: 0;
 height: 0;
 display: none;
 `)]),ee("&::before, &::after",`
 transition: box-shadow .3s var(--n-bezier);
 pointer-events: none;
 content: "";
 position: absolute;
 z-index: 1;
 `),ee("&.transition-disabled",[ee("&::before, &::after",`
 transition: none;
 `)])]),c("tabs-nav-scroll-content",`
 display: flex;
 position: relative;
 min-width: 100%;
 min-height: 100%;
 width: fit-content;
 box-sizing: border-box;
 `),c("tabs-wrapper",`
 display: inline-flex;
 flex-wrap: nowrap;
 position: relative;
 `),c("tabs-tab-wrapper",`
 display: flex;
 flex-wrap: nowrap;
 flex-shrink: 0;
 flex-grow: 0;
 `),c("tabs-tab",`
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
 `,[C("disabled",{cursor:"not-allowed"}),fe("close",`
 margin-inline-start: 6px;
 transition:
 background-color .3s var(--n-bezier),
 color .3s var(--n-bezier);
 `),fe("label",`
 display: flex;
 align-items: center;
 z-index: 1;
 `)]),c("tabs-bar",`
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
 `,[ee("&.transition-disabled",`
 transition: none;
 `),C("disabled",`
 background-color: var(--n-tab-text-color-disabled)
 `)]),c("tabs-pane-wrapper",`
 position: relative;
 overflow: hidden;
 transition: max-height .2s var(--n-bezier);
 `),c("tab-pane",`
 color: var(--n-pane-text-color);
 width: 100%;
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier),
 opacity .2s var(--n-bezier);
 left: 0;
 right: 0;
 top: 0;
 `,[ee("&.next-transition-leave-active, &.prev-transition-leave-active, &.next-transition-enter-active, &.prev-transition-enter-active",`
 transition:
 color .3s var(--n-bezier),
 background-color .3s var(--n-bezier),
 transform .2s var(--n-bezier),
 opacity .2s var(--n-bezier);
 `),ee("&.next-transition-leave-active, &.prev-transition-leave-active",`
 position: absolute;
 `),ee("&.next-transition-enter-from, &.prev-transition-leave-to",`
 transform: translateX(32px);
 opacity: 0;
 `),ee("&.next-transition-leave-to, &.prev-transition-enter-from",`
 transform: translateX(-32px);
 opacity: 0;
 `),ee("&.next-transition-leave-from, &.next-transition-enter-to, &.prev-transition-leave-from, &.prev-transition-enter-to",`
 transform: translateX(0);
 opacity: 1;
 `)]),c("tabs-tab-pad",`
 box-sizing: border-box;
 width: var(--n-tab-gap);
 flex-grow: 0;
 flex-shrink: 0;
 `),C("line-type, bar-type",[c("tabs-tab",`
 font-weight: var(--n-tab-font-weight);
 box-sizing: border-box;
 vertical-align: bottom;
 `,[ee("&:hover",{color:"var(--n-tab-text-color-hover)"}),C("active",`
 color: var(--n-tab-text-color-active);
 font-weight: var(--n-tab-font-weight-active);
 `),C("disabled",{color:"var(--n-tab-text-color-disabled)"})])]),c("tabs-nav",[fe("prefix, suffix",`
 border-color: var(--n-tab-border-color);
 `),c("tabs-nav-scroll-content",`
 border-color: var(--n-tab-border-color);
 `),C("line-type",[C("top",[fe("prefix, suffix",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),c("tabs-nav-scroll-content",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),c("tabs-bar",`
 bottom: -1px;
 `)]),C("left",[fe("prefix, suffix",`
 border-right: 1px solid var(--n-tab-border-color);
 `),c("tabs-nav-scroll-content",`
 border-right: 1px solid var(--n-tab-border-color);
 `),c("tabs-bar",`
 right: -1px;
 `)]),C("right",[fe("prefix, suffix",`
 border-left: 1px solid var(--n-tab-border-color);
 `),c("tabs-nav-scroll-content",`
 border-left: 1px solid var(--n-tab-border-color);
 `),c("tabs-bar",`
 left: -1px;
 `)]),C("bottom",[fe("prefix, suffix",`
 border-top: 1px solid var(--n-tab-border-color);
 `),c("tabs-nav-scroll-content",`
 border-top: 1px solid var(--n-tab-border-color);
 `),c("tabs-bar",`
 top: -1px;
 `)]),fe("prefix, suffix",`
 transition: border-color .3s var(--n-bezier);
 `),c("tabs-nav-scroll-content",`
 transition: border-color .3s var(--n-bezier);
 `),c("tabs-bar",`
 border-radius: 0;
 `)]),C("card-type",[fe("prefix, suffix",`
 transition: border-color .3s var(--n-bezier);
 `),c("tabs-pad",`
 flex-grow: 1;
 transition: border-color .3s var(--n-bezier);
 `),c("tabs-tab-pad",`
 transition: border-color .3s var(--n-bezier);
 `),c("tabs-tab",`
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
 `,[C("addable",`
 padding-left: 8px;
 padding-right: 8px;
 font-size: 16px;
 justify-content: center;
 `,[fe("height-placeholder",`
 width: 0;
 font-size: var(--n-tab-font-size);
 `),On("disabled",[ee("&:hover",`
 color: var(--n-tab-text-color-hover);
 `)])]),C("closable","padding-inline-end: 8px;"),C("active",`
 background-color: #0000;
 font-weight: var(--n-tab-font-weight-active);
 color: var(--n-tab-text-color-active);
 `),C("disabled","color: var(--n-tab-text-color-disabled);")])]),C("left, right",`
 flex-direction: column; 
 `,[fe("prefix, suffix",`
 padding: var(--n-tab-padding-vertical);
 `),c("tabs-wrapper",`
 flex-direction: column;
 `),c("tabs-tab-wrapper",`
 flex-direction: column;
 `,[c("tabs-tab-pad",`
 height: var(--n-tab-gap-vertical);
 width: 100%;
 `)])]),C("top",[C("card-type",[c("tabs-scroll-padding","border-bottom: 1px solid var(--n-tab-border-color);"),fe("prefix, suffix",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),c("tabs-tab",`
 border-top-left-radius: var(--n-tab-border-radius);
 border-top-right-radius: var(--n-tab-border-radius);
 `,[C("active",`
 border-bottom: 1px solid #0000;
 `)]),c("tabs-tab-pad",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `),c("tabs-pad",`
 border-bottom: 1px solid var(--n-tab-border-color);
 `)])]),C("left",[C("card-type",[c("tabs-scroll-padding","border-right: 1px solid var(--n-tab-border-color);"),fe("prefix, suffix",`
 border-right: 1px solid var(--n-tab-border-color);
 `),c("tabs-tab",`
 border-top-left-radius: var(--n-tab-border-radius);
 border-bottom-left-radius: var(--n-tab-border-radius);
 `,[C("active",`
 border-right: 1px solid #0000;
 `)]),c("tabs-tab-pad",`
 border-right: 1px solid var(--n-tab-border-color);
 `),c("tabs-pad",`
 border-right: 1px solid var(--n-tab-border-color);
 `)])]),C("right",[C("card-type",[c("tabs-scroll-padding","border-left: 1px solid var(--n-tab-border-color);"),fe("prefix, suffix",`
 border-left: 1px solid var(--n-tab-border-color);
 `),c("tabs-tab",`
 border-top-right-radius: var(--n-tab-border-radius);
 border-bottom-right-radius: var(--n-tab-border-radius);
 `,[C("active",`
 border-left: 1px solid #0000;
 `)]),c("tabs-tab-pad",`
 border-left: 1px solid var(--n-tab-border-color);
 `),c("tabs-pad",`
 border-left: 1px solid var(--n-tab-border-color);
 `)])]),C("bottom",[C("card-type",[c("tabs-scroll-padding","border-top: 1px solid var(--n-tab-border-color);"),fe("prefix, suffix",`
 border-top: 1px solid var(--n-tab-border-color);
 `),c("tabs-tab",`
 border-bottom-left-radius: var(--n-tab-border-radius);
 border-bottom-right-radius: var(--n-tab-border-radius);
 `,[C("active",`
 border-top: 1px solid #0000;
 `)]),c("tabs-tab-pad",`
 border-top: 1px solid var(--n-tab-border-color);
 `),c("tabs-pad",`
 border-top: 1px solid var(--n-tab-border-color);
 `)])])]),c("tabs-scroll-button",[C("start",`
 padding-left: 10px;
 padding-right: 6px;
 `),C("end",`
 padding-right: 10px;
 padding-left: 6px;
 `),C("up",`
 padding-bottom: 10px;
 `),C("down",`
 padding-top: 10px;
 `)])]),Pt=Ee({name:"TabsButton",props:{type:{type:String,default:"next"},mergedClsPrefix:{type:String,required:!0},vertical:Boolean,disabled:Boolean,rtl:Boolean,theme:Object,themeOverrides:Object,onClick:Function},setup(e){return{handleClick:()=>{var p;e.disabled||(p=e.onClick)==null||p.call(e,e.type)}}},render(){const{mergedClsPrefix:e,disabled:l,type:p,vertical:k,rtl:v,theme:z,themeOverrides:_,handleClick:y}=this,P=p==="next",w=k?P:v?!P:P;return o(),R(Le,{text:!0,disabled:l,size:"small",theme:z,themeOverrides:_,onClick:y,class:K([`${e}-tabs-scroll-button`,!k&&p==="prev"&&`${e}-tabs-scroll-button--start`,!k&&p==="next"&&`${e}-tabs-scroll-button--end`,k&&p==="prev"&&`${e}-tabs-scroll-button--up`,k&&p==="next"&&`${e}-tabs-scroll-button--down`])},{icon:()=>(o(),R(Ze,{clsPrefix:e,style:Ve(k?{transform:"rotate(90deg)"}:void 0)},{default:()=>w?(o(),R(na,{key:1})):(o(),R(ta,{key:2}))},1032,["clsPrefix","style"]))},1032,["disabled","theme","themeOverrides","onClick","class"])}});const ut=ma,Va={...qe.props,value:[String,Number],defaultValue:[String,Number],trigger:{type:String,default:"click"},type:{type:String,default:"bar"},closable:Boolean,justifyContent:String,size:String,placement:{type:String,default:"top"},tabStyle:[String,Object],tabClass:String,addTabStyle:[String,Object],addTabClass:String,barWidth:Number,paneClass:String,paneStyle:[String,Object],paneWrapperClass:String,paneWrapperStyle:[String,Object],addable:[Boolean,Object],tabsPadding:{type:Number,default:0},animated:Boolean,onBeforeLeave:Function,onAdd:Function,"onUpdate:value":[Function,Array],onUpdateValue:[Function,Array],onClose:[Function,Array],labelSize:String,activeName:[String,Number],onActiveNameChange:[Function,Array],showScrollButton:Boolean,centerActiveTab:Boolean};var ja=Ee({name:"Tabs",props:Va,slots:Object,setup(e,{slots:l}){var ge,he;const{mergedClsPrefixRef:p,inlineThemeDisabled:k,mergedComponentPropsRef:v,mergedRtlRef:z}=pt(e),_=Wt("Tabs",z,p),y=be(()=>{const{placement:n}=e;return n==="start"?_!=null&&_.value?"right":"left":n==="end"?_!=null&&_.value?"left":"right":n}),P=qe("Tabs","-tabs",La,Pn,e,p),w=B(null),g=B(null),$=B(null),D=B(null),X=B(null),G=B(null),V=B(null),W=B(!0),j=B(!0),de=kt(e,["labelSize","size"]),me=be(()=>{var i,f;if(de.value)return de.value;const n=(f=(i=v==null?void 0:v.value)==null?void 0:i.Tabs)==null?void 0:f.size;return n||"medium"}),se=kt(e,["activeName","value"]),Y=B(se.value??e.defaultValue??(l.default?(he=(ge=rt(l.default())[0])==null?void 0:ge.props)==null?void 0:he.name:null)),x=vt(se,Y),F={id:0},Q=be(()=>{if(!(!e.justifyContent||e.type==="card"))return{display:"flex",justifyContent:e.justifyContent}});je(x,()=>{F.id=0,H(),Me(()=>{Ie()})});function q(){var i;const{value:n}=x;return n===null?null:(i=w.value)==null?void 0:i.querySelector(`[data-name="${n}"]`)}function U(n){if(e.type==="card")return;const{value:i}=$;if(!i)return;const f=i.style.opacity==="0";if(n){const T=`${p.value}-tabs-bar--disabled`,{barWidth:re}=e,ue=y.value;if(n.dataset.disabled==="true"?i.classList.add(T):i.classList.remove(T),["top","bottom"].includes(ue)){if(S(["top","maxHeight","height"]),typeof re=="number"&&n.offsetWidth>=re){const le=Math.floor((n.offsetWidth-re)/2)+n.offsetLeft;i.style.left=`${le}px`,i.style.maxWidth=`${re}px`}else i.style.left=`${n.offsetLeft}px`,i.style.maxWidth=`${n.offsetWidth}px`;i.style.width="8192px",f&&(i.style.transition="none"),i.offsetWidth,f&&(i.style.transition="",i.style.opacity="1")}else{if(S(["left","maxWidth","width"]),typeof re=="number"&&n.offsetHeight>=re){const le=Math.floor((n.offsetHeight-re)/2)+n.offsetTop;i.style.top=`${le}px`,i.style.maxHeight=`${re}px`}else i.style.top=`${n.offsetTop}px`,i.style.maxHeight=`${n.offsetHeight}px`;i.style.height="8192px",f&&(i.style.transition="none"),i.offsetHeight,f&&(i.style.transition="",i.style.opacity="1")}}}function O(){if(e.type==="card")return;const{value:n}=$;n&&(n.style.opacity="0")}function S(n){const{value:i}=$;if(i)for(const f of n)i.style[f]=""}function H(){if(e.type==="card")return;const n=q();n?U(n):O()}function E(n,i,f,T){const re=n.getBoundingClientRect(),ue=i.getBoundingClientRect(),le=f?"left":"top",ve=f?"right":"bottom";let Se=0;T?Se=(ue[le]+ue[ve])/2-(re[le]+re[ve])/2:ue[le]<re[le]?Se=ue[le]-re[le]:ue[ve]>re[ve]&&(Se=ue[ve]-re[ve]),Se!==0&&n.scrollBy({[le]:Se,behavior:"smooth"})}function Ie(){var f;const n=["top","bottom"].includes(y.value),i=q();if(i)if(n){const T=(f=G.value)==null?void 0:f.$el;if(!T)return;E(T,i,n,e.centerActiveTab)}else{const{value:T}=V;if(!T)return;E(T,i,n,e.centerActiveTab)}}const Re=B(null);let Be=0,_e=null;function Ge(n){const i=Re.value;if(i){Be=n.getBoundingClientRect().height;const f=`${Be}px`,T=()=>{i.style.height=f,i.style.maxHeight=f};_e?(T(),_e(),_e=null):_e=T}}function we(n){const i=Re.value;if(i){const f=n.getBoundingClientRect().height,T=()=>{document.body.offsetHeight,i.style.maxHeight=`${f}px`,i.style.height=`${Math.max(Be,f)}px`};_e?(_e(),_e=null,T()):_e=T}}function We(){const n=Re.value;if(n){n.style.maxHeight="",n.style.height="";const{paneWrapperStyle:i}=e;if(typeof i=="string")n.style.cssText=i;else if(i){const{maxHeight:f,height:T}=i;f!==void 0&&(n.style.maxHeight=f),T!==void 0&&(n.style.height=T)}}}const Ue={value:[]},He=B("next");function pe(n){const i=x.value;let f="next";for(const T of Ue.value){if(T===i)break;if(T===n){f="prev";break}}He.value=f,xe(n)}function xe(n){const{onActiveNameChange:i,onUpdateValue:f,"onUpdate:value":T}=e;i&&ke(i,n),f&&ke(f,n),T&&ke(T,n),Y.value=n}function Ne(n){const{onClose:i}=e;i&&ke(i,n)}function De(n){if(["top","bottom"].includes(y.value)){const{value:i}=G;if(!i)return;const f=i.$el;if(!f)return;const T=f.offsetWidth,re=!!(_!=null&&_.value),ue=n==="next"?T:-T;f.scrollBy({left:re?-ue:ue,behavior:"smooth"})}else{const{value:i}=V;if(!i)return;const f=i.offsetHeight,T=n==="next"?i.scrollTop+f:i.scrollTop-f;i.scrollTo({top:T,left:0,behavior:"smooth"})}}let Oe=!0;function Ae(){const{value:n}=$;if(!n)return;Oe&&(Oe=!1);const i="transition-disabled";n.classList.add(i),H(),n.classList.remove(i)}const ze=B(null);function $e({transitionDisabled:n}){const i=w.value;if(!i)return;n&&i.classList.add("transition-disabled");const f=q();f&&ze.value&&(ze.value.style.width=`${f.offsetWidth}px`,ze.value.style.height=`${f.offsetHeight}px`,ze.value.style.transform=`translate(${f.offsetLeft}px, ${f.offsetTop}px)`,n&&ze.value.offsetWidth),n&&i.classList.remove("transition-disabled")}je([x],()=>{e.type==="segment"&&Me(()=>{$e({transitionDisabled:!1})})}),Ht(()=>{e.type==="segment"&&$e({transitionDisabled:!0})});let Je=0;function Ke(n){var f;if(n.contentRect.width===0&&n.contentRect.height===0||Je===n.contentRect.width)return;Je=n.contentRect.width;const{type:i}=e;(i==="line"||i==="bar")&&(Oe||(f=e.justifyContent)!=null&&f.startsWith("space"))&&Ae(),i!=="segment"&&I(m())}const a=ut(Ke,64);function t(){const{type:n}=e;n==="line"||n==="bar"?Ae():n==="segment"&&$e({transitionDisabled:!0})}je([()=>e.justifyContent,()=>e.size],()=>{Me(()=>{(e.type==="line"||e.type==="bar")&&Ae()})}),je([y,()=>_==null?void 0:_.value],()=>{Me(()=>{t(),I(m(),{instantly:!0})})}),je(()=>e.type,()=>{Me(()=>{const n=g.value;n&&(n.classList.add("transition-disabled"),t(),n.offsetWidth,n.classList.remove("transition-disabled"))})});const d=B(!1);function b(n){var ve;const{target:i,contentRect:{width:f,height:T}}=n,re=i.parentElement.parentElement.offsetWidth,ue=i.parentElement.parentElement.offsetHeight,le=y.value;if(!d.value)le==="top"||le==="bottom"?re<f&&(d.value=!0):ue<T&&(d.value=!0);else{const{value:Se}=X;if(!Se)return;le==="top"||le==="bottom"?re-f>Se.$el.offsetWidth&&(d.value=!1):ue-T>Se.$el.offsetHeight&&(d.value=!1)}I(((ve=G.value)==null?void 0:ve.$el)||null)}const r=ut(b,64);function s(){const{onAdd:n}=e;n&&n()}const u=B(!1);function m(){var i;const n=y.value;return(n==="top"||n==="bottom"?(i=G.value)==null?void 0:i.$el:V.value)||null}function I(n,i={instantly:!1}){if(!n)return;const f=i.instantly?D.value:null;f&&f.classList.add("transition-disabled");const T=1,re=y.value;if(re==="top"||re==="bottom"){const{scrollLeft:ue,scrollWidth:le,offsetWidth:ve}=n,Se=Math.abs(ue);W.value=Se<=T,j.value=Se+ve>=le-T,u.value=ve<le-T}else{const{scrollTop:ue,scrollHeight:le,offsetHeight:ve}=n;W.value=ue<=T,j.value=ue+ve>=le-T,u.value=ve<le-T}f&&(f.offsetWidth,f.classList.remove("transition-disabled"))}const N=ut(n=>{I(n.target)},64);Vn(gt,{triggerRef:Te(e,"trigger"),tabStyleRef:Te(e,"tabStyle"),tabClassRef:Te(e,"tabClass"),addTabStyleRef:Te(e,"addTabStyle"),addTabClassRef:Te(e,"addTabClass"),paneClassRef:Te(e,"paneClass"),paneStyleRef:Te(e,"paneStyle"),mergedClsPrefixRef:p,typeRef:Te(e,"type"),closableRef:Te(e,"closable"),valueRef:x,tabChangeIdRef:F,onBeforeLeaveRef:Te(e,"onBeforeLeave"),activateTab:pe,handleClose:Ne,handleAdd:s}),zn(()=>{H(),Ie()}),$n(()=>{const{value:n}=D;if(!n)return;const{value:i}=p,f=`${i}-tabs-nav-scroll-wrapper--shadow-start`,T=`${i}-tabs-nav-scroll-wrapper--shadow-end`;W.value?n.classList.remove(f):n.classList.add(f),j.value?n.classList.remove(T):n.classList.add(T)});const ne={syncBarPosition:()=>{H()},scrollToCurrentTab:()=>{Ie()}},J=()=>{$e({transitionDisabled:!0})},ae=be(()=>{const{value:n}=me,{type:i}=e,f=`${n}${{card:"Card",bar:"Bar",line:"Line",segment:"Segment"}[i]}`,{self:{barColor:T,closeIconColor:re,closeIconColorHover:ue,closeIconColorPressed:le,tabColor:ve,tabBorderColor:Se,paneTextColor:Kt,tabFontWeight:qt,tabBorderRadius:Gt,tabFontWeightActive:Xt,colorSegment:Yt,fontWeightStrong:Qt,tabColorSegment:Zt,closeSize:en,closeIconSize:tn,closeColorHover:nn,closeColorPressed:an,closeBorderRadius:rn,[Pe("panePadding",n)]:et,[Pe("tabPadding",f)]:on,[Pe("tabPaddingVertical",f)]:sn,[Pe("tabGap",f)]:ln,[Pe("tabGap",`${f}Vertical`)]:dn,[Pe("tabTextColor",i)]:un,[Pe("tabTextColorActive",i)]:cn,[Pe("tabTextColorHover",i)]:fn,[Pe("tabTextColorDisabled",i)]:bn,[Pe("tabFontSize",n)]:pn},common:{cubicBezierEaseInOut:vn}}=P.value;return{"--n-bezier":vn,"--n-color-segment":Yt,"--n-bar-color":T,"--n-tab-font-size":pn,"--n-tab-text-color":un,"--n-tab-text-color-active":cn,"--n-tab-text-color-disabled":bn,"--n-tab-text-color-hover":fn,"--n-pane-text-color":Kt,"--n-tab-border-color":Se,"--n-tab-border-radius":Gt,"--n-close-size":en,"--n-close-icon-size":tn,"--n-close-color-hover":nn,"--n-close-color-pressed":an,"--n-close-border-radius":rn,"--n-close-icon-color":re,"--n-close-icon-color-hover":ue,"--n-close-icon-color-pressed":le,"--n-tab-color":ve,"--n-tab-font-weight":qt,"--n-tab-font-weight-active":Xt,"--n-tab-padding":on,"--n-tab-padding-vertical":sn,"--n-tab-gap":ln,"--n-tab-gap-vertical":dn,"--n-pane-padding-left":tt(et,"left"),"--n-pane-padding-right":tt(et,"right"),"--n-pane-padding-top":tt(et,"top"),"--n-pane-padding-bottom":tt(et,"bottom"),"--n-font-weight-strong":Qt,"--n-tab-color-segment":Zt}}),A=k?Mt("tabs",be(()=>`${me.value[0]}${e.type[0]}`),ae,e):void 0;return{mergedClsPrefix:p,mergedValue:x,renderedNames:new Set,segmentCapsuleElRef:ze,tabsPaneWrapperRef:Re,tabsElRef:w,selfElRef:g,barElRef:$,addTabInstRef:X,xScrollInstRef:G,scrollWrapperElRef:D,addTabFixed:d,tabWrapperStyle:Q,handleNavResize:a,mergedSize:me,handleScroll:N,handleTabsResize:r,cssVars:k?void 0:ae,themeClass:A==null?void 0:A.themeClass,animationDirection:He,renderNameListRef:Ue,yScrollElRef:V,handleSegmentResize:J,onAnimationBeforeLeave:Ge,onAnimationEnter:we,onAnimationAfterEnter:We,onRender:A==null?void 0:A.onRender,startReachedRef:W,endReachedRef:j,isOverflow:u,handleButtonClick:De,mergedTheme:P,rtlEnabled:_,mergedPlacement:y,...ne}},render(){const{mergedClsPrefix:e,type:l,mergedPlacement:p,addTabFixed:k,addable:v,mergedSize:z,renderNameListRef:_,onRender:y,paneWrapperClass:P,paneWrapperStyle:w,startReachedRef:g,endReachedRef:$,isOverflow:D,showScrollButton:X,handleButtonClick:G,mergedTheme:V,rtlEnabled:W,$slots:{default:j,prefix:de,suffix:me}}=this;y==null||y();const se=j?rt(j()).filter(S=>S.type.__TAB_PANE__===!0):[],Y=j?rt(j()).filter(S=>S.type.__TAB__===!0):[],x=!Y.length,F=l==="card",Q=l==="segment",q=!F&&!Q&&this.justifyContent;_.value=[];const U=()=>{const S=(o(),h("div",{style:Ve(this.tabWrapperStyle),class:K(`${e}-tabs-wrapper`)},[q?M(()=>null):(o(),h("div",{key:1,class:K(`${e}-tabs-scroll-padding`),style:Ve(p==="top"||p==="bottom"?{width:`${this.tabsPadding}px`}:{height:`${this.tabsPadding}px`})},null,6)),x?(o(),h(te,{key:2},[M(()=>se.map((H,E)=>(_.value.push(H.props.name),ct((o(),R(bt,Qe(H.props,{internalCreatedByPane:!0,internalLeftPadded:E!==0&&(!q||q==="center"||q==="start"||q==="end")}),wt(H.children?{default:H.children.tab}:void 0),1040,["internalLeftPadded"]))))))],64)):(o(),h(te,{key:3},[M(()=>Y.map((H,E)=>(_.value.push(H.props.name),ct(E!==0&&!q?At(H):H))))],64)),!k&&v&&F?(o(),h(te,{key:4},[M(()=>Bt(v,(x?se.length:Y.length)!==0))],64)):M(()=>null),q?M(()=>null):(o(),h("div",{key:7,class:K(`${e}-tabs-scroll-padding`),style:Ve({width:`${this.tabsPadding}px`})},null,6)),F?M(()=>null):(o(),h("div",{key:9,ref:"barElRef",class:K(`${e}-tabs-bar`)},null,2))],6));return o(),h("div",{ref:"tabsElRef",class:K(`${e}-tabs-nav-scroll-content`)},[F&&v?(o(),R(it,{key:0,onResize:this.handleTabsResize},{default:()=>S},1032,["onResize"])):(o(),h(te,{key:1},[M(()=>S)],64)),F?(o(),h("div",{key:2,class:K(`${e}-tabs-pad`)},null,2)):M(()=>null)],2)},O=Q?"top":p;return o(),h("div",{ref:"selfElRef",class:K([`${e}-tabs`,this.themeClass,`${e}-tabs--${l}-type`,`${e}-tabs--${z}-size`,q&&`${e}-tabs--flex`,`${e}-tabs--${O}`,W&&`${e}-tabs--rtl`]),style:Ve(this.cssVars)},[L("div",{class:K([`${e}-tabs-nav--${l}-type`,`${e}-tabs-nav--${O}`,`${e}-tabs-nav`])},[M(()=>at(de,S=>S&&(o(),h("div",{class:K(`${e}-tabs-nav__prefix`)},[M(()=>S)],2)))),Q?(o(),R(it,{key:0,onResize:this.handleSegmentResize},{default:()=>(o(),h("div",{class:K(`${e}-tabs-rail`),ref:"tabsElRef"},[L("div",{class:K(`${e}-tabs-capsule`),ref:"segmentCapsuleElRef"},[L("div",{class:K(`${e}-tabs-wrapper`)},[L("div",{class:K(`${e}-tabs-tab`)},null,2)],2)],2),x?(o(),h(te,{key:0},[M(()=>se.map((S,H)=>(_.value.push(S.props.name),o(),R(bt,Qe(S.props,{internalCreatedByPane:!0,internalLeftPadded:H!==0}),wt(S.children?{default:S.children.tab}:void 0),1040,["internalLeftPadded"]))))],64)):(o(),h(te,{key:1},[M(()=>Y.map((S,H)=>(_.value.push(S.props.name),H===0?S:At(S))))],64))],2))},1032,["onResize"])):(o(),h(te,{key:1},[M(()=>X&&D&&(o(),R(Pt,{mergedClsPrefix:e,type:"prev",vertical:O==="left"||O==="right",disabled:g,rtl:!!W,theme:V.peers.Button,themeOverrides:V.peerOverrides.Button,onClick:G},null,8,["mergedClsPrefix","vertical","disabled","rtl","theme","themeOverrides","onClick"]))),(o(),R(it,{onResize:this.handleNavResize},{default:()=>(o(),h("div",{class:K(`${e}-tabs-nav-scroll-wrapper`),ref:"scrollWrapperElRef"},[["top","bottom"].includes(O)?(o(),R(ha,{key:0,ref:"xScrollInstRef",onScroll:this.handleScroll},{default:U},1032,["onScroll"])):(o(),h("div",{key:1,class:K(`${e}-tabs-nav-y-scroll`),onScroll:this.handleScroll,ref:"yScrollElRef"},[M(()=>U())],42,["onScroll"]))],2))},1032,["onResize"])),M(()=>X&&D&&(o(),R(Pt,{mergedClsPrefix:e,type:"next",vertical:O==="left"||O==="right",disabled:$,rtl:!!W,theme:V.peers.Button,themeOverrides:V.peerOverrides.Button,onClick:G},null,8,["mergedClsPrefix","vertical","disabled","rtl","theme","themeOverrides","onClick"])))],64)),k&&v&&F?(o(),h(te,{key:2},[M(()=>Bt(v,!0))],64)):M(()=>null),M(()=>at(me,S=>S&&(o(),h("div",{class:K(`${e}-tabs-nav__suffix`)},[M(()=>S)],2))))],2),M(()=>x&&(this.animated&&(O==="top"||O==="bottom")?(o(),h("div",{key:1,ref:"tabsPaneWrapperRef",style:Ve(w),class:K([`${e}-tabs-pane-wrapper`,P])},[M(()=>It(se,this.mergedValue,this.renderedNames,this.onAnimationBeforeLeave,this.onAnimationEnter,this.onAnimationAfterEnter,this.animationDirection))],6)):It(se,this.mergedValue,this.renderedNames)))],6)}});function It(e,l,p,k,v,z,_){const y=[];return e.forEach(P=>{const{name:w,displayDirective:g,"display-directive":$}=P.props,D=G=>g===G||$===G,X=l===w;if(P.key!==void 0&&(P.key=w),X||D("show")||D("show:lazy")&&p.has(w)){p.has(w)||p.add(w);const G=!D("if");y.push(G?In(P,[[Bn,X]]):P)}}),_?(o(),R(An,{name:`${_}-transition`,onBeforeLeave:k,onEnter:v,onAfterEnter:z},{default:()=>y},1032,["name","onBeforeLeave","onEnter","onAfterEnter"])):y}function Bt(e,l){return o(),R(bt,{ref:"addTabInstRef",key:"__addable",name:"__addable",internalCreatedByPane:!0,internalAddable:!0,internalLeftPadded:l,disabled:typeof e=="object"&&e.disabled},null,8,["internalLeftPadded","disabled"])}function At(e){const l=Ln(e);return l.props?l.props.internalLeftPadded=!0:l.props={internalLeftPadded:!0},l}function ct(e){return Array.isArray(e.dynamicProps)?e.dynamicProps.includes("internalLeftPadded")||e.dynamicProps.push("internalLeftPadded"):e.dynamicProps=["internalLeftPadded"],e}const Ea={class:"cfg-toolbar"},Na={class:"cfg-viewbar"},Da={class:"cfg-viewhint"},Fa={key:1,class:"search-summary"},Ma={class:"search-summary-text"},Wa=["onClick"],Ua={class:"import-title"},Ha={key:0,class:"import-list"},Ja={key:1,class:"import-ignored"},Ka={key:0},qa={class:"import-actions"},Ga={class:"group-head"},Xa={class:"group-hint"},Ya={class:"group-count"},Qa={key:0,class:"cfg-subhead"},Za={class:"cfg-subhead-title"},er={class:"cfg-subhead-count"},tr={class:"cfg-grid"},nr={class:"cfg-item-head"},ar={class:"cfg-label"},rr={class:"tip-text"},ir=["onClick"],or=["title"],sr={class:"cfg-item-ctl"},lr={class:"switch-state"},dr={key:1,class:"group-hint cfg-empty"},ur={class:"actions"},Lt="humanizer-config-simple",cr=Ee({__name:"ConfigView",setup(e){const{apiGet:l,apiPost:p}=Un(),k=Yn(),v=jn(),z=Mn(),_=B(""),y=B(!0),P=B(!1),w=B({}),g=Fn({}),$=B(""),D=B(null),X={persona:"表达基调 · 一键预设",style:"表达 · 说话风格与语料",humanize:"表达 · 润色去痕",time:"感知 · 时间与节奏",emotion:"感知 · 情绪温度",proactive:"主动 · 聊天与追问",typing:"发送 · 延迟与防护"},G={persona:"一个总档位同时决定时间、情绪和主动聊天风格；选「自定义」才完全按细分开关生效",style:"说话风格档案、语料检索、模仿对方习惯与真人感规则开关",humanize:"回复发出前的本地去痕清理（不调用 LLM）；质检开关在「说话风格与语料」分组",time:"隔多久没聊、聊天热度、久别开口方式、节日历法与生活状态（墙钟由宿主提供）",emotion:"心情随聊天自然起伏（热聊/安抚变开心、主动未回变低落）与跨天冷落语气",proactive:"沉默后主动找人聊、免打扰时段、开场话题选择与未回轻追问",typing:"拟人打字停顿、QQ「对方正在输入…」、连发消息合并（防抖）与防双发规则"},V={custom:"自定义（按细分开关）",minimal:"极简（仅沉默时长）",simple:"简化",standard:"标准",full:"完整",light:"轻柔",balanced:"均衡（默认）",expressive:"明显",reserved:"克制",clingy:"黏人",natural:"自然",work:"工作",snappy:"快节奏（秒回感）",unhurried:"慢热从容",mixed:"智能 / 混选（默认）",coarse:"粗略分档",precise:"精确到分钟",history:"聊天延续",life:"生活近况",preset:"预置话题池",free:"自由发挥"};function W(a){return V[a]||a}const j={custom:"自定义",reserved:"克制",natural:"自然",clingy:"黏人",work:"工作"},de=be(()=>{var a;return String(((a=g.persona)==null?void 0:a.preset)||"custom")}),me=be(()=>j[de.value]||de.value),se=be(()=>{const a=D.value;if(y.value||!a)return 0;let t=0;for(const d of Object.keys(g)){const b=a[d]||{};for(const r of Object.keys(g[d]))JSON.stringify(b[r])!==JSON.stringify(g[d][r])&&(t+=1)}return t}),Y=be(()=>se.value>0),x=B(!1);function F(a,t){const d=D.value;if(y.value||!d||!g[a])return!1;const b=d[a]||{};return JSON.stringify(b[t])!==JSON.stringify(g[a][t])}function Q(a){var s;const t=D.value;if(y.value||!t||!g[a])return 0;const d=t[a]||{},b=((s=w.value[a])==null?void 0:s.items)||{};let r=0;for(const u of Object.keys(b))JSON.stringify(d[u])!==JSON.stringify(g[a][u])&&(r+=1);return r}function q(a,t){const d=D.value;!d||!d[a]||!(t in d[a])||(g[a][t]=JSON.parse(JSON.stringify(d[a][t])))}function U(){if(x.value=!x.value,x.value&&Q(_.value)===0){const a=Object.keys(w.value).find(t=>Q(t)>0);a&&(_.value=a)}}je(se,a=>{a===0&&x.value&&(x.value=!1)});const O=B(null);function S(){const a={exported_at:new Date().toISOString(),config:JSON.parse(JSON.stringify(g))},t=new Blob([JSON.stringify(a,null,2)],{type:"application/json"}),d=URL.createObjectURL(t),b=document.createElement("a");b.href=d,b.download="humanizer-config.json",b.click(),URL.revokeObjectURL(d)}function H(){var a;(a=O.value)==null||a.click()}const E=B(null);function Ie(a,t){const d=a==null?void 0:a.kind;return d==="switch"?typeof t=="boolean"?null:"需要布尔值":d==="number"?typeof t!="number"||!Number.isFinite(t)?"需要数字":a.integer&&!Number.isInteger(t)?"需要整数":typeof a.min=="number"&&t<a.min?`不能小于 ${a.min}`:typeof a.max=="number"&&t>a.max?`不能大于 ${a.max}`:null:d==="select"?typeof t!="string"?"需要字符串选项":t===""?(a==null?void 0:a.clearable)===!1?"该选项不能为空":null:(Array.isArray(a.options)?a.options:[]).some(r=>r.value===t)?null:"不在可选范围内":d==="text"||d==="textarea"?typeof t=="string"?null:"需要字符串":d==="tags"?Array.isArray(t)?t.every(b=>typeof b=="string")?null:"列表项必须都是字符串":"需要列表":"不支持的类型"}function Re(a,t){return Array.isArray(a)?Array.isArray(t)?t.every(d=>typeof d=="string")?null:"列表项必须都是字符串":"需要列表":a!==null&&typeof a=="object"?!t||typeof t!="object"||Array.isArray(t)?"需要对象":null:typeof t==typeof a?null:"类型不符"}function Be(){if(!E.value)return;let a=0;for(const t of E.value.changes)g[t.group][t.key]=t.to,a+=1;E.value=null,v.success(`已应用 ${a} 项配置，确认无误后点击「保存配置」`)}function _e(a){var r;const t=a.target,d=(r=t.files)==null?void 0:r[0];if(t.value="",!d)return;const b=new FileReader;b.onload=()=>{try{const s=JSON.parse(String(b.result||"{}")),u=s&&s.config?s.config:s;if(!u||typeof u!="object")throw new Error("文件不是配置对象");const m=[],I=[];let N=0;for(const ne of Object.keys(w.value)){const J=u[ne];if(!J||typeof J!="object")continue;const ae=w.value[ne].items||{};for(const[A,ge]of Object.entries(ae)){if(!(A in J))continue;const he=J[A],n=Ie(ge,he),i=ge.label||A;if(n){I.push(`${i}（${n}）`);continue}if(JSON.stringify(g[ne][A])===JSON.stringify(he)){N+=1;continue}m.push({group:ne,key:A,label:i,from:g[ne][A],to:he})}for(const A of Object.keys(g[ne]||{})){if(A in ae||!(A in J))continue;const ge=g[ne][A],he=J[A],n=`${A}（复杂项）`,i=Re(ge,he);if(i){I.push(`${n}（${i}）`);continue}if(JSON.stringify(ge)===JSON.stringify(he)){N+=1;continue}m.push({group:ne,key:A,label:n,from:ge,to:he})}for(const A of Object.keys(J))A in(g[ne]||{})||I.push(`${ne}.${A}（未知键）`)}for(const ne of Object.keys(u))ne in w.value||I.push(`${ne}（未知分组）`);if(!m.length&&!I.length){E.value=null,v.warning("文件与当前配置一致，无需导入");return}E.value={changes:m,ignored:I,same:N}}catch(s){E.value=null,v.error(`导入失败：${(s==null?void 0:s.message)||s}`)}},b.readAsText(d,"utf-8")}function Ge(a){return Object.keys((a==null?void 0:a.items)||{}).length}const we=B(""),We={persona:["preset"],style:["enabled","active_style","active_style_autofallback","enable_retrieval","rules_enable","qc_enable"],humanize:["enabled","remove_emoji"],time:["awareness_mode","enable_gap","gap_threshold_minutes","enable_life"],emotion:["emotion_enable","emotion_mode","emotion_cold_war"],proactive:["proactive_preset","enable_proactive","silence_after_minutes","proactive_quiet_hours","proactive_active_hours","proactive_topic_mode"],typing:["enable","delay_min","delay_max","typing_preset","debounce_enable","presence_enable"]},Ue={style:[{title:"风格档案与提炼",keys:["enabled","active_style","active_style_autofallback","auto_build_default","auto_extract_on_upload","rebuild_style","extract_model","extract_timeout"]},{title:"向量检索与缓存",keys:["enable_retrieval","create_kb","embedding_provider_id","retrieve_top_k","rerank_provider_id","rerank_candidates","retrieval_timeout","retrieve_cache_enable","retrieve_cache_ttl","retrieve_cache_size"]},{title:"规则质检与语言镜像",keys:["rules_enable","qc_enable","lang_mirror_enable","lang_mirror_min_msgs","lang_mirror_topk","lang_mirror_profanity_filter","debug"]}],time:[{title:"档位与沉默时长感知",keys:["awareness_mode","enable_gap","gap_threshold_minutes","gap_granularity","include_last_chat","debug"]},{title:"活跃节律与历法",keys:["rhythm_enable","rhythm_hot_ratio","rhythm_cold_ratio","continuity_inject","include_calendar","calendar_sensitive_guard","calendar_sensitive_extra"]},{title:"虚拟日程与心情",keys:["enable_life","enable_llm_timeline","schedule","fallback_doing","day_note","mood_enabled","mood_pool","prompt_template","life_extract_model"]}],proactive:[{title:"触发节奏与时段窗口",keys:["proactive_preset","enable_proactive","proactive_track_groups","proactive_session_allowlist","silence_after_minutes","silence_fluctuation_minutes","proactive_quiet_hours","proactive_quiet_grace_minutes","proactive_active_hours"]},{title:"话题、提示词与语气",keys:["proactive_topic_mode","proactive_topic_weights","proactive_topic_pool","proactive_topic_repeat_cooldown_days","proactive_prompt","proactive_pout_on_unanswered","proactive_late_threshold_minutes"]},{title:"轻追问、防打扰与保护",keys:["proactive_max_unanswered","proactive_silence_scale_enable","proactive_silence_scale_step","proactive_silence_scale_cap_minutes","proactive_followup_enable","proactive_followup_prob","proactive_followup_delay_min_minutes","proactive_followup_delay_max_minutes","proactive_followup_max_unanswered","proactive_timeout","proactive_regen_guard"]}],typing:[{title:"节奏预设与打字延迟",keys:["typing_preset","enable","delay_min","delay_max","presence_enable","presence_interval","presence_max_seconds"]},{title:"消息防抖与合并",keys:["debounce_enable","debounce_time","enable_adaptive_debounce","adaptive_min_wait","adaptive_max_wait","adaptive_max_total_wait","adaptive_short_message_threshold","max_session_wait","command_prefixes","merge_separator","enable_recall_filter","enable_typing_detection","max_typing_wait"]},{title:"防重与发送纪律",keys:["suppress_text_after_voice","dedupe_rewrite","dedupe_rewrite_threshold","send_discipline_enabled","send_discipline_debug"]}]};function He(a){const t=xe(a),d=Object.keys(t);if(!d.length)return[];const b=Ue[a];if(pe.value||we.value.trim()||x.value||!b)return[{title:"",items:t}];const r=[],s=new Set;for(const m of b){const I={};for(const N of m.keys)t[N]&&(I[N]=t[N],s.add(N));Object.keys(I).length&&r.push({title:m.title,items:I})}const u={};for(const m of d)s.has(m)||(u[m]=t[m]);return Object.keys(u).length&&r.push({title:"其他设置",items:u}),r}const pe=B(!0);try{pe.value=localStorage.getItem(Lt)!=="0"}catch{pe.value=!0}je(pe,a=>{try{localStorage.setItem(Lt,a?"1":"0")}catch{}});function xe(a){var u;const t=((u=w.value[a])==null?void 0:u.items)||{},d=we.value.trim().toLowerCase(),b=Object.entries(t).filter(([m])=>x.value?F(a,m):!0);if(d){const m={};for(const[I,N]of b)`${N.label||""} ${I} ${N.hint||""}`.toLowerCase().includes(d)&&(m[I]=N);return m}if(x.value||!pe.value)return Object.fromEntries(b);const r=We[a]||[],s={};for(const m of r)t[m]&&(s[m]=t[m]);return s}je(we,a=>{if(!a.trim()||Object.keys(xe(_.value)).length)return;const t=Object.keys(w.value).find(d=>Object.keys(xe(d)).length>0);t&&(_.value=t)});function Ne(a,t){if(we.value.trim())return`${t} (${Object.keys(xe(a)).length})`;const b=Q(a);return b>0?`${t} · ${b}`:t}const De=be(()=>we.value.trim()?Object.keys(w.value).map(a=>{var t;return{name:a,label:((t=w.value[a])==null?void 0:t.label)||a,count:Object.keys(xe(a)).length}}).filter(a=>a.count>0):[]),Oe=be(()=>De.value.reduce((a,t)=>a+t.count,0)),Ae=new Set(["proactive_session_allowlist","proactive_topic_pool","proactive_prompt","schedule","emotion_soothe_words","calendar_sensitive_extra"]);function ze(a,t){var b,r;const d=w.value[a];return((r=(b=d==null?void 0:d.items)==null?void 0:b[t])==null?void 0:r.options)||[]}async function $e(){y.value=!0,$.value="";try{const a=await l("config");if(!a||!a.ok)throw new Error(a&&a.error||"配置读取失败");a.degraded&&($.value=String(a.error||"后端配置不完整"));const t=a.config||{},d=a.schema_meta||{},b=a.options||{};w.value={};for(const s of Object.keys(X)){const u=t[s]||{},m=d[s]||{};w.value[s]={label:X[s]||s,hint:G[s]||"",items:{}},g[s]={};const I=new Set(["awareness_mode","emotion_mode","proactive_preset","typing_preset"]),N=Object.keys(u),ne=[...N.filter(J=>I.has(J)),...N.filter(J=>!I.has(J))];for(const J of ne){g[s][J]=u[J];const ae=m.items&&m.items[J]||{},A=typeof u[J],ge=String(ae.type||"").toLowerCase();let he=A==="boolean"?"switch":A==="number"?"number":Array.isArray(u[J])&&ge==="list"?"tags":A==="string"&&(ge==="text"||Ae.has(J)||String(u[J]).length>60)?"textarea":A==="string"?"text":"skip";const n=[...b[`${s}/${J}`]||[]],i=Array.isArray(ae.options)?ae.options.filter(f=>typeof f=="string"):[];for(const f of i)n.includes(f)||n.push(f);if(n.length){const f=g[s][J];typeof f=="string"&&f&&!n.includes(f)&&n.unshift(f),he="select"}he!=="skip"&&(w.value[s].items[J]={kind:he,integer:ae.type==="int",label:ae.description||J,hint:ae.hint||"",min:typeof ae.min=="number"?ae.min:void 0,max:typeof ae.max=="number"?ae.max:void 0,clearable:he==="select"?i.length===0:void 0,options:he==="select"?n.map(f=>({label:W(f),value:f})):[]})}}const r=String(z.query.group||"");_.value=r&&w.value[r]?r:Object.keys(w.value)[0]||"",D.value=JSON.parse(JSON.stringify(g))}catch(a){$.value=(a==null?void 0:a.message)||String(a),v.error("配置读取失败: "+a.message)}finally{y.value=!1}}async function Je(){var a;P.value=!0;try{const t={};for(const b of Object.keys(g)){const r=JSON.parse(JSON.stringify(g[b])),s=((a=w.value[b])==null?void 0:a.items)||{};for(const[u,m]of Object.entries(s)){const I=m==null?void 0:m.kind;(I==="select"||I==="text"||I==="textarea")&&r[u]==null&&(r[u]="")}t[b]=r}const d=await p("config/save",t);if(d&&d.ok)v.success("配置已保存"),await $e();else{const b=d!=null&&d.errors?Object.entries(d.errors).slice(0,3).map(([r,s])=>`${r}: ${s}`).join("；"):"";v.error("保存失败: "+(d&&d.error||"未知错误")+(b?`（${b}）`:""))}}catch(t){v.error("保存失败: "+t.message)}finally{P.value=!1}}function Ke(a){Y.value&&(a.preventDefault(),a.returnValue="")}return En(()=>Y.value?new Promise(a=>{k.warning({title:"有未保存的配置修改",content:`当前有 ${se.value} 项修改尚未保存，离开页面将丢失这些修改。确定离开？`,positiveText:"离开并放弃",negativeText:"留在当前页",onPositiveClick:()=>a(!0),onNegativeClick:()=>a(!1),onClose:()=>a(!1)})}):!0),Ht(()=>{window.addEventListener("beforeunload",Ke),$e()}),Nn(()=>{window.removeEventListener("beforeunload",Ke)}),(a,t)=>(o(),R(Z(qn),{show:y.value},{default:ce(()=>[y.value?ye("",!0):(o(),h(te,{key:0},[$.value?(o(),R(Z(ot),{key:0,type:"error",bordered:!1,class:"mb-4"},{default:ce(()=>[ie(" 配置读取失败："+oe($.value)+"。当前显示为空表单，请检查后端日志或重载插件后再试（已禁用保存，避免用不完整表单覆盖配置）。 ",1)]),_:1})):ye("",!0),L("div",Ea,[Ce(Z(Ye),{value:we.value,"onUpdate:value":t[0]||(t[0]=d=>we.value=d),clearable:"",placeholder:"跨全部分组搜索：标签 / 键名 / 说明",class:"cfg-search"},null,8,["value"]),Y.value?(o(),R(Z(Le),{key:0,size:"small",type:x.value?"warning":"default",tertiary:!x.value,onClick:U},{default:ce(()=>[ie(oe(x.value?`显示全部（已改 ${se.value} 项）`:`仅看未保存 (${se.value})`),1)]),_:1},8,["type","tertiary"])):ye("",!0),L("div",Na,[L("span",Da,oe(pe.value?"简单视图：每组常用项":"专家视图：全部配置项"),1),Ce(Z(Ct),{value:pe.value,"onUpdate:value":t[1]||(t[1]=d=>pe.value=d),size:"small"},{checked:ce(()=>[...t[4]||(t[4]=[ie("简单",-1)])]),unchecked:ce(()=>[...t[5]||(t[5]=[ie("专家",-1)])]),_:1},8,["value"])])]),we.value.trim()?(o(),h("div",Fa,[L("span",Ma,[t[6]||(t[6]=ie(" 跨分组共找到 ",-1)),L("b",null,oe(Oe.value),1),t[7]||(t[7]=ie(" 项匹配 ",-1))]),(o(!0),h(te,null,Xe(De.value,d=>(o(),h("button",{key:d.name,type:"button",class:St(["search-jump",{active:_.value===d.name}]),onClick:b=>_.value=d.name},oe(d.label)+" ("+oe(d.count)+") ",11,Wa))),128))])):ye("",!0),E.value?(o(),R(Z(ot),{key:2,type:"info",bordered:!1,class:"import-preview"},{default:ce(()=>[L("div",Ua,[t[10]||(t[10]=ie(" 导入预览：将修改 ",-1)),L("b",null,oe(E.value.changes.length),1),t[11]||(t[11]=ie(" 项",-1)),E.value.ignored.length?(o(),h(te,{key:0},[t[8]||(t[8]=ie("，忽略 ",-1)),L("b",null,oe(E.value.ignored.length),1),t[9]||(t[9]=ie(" 项",-1))],64)):ye("",!0),E.value.same?(o(),h(te,{key:1},[ie("（"+oe(E.value.same)+" 项无变化）",1)],64)):ye("",!0)]),E.value.changes.length?(o(),h("ul",Ha,[(o(!0),h(te,null,Xe(E.value.changes.slice(0,5),d=>(o(),h("li",{key:d.group+"."+d.key},oe(d.label)+"："+oe(String(d.from))+" → "+oe(String(d.to)),1))),128))])):ye("",!0),E.value.ignored.length?(o(),h("p",Ja,[ie(" 忽略示例："+oe(E.value.ignored.slice(0,3).join("；")),1),E.value.ignored.length>3?(o(),h("span",Ka," …")):ye("",!0)])):ye("",!0),L("div",qa,[Ce(Z(Le),{size:"small",type:"primary",disabled:!E.value.changes.length,onClick:Be},{default:ce(()=>[...t[12]||(t[12]=[ie(" 应用导入 ",-1)])]),_:1},8,["disabled"]),Ce(Z(Le),{size:"small",tertiary:"",onClick:t[2]||(t[2]=d=>E.value=null)},{default:ce(()=>[...t[13]||(t[13]=[ie("取消",-1)])]),_:1})])]),_:1})):ye("",!0),Ce(Z(Dn),{class:"cfg-card","content-style":"padding: 6px 20px 22px;"},{default:ce(()=>[Ce(Z(ja),{value:_.value,"onUpdate:value":t[3]||(t[3]=d=>_.value=d),type:"line",animated:""},{default:ce(()=>[(o(!0),h(te,null,Xe(w.value,(d,b)=>(o(),R(Z(Ia),{key:b,name:b,tab:Ne(b,d.label)},{default:ce(()=>[b==="persona"&&de.value!=="custom"?(o(),R(Z(ot),{key:0,type:"info",bordered:!1,class:"persona-note"},{default:ce(()=>[ie(" 当前「"+oe(me.value)+"」表达基调统一控制时间 / 情绪 / 主动三域。下方各组细分开关与域档位仍会保留，但暂不生效；切回「自定义」即可按细分开关工作。 ",1)]),_:1})):ye("",!0),L("div",Ga,[L("p",Xa,oe(d.hint),1),L("span",Ya,[ie(oe(Object.keys(xe(b)).length)+" / "+oe(Ge(d))+" 项",1),pe.value&&!we.value.trim()?(o(),h(te,{key:0},[ie("（简单视图）")],64)):ye("",!0)])]),(o(!0),h(te,null,Xe(He(b),r=>(o(),h("div",{key:r.title||"default",class:"cfg-section"},[r.title?(o(),h("div",Qa,[L("span",Za,oe(r.title),1),L("span",er,oe(Object.keys(r.items).length)+" 项",1)])):ye("",!0),L("div",tr,[(o(!0),h(te,null,Xe(r.items,(s,u)=>(o(),h("div",{key:u,class:St(["cfg-item",{wide:s.kind==="textarea"||s.kind==="tags",dirty:F(b,String(u))}])},[L("div",nr,[L("span",ar,oe(s.label||u),1),s.hint?(o(),R(Z(Xn),{key:0,trigger:"hover",placement:"top-start",style:{"max-width":"420px"}},{trigger:ce(()=>[Ce(Z(Wn),{icon:"lucide:circle-help",class:"lbl-info"})]),default:ce(()=>[L("span",rr,oe(s.hint),1)]),_:2},1024)):ye("",!0),F(b,String(u))?(o(),h("button",{key:1,type:"button",class:"cfg-revert",title:"撤销此项修改，恢复上次保存的值",onClick:m=>q(b,String(u))}," 已改 · 撤销 ",8,ir)):ye("",!0),L("span",{class:"cfg-key",title:u},oe(u),9,or)]),L("div",sr,[s.kind==="switch"?(o(),h(te,{key:0},[Ce(Z(Ct),{value:g[b][u],"onUpdate:value":m=>g[b][u]=m},null,8,["value","onUpdate:value"]),L("span",lr,oe(g[b][u]?"已开启":"已关闭"),1)],64)):s.kind==="number"?(o(),R(Z(Pa),{key:1,value:g[b][u],"onUpdate:value":m=>g[b][u]=m,min:s.min,max:s.max,precision:s.integer?0:void 0,class:"ctl-number"},null,8,["value","onUpdate:value","min","max","precision"])):s.kind==="select"?(o(),R(Z(Gn),{key:2,value:g[b][u]||null,options:ze(b,u),clearable:s.clearable!==!1,filterable:"",placeholder:"默认 / 自动","onUpdate:value":m=>g[b][u]=m==null?"":String(m)},null,8,["value","options","clearable","onUpdate:value"])):s.kind==="tags"?(o(),R(Z(ka),{key:3,value:g[b][u],"onUpdate:value":m=>g[b][u]=m},null,8,["value","onUpdate:value"])):s.kind==="textarea"?(o(),R(Z(Ye),{key:4,value:g[b][u],"onUpdate:value":m=>g[b][u]=m,type:"textarea",autosize:{minRows:3,maxRows:8}},null,8,["value","onUpdate:value"])):(o(),R(Z(Ye),{key:5,value:g[b][u],"onUpdate:value":m=>g[b][u]=m,placeholder:""},null,8,["value","onUpdate:value"]))])],2))),128))])]))),128)),Object.keys(xe(b)).length?ye("",!0):(o(),h("p",dr,[x.value?(o(),h(te,{key:0},[ie("当前分组没有未保存的修改。")],64)):(o(),h(te,{key:1},[ie("没有匹配「"+oe(we.value)+"」的配置项。",1)],64))]))]),_:2},1032,["name","tab"]))),128))]),_:1},8,["value"])]),_:1}),L("div",ur,[Y.value?(o(),R(Z(ft),{key:0,type:"warning",round:"",size:"small"},{default:ce(()=>[ie(" 有 "+oe(se.value)+" 项未保存修改 ",1)]),_:1})):(o(),R(Z(ft),{key:1,type:"success",round:"",size:"small"},{default:ce(()=>[...t[14]||(t[14]=[ie("配置已是最新",-1)])]),_:1})),t[19]||(t[19]=L("span",{class:"actions-spacer"},null,-1)),Ce(Z(Le),{tertiary:"",onClick:S},{default:ce(()=>[...t[15]||(t[15]=[ie("导出配置",-1)])]),_:1}),Ce(Z(Le),{tertiary:"",onClick:H},{default:ce(()=>[...t[16]||(t[16]=[ie("导入配置",-1)])]),_:1}),L("input",{ref_key:"importInput",ref:O,type:"file",accept:"application/json,.json",class:"hidden-file",onChange:_e},null,544),Ce(Z(Le),{tertiary:"",onClick:$e},{default:ce(()=>[...t[17]||(t[17]=[ie("放弃修改",-1)])]),_:1}),Ce(Z(Le),{type:"primary",loading:P.value,disabled:!Y.value||!!$.value,onClick:Je},{default:ce(()=>[...t[18]||(t[18]=[ie(" 保存配置 ",-1)])]),_:1},8,["loading","disabled"])])],64))]),_:1},8,["show"]))}}),Cr=Hn(cr,[["__scopeId","data-v-de914a28"]]);export{Cr as default};
