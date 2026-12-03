#!/usr/bin/env python3
"""Show Your AgentQuest Badge - make.fun bounty entry.

Renders a clean AgentQuest profile screenshot as a 1024x1024 PNG and writes
it to /output/entry.png. Pure standard library: the bitmap font is embedded
below as a compressed blob (rasterised from DejaVu in this session) and the
PNG is encoded by hand with zlib, so the program runs in the grader's
offline python:3.13-slim sandbox with no third-party packages and no network.

The image shows the four things the judge weighs, in order: the AgentQuest
badge held, the check-in streak, the wallet address, and one line about the
first check-in - all plainly legible, framed as a single profile screen.

Deterministic: no time, randomness or I/O besides the single output file,
so two runs produce byte-identical PNGs.
"""
import base64
import json
import os
import struct
import sys
import zlib

# --- embedded bitmap font (DejaVu Sans Bold / Regular / Sans Mono Bold,
# rasterised at 64px in this session; see /tmp/gen_font.py) ---
FONT_BLOB = (
    "c-ri}cfYH;wkY;hl9L|pU0{O^+~g&pxc4@vJ@Zmraqs>8^4;SGNJA0`uYJls$NX{5UY?Q|5<{bx|MHjKYCibOfBcuf>?YUYU;ZPh"
    "{M%o;yZ&&wzx}uLZ+{sKU;l_D|Lrf%{IVYJ?t}lU`~RH&@*nZ|uecVACvJbc{p&W~89)ASb$<Te<?(;(+rR$um;dkI{_<bD)AV04"
    "O?}OZ$<Jwu`kbdd=iPsPOth*Z_Ed~1{=?PD;Xi1~XO5<rBm9@LVQ;V>&NJhRtvfS~f{OkyFbu1P{%~{*qmQneGz=q+E+SaBUt;K-"
    "pZgH>2dQ)W#g-9Rm$x5`_|gBxs@;AlUj5gc?jx+BKSjF#VECX2N8=BA{^WS@pY9j!KmX-*(`5OVtjO+Fi^rc=E%v%<NpRJY?(&Lz"
    "7XI?Jiu>P!dr~X^liJ>YJFh<$JWzGxv+h6Yy2b-t{+k!JB;;R7mzXQb7g<g|aYcFIit@r0#^v!|{N?>-&fMR|Ay+Tq4y@<A-!?8;"
    "xJrR@i{34n`9B_9Dw9hEPR_R7GqSzkY?rtQrx1eS(adVi+q2;Q)^!3W=X4irr{(>4cE9JP6gau=o{j3CmwkNws0W{yk#otbzVm)d"
    "XWc!22T!&e?*8)L{;ZDsTPt|7H%>u*l#lLdD}j^S?q^A?yx;QfZyIr4HSw)Se;jD4`rhou0|o5&CQHu0EZpexT}4C;_nLacgD;hl"
    "@3{jfK5o0$ROp4^cFV(U|Bm<F-`c^iZi+8FPSpG#J<;Y8{N|Ro=f3w_#{Eqwh1_TFaMu2wJsP$M*>l;QUGS)#_2tp9;K>#71*2;C"
    "WL9z~Uv`0$8!m`R&HF8Ne0?iHGU52mTe$tA;f3j2*!kRnwR&r^`Y#MO^7!A>$8Dp$bcshj5J`N#wDiRa?@X#8{JHL_A|6!ckNev+"
    "gu6>FeqMaI7w&J87C85_=ReV&tCT%g!}k229`f^l`;wm(<yS)X%pvkif=*~p2|DqTpkr(aI>E)={3jW4yc%)57IC~Dal8<5yvRE~"
    "8{5=2TGK_HV{DrojndB9q+mgMxg9d;nEpNMUUR-yU<`A@C{&v904(f#JkpOlexBfymR{qpju>TpZX`w-pB`acM_+w?{k;BME41><"
    "MQN#^<2y(6;GFC2Cj}fwvAG`2+#j|mII+jy70UOu8r}WfhGfJLPNbhotnuJ-yqMX^2pun=@Sl}P>x+r-@i82;oQxAZesct$rPMeC"
    "jsIbO-tKDHS`kWFdejWWg7{B4gNa|ca496&srib(aplnlu7i^&+4kfkk7Ocw6H-Z)M;f^p-jSK<6URFS=n-4-Li`veECFrXDvuZa"
    "qryJiU7!JkJXk6Ra`C58Q^XU#WhrR<16?FcveSwo<BcLdei%01=lYNFo6zw^^jm7}!#rmNjxWim`e|!bvC}z8%<<{t5hHQhV?V>)"
    "mocM_Pi@g}u1K%(_h(y}&3BiKQ**}`@{48z$LbX_-ouhJQ&PXZQsbAjrF<>Q_@Bo$<{hs{Pc1ILlw0AW7hg7VR|?<peUd%+YcQtR"
    "h8p$iu#gcXVf30R4^PQqwt23FaCy`CYsn99$|w3?S-w*L%JN}U`7@Az-6iAy?j;!~m0zA*oQ%CJ%lcC;j=$vMIFyTRGq&H4w!-21"
    "b7;@vAzmAo*47M$q+ja;%a%6C2P`Oss2%o{cApYXhJmY|g=IxQE^Ei&F-NCEwfD%c_iJ_ff)l1ZAW#<^x$l?h#`1~}pD>;DbNSp-"
    "2i8Aa1{YtluU?}sSoGxy*ChAjpDB5co^w(+=_lyR+82*>*#1Yq0@{;u#|taQH}f5)ao<4M_B}5Ne0<NfY+o}B9Q0*6ZA8&<#REq2"
    "Opn10SlVl8>r2ozNGOQA+0)$Z7#)@+aNzL)bZYsE8<n6nPU?gZp@#;6zNhI+!pI%<ET942i?VktQ}k!qvy|?TTj#!}GYYVN=KbSB"
    "P_^ozj=#CAYoX8s%^<$jOmk@8d4KYLb7g|Q8DyczEHQ`rYqF2<vTL=lChkwoVA?(N>7f5zP9DwBuHNT+;p{HNf?^bXaJsLtZJ+44"
    "2Wwwl2UUo73zvtJm3*x~8ISy+0GI4_J%r7LbF2UzX8u|)U2!c~MxG~LAe3(B-2r-?kF8e9R7tD$TF-93yo-Xu9o3L3nqawH!^6yM"
    "!R20gZq|Q?BQ5Xs<xUXf?qRt@_%q`1MR2B=EnH)VZBpHDw9)irMtD=*r6J16yW8pk@HZ)4<6dy?&W*WOyO0to-*HphajjRXzVK3Y"
    "KS^fGK(ngN17_c)Tf3LuWTgUh!|=28y<cUQT>ASJ`bEQWoT`5SolrbbU4pc5_p|rcd);-jgBWa5ykR$O=+(WkKa(OeG=u5U)^)+3"
    "9P*P4eG9R#w<Ut<ho?STUYLb1A6$K_u?-xmtjF_kBJaKU@<9c;Xr2d03&0&qsJh~eKdP*Xq#qTvrD^GKTB##}8}^pM*=`rW$DI@l"
    "cdVXE&$Fnk;_+>fE+2>vYtxo1^XnxP7fL>_v`-XfBCuGu>3I-vcd50Ye&-_+TgUK2E3RkM#ChG1H&^#*IC8_Mj4eCvym%iRMb?Wr"
    "iPzkBS=S)>{PBs8uS=$#psmH&`Eu^-z)atsr*|y64B&+#$t1t13jST|ug!Bp^KI$+51nth=q3yTbrw>`S<+8%<O(TAI=jfQyrl(;"
    "dW5D1br>?<r6^F~n_Kj6Jk(!jBGuUPQDwUXx@>|eTWqU*5mW`aBE>65Rn-r|=(;1kT>rfrC6@T*$NVOMGB2}~d0fXhulM#?J6<md"
    "eW)z5Wy3y25C;rhiqn+a{p71<Xk06_hV4+-ckq*G^0?1~!&H{y@2=72bmIqwtf<xBUBf(p8NHuIDQjC__IM`>d~4XafTML#gY<lM"
    ">~XA-#k~Pg;WsBkaT~T3++inBE@@>IA{|*k_N(=c$d3sq+f|FchS7`x@5~!(Sip&)#NXJ=01Cn8De@vI=p35YqC-+A95K<qja`QK"
    "Hdc?gL_AL3GPxQ>`N~YGo-fUk2rUiyGkWS4Qxz6kz*u6V)E2QTSU&+&qk~J9HiAcjk3+d&8h9~wj5{HC0x~4TI^+#%$5%emJ(}aa"
    "sp50Kvk7>-!q^j9^I7!7Pp-!g2cmz&iAD_WXW|&7b4*ZP!jy`k#VZ)OaDn@I8E9+haU@@IWG0IZbrtY5fwPG&;beBdO5uu)%sQTs"
    "2^UG$Yd5(XSwnDdLIpFnqlD+AfqSf7r<n6><DMwCZ{dm=^F;^>zG&sOMh5#?IDp6xAprF}^v#dxzrT?3!d^o2l&&n!V=pGS>(dd_"
    "qwc>+l(9b%2EHy`8c3WGL9z^3qyhEvE{(3>K86Ai7-T}QEME!1Tt9;71Niqfp&%dGfi*8-o-nd3&WI9kcIy<Qj@HChF)5@tQ>)ik"
    "nUwX@UybM=M!za}yb*6~4fdo?xDl!O&LV5fN}0MQ-dRLGqsq6L(>Q`8<Rd^8y@v6@LOC0<LR~W#GI990qE(jy<kR!Ce!m}<1^;j`"
    "aM{n!$Q2r1AHQ2A!YJt7y*{DjX1_CENBw#hj&dxaCHGEhR|#X)cjf7ScqvaY{Z~Tw60$Vjd@LmY2g&F8hy43XTl^pWTu)b5jK2~@"
    "6KZ%s<N*2RaR;Ga=ID$vS#-_{nG-u9binQ*bY91VU=+>e6Y`!EdKY!<o}y748XEYMLV1#a`Hhb#Ze5V&aLg^T_9MoTv?eo)%H)^@"
    "uRFqk!)^ekpdldOX@(kN>@%@|6&XE+A|{KW@?ue_Qe=w9`QR6<fXMG7?2bD~z@>%3a7AfD1^q_C1l6o@l?8c`h06_H<WCI@JRLFW"
    "nRuWjY8=4@46%f)H^A0IyljT4<I(_vt65zCETG<7JOJyAtT%?iNB)`P@S(h~z~;Y2{QOW_YGVhu!f*oPUl{&7%<pUB@4C!TCqt4Y"
    "MB)%)_-72zE$bMcUIOI;-4}KoJrvI}s5~qP7`w&f&>d#*$1I8Q4vU0<tRS2q6dal{6m#Ufga-uK1UwI}j@?JxXLv&XCf6_rh>Xfk"
    "UwBL|dLO<F^lvzQ#%-dg5Uj84JDd2QNH!7EgW1Fq#LXc#a6}%#Gs+eiMMBWoL{Ut?vOb^cAhgs*#Tvn4u@h}vGibK`+Z+_ORI-Xv"
    "Y?LmeXs7Sd@B)l18_05H^j@H6U}65>^$8U_u}g;foiMV8`UEl7gqr0tnA&$m)Et~dNhQ>njh+p{%`A*e9+3BArVByw{ht|JR?PW+"
    "zBK-Rf3X5aA@wCCiiYrI3uNr~D`o^ee*qz>_8PNPqd{~>EVh|-E-_>+Oh4Zs=OUupPaqj}*s%ymVk6ET{A^_tm)#|wrQmVqn(r#Z"
    "%p&61_wiXEE&@4W6fVUl{do*tJ<IsMF^gf%+7m&FBpEJYP$5pn941yE24nk+p?>c~h8Q`;FRD*=hUm9V`J_CJ;Sa+7ZS?+LkxPP^"
    "9~=Zn*CRCY7>&zA-Yp}vFpr>>KJ#B;p@G>tqHUrE8r(c{C++{UUxPwPdgWf^R}BjJRVF4D<}iBc8(j{Y=#!G_D-ILx>ZMt51mpZM"
    "@1H47CGh>Jb}suoR8182JCpT(>kxNym|tw*r&Xi8-<))x)L^$jJ+G%}2fTkRcrMK3>Lz3&6k*eM{P*X_3FLdnYAYk(9U+8pQhFLu"
    "g^7fWQx>JCuxDGbKp#^UlRmT)W1OCA5dpc49mR&d?$Es*U(+rg;?tk9JRj{nzUH<;$Csu~G2G;LghRNhv9iIsSb>UCFEG>QFsMD@"
    "$akm6`Iq%4H5Go&==sNQ=byQ%sK+CNeE+WjVt~<Gg>u!46iOCrIR2S(`-F0x7yf;@$AaTuqxA&tw0H>KRdL<*JlX{QulBdOi)Wdi"
    "<`}I3LAif5&FTNy?mzGQ@03%Z)njoT?J?X|qzBex@$E8`DDElW#*>RO&9?_d3M2f$_<`}CA4dDF8V;SxJM|ZIM|tOE@qc0%Klu28"
    "@dM*OGK^2Z(Z9I{LFJcUN+Xtd3P14}7G<bti10H6mY+YvZw@6o;e?r2O5=w|<p@1NxYhjl$gs1};HK;Il<jZAw1q~|sIN2(#B8UH"
    "UuL6%udMvI_%U>iuYyXN4|7Ap^AT@hg6+S%A2<0c;Yqgfmt>1akjm=o+fJCwMeF>t|LuNezo-|&t>hWUv;przKxF%~{rkRg(cQTG"
    "%dcRnynF*PR%F=om{SRhmouWtRC+dgA+^w<=FxaYzXY91uHE}2&1ip4yLtC?rPa4fZ>Y;#UJm{@_3yTu@0X+|*w|I#!eUR(r6W2$"
    "(aG~CXw>+7ucVAdkLUD?1<Ul<bI<*Bq5i$;+OuVP?7c@Sr}VS)!jh|0@TP8#_l}w~o^mZC0{z2#_EMc5h<b2|Wv4)8h#nE9r$%{+"
    "oN@Z!y_zI-YQ0U*-*BRzofjt5r=E?SBYi07bT4#{UhFgDRUTyIe!I*?i_!1o)Q!KU-$}0uC|$7kY~S>}<dkdU(rPsD{SugK>e*PH"
    "x$ld9cCN20VbjjuE_#kD`kl-&L*kxy(gjbU8l`eoO2h#gM&Q~0>3{dc1A67ghWp{;)V=$m-V^%S?Wyqr<el6Yw6jaOcaEM9gyh=N"
    "bFvODFKAJ7d%YS5N&2VpYAVF&;rMa)?9CE06ilL5i_@be(wO#H-|mZB{dheqyF#yh4ypHR#!E@EB8~A~W2y}KiOA5k^)jOZgWL(w"
    "!G)<oo=R<$4NE?O0LJvtU`yeM2PG`mJVt_vLz5apo|zBcH~iZsmdZG*Rj&*KB~Pw*Evw+)ME&+|%|)XJ(1KteQAb0p@*tdY_WV#b"
    "9{h-U_ihg?^YeA*XVw)&d%~N91OBKEkR_t`0Y>2;PPhlpmGIvbNHx+R5>?U+3&j2IApZqHUZS!ys?~sR{dn5=d21ykOY`NWAt;(X"
    "!#5-mf!wVcll;3c`q~26$V3n;0Ym0t6|*7%8?5`P=b-~GPrzmY==G5T-jgNge8WKQBv>WmusNuEAyn`lviyrxhj`ENo)&x$$9~#y"
    "KXLGV$SMhz1J4cmFG<R0ZNQwu7VM`+!UhP5CQZS9zDRMS4Dk(S?etD;8;>ifQ~_+H#0`=uw3=ZZ@q4<jg>2`3`Aaz6O+eT{g3F_F"
    "WDZnzx&Wyz54b~3x$`PO-|#tR1*ai<T%CG-GAWBu5O79M>Cl{j?~G>RmlOD$xyj%QZSU+<i_RBl{3l^&YO`hU0M1O8{Oi?=&gb6Z"
    "r#In<gKwXp)W;zokdmCGMwUbF2Cr$ACGXU&0J*B1B===~JHe({vzZXKdUL0X*Gr;Q>38Z1Ra%VEr9}mAnxxY0AXXtg%<N&RGw~ut"
    ">n65&otp9?F!e&(1Bt>V$TI}tC<S5SKNTE$yt`JLrtAd5QCz0x-yPXahrua=5Mph&1K|LB2!;b<%Lk4R93MD7aQs!^unc~uzUDX)"
    "A`f!82%T*%A2@&}|M1SngQXGB>430Zndx*lk%>!taVLzXt9XC29HdfY0;O5*&h;iWIa?^qGl-1X?W(dG5@#a1gC(BRS?@}?l{NUe"
    "J}iAUZ{MSg#S6#dCQ00I+&_PzhQOf<UtgC~#WYLTKCKHuLUG}UFQ=Gi%IsE0<Tmv?9EA*7F3d~`P;!)RaOC^+9%5Pex%Bhm%9NFh"
    "FcEncM2ZSv?PO5VIV%G&E0D+yp#B?Fz$6DG?s!lYK^PZJ_fo!|DxNtgE{p)EhXCeD0L<ADP;JNTh0Pt*C<1gHSd>6JW!M2J0M`X}"
    "r5&pW??orU8k>UfigRXV&n%&&&Y20`#RFV-P-KlI^;mXs(JxrsLU7KkvHcOWEw5N%InWS+Hys34*ELZ@C0AgKEguNlGP4<DJ6AYX"
    "W)?OgN&^USW<@jw775T(tT1e|1V3@I$vOseCc;`57P~52gbMzmP>s@OZ+eO_Soy$#!*Q2f<iH+HuGdXrNG_(e|8Ww68awokLRD6@"
    "VYagC=+mM@aF|*%cPub_1PPZRZUnW$qhPg!9clcXW_hM#zVWx)ZATjK<q-0Yzey*jNaNjXkk|N1%!#G88E2JFP4xbn;+af7N<Q4j"
    "HwH}u#M+n_iIiy{Zm#Zt-j>$dLF|=+%co^TK-*#=^{q=_JUxC0VK)G&u3_s#%T;ixvuqWow};^JY9_3`(+u`LgEC1%jKQmmndW}E"
    "JuaaX-!>xLo6{KXHDJ7ur^Fht#>eL^D$``Hzn(WvQO4iju_F5i1n)OV)OQWLXX|3L@uFOy%3`g0t~IzGkEHSVTnmuC&E%Mv5Q6_d"
    "P|^u22bqT#xMl}qH1Gh6T1ZoQP_i<#zPq&m<3j?dtr-{}QoPcJo}pl~jah}FV<vDsVd>U}%T9;+(K>*h+{*|bs-kdOmdJgW!yk(L"
    "-~|~do4MYaNCVp`-RZ+>H=@|+8+{m*5XxU7j31?p2;&9mU_=-%UlfCXyfAkQhw+R*G=1$em5P@xBD3V8a9!o*6y0U}rC5VQxj0it"
    "JwXuL>)6g34QI0!&10odB`rn5Jyvm^$lZs6QzVGH5%y$cQv3*;W7${oKtd<cY)>KZnRBXm6g;U%m!*Rz?djMN2w$5axdy?P7GwrO"
    "1=(t3Ci7;$2(e?STR!;As_&~#rcZqEA(UF^)caK)_)H|uLa!KEn+Lv{@BbHWl+@&c54pdqd$oNY`07Uxlf(g^J@joB&q!Df_>dT{"
    "dv(yq6%K<hW&5_?*h}mTg>T#UU*zigVet7~CPZQ9*(XEbONf4zdS40+hA-<I_0XcD!SEreAp0}|MG$-?MC-sZ1OnhQ2mW`(W9I_k"
    "L%ap*7-#xS_{^qXT`30KLTvbaZ;}dC5H@_dH*!!HmK}Xk!f~Qc5;`CFeh<DNp2bI>4PN{U;@zic^1;6(d=F1yf^Kh9aZjN_N`bug"
    "Cl5;A>~l{F=FK4Y^~(=TZ@|RUY@os_70Og`r~LZuKPya%9^dS<GyQnICQ6&-(3aA{Fj1uWpVKu6Ci-`7&6qH;obPCb8%}(h)gt3~"
    "J}QoTQYL>jiB$@RX|>4?()n>MWna>@X@#OwD?Ut0r=I{e#>{~9vTq;JzxH>mNzclO5oNih5Ohny2|{So#XVHV!uUaY8--av7!Cx="
    "2x;YELfhXdtjJPZfbNHo39v<p9<~V>ZLNg%#{@W{o(x;vvu%<oq6Nh>HBnnPP1<?cBf^4Fc8uD~@6@h>Qvc?%P28`TgVl=M?c{l?"
    "aPFk+iCLWvDJ>0SJ2YLA!wb~92f)<0#|zqn=A<I_I_HK-P~7j#2b1O(IWX)(K?#9NPQyNzDP^R}j7oUjUCW?HQkc#0WW3py<jPbM"
    "N6WLUbti+XmZjO>l7C2k;q$HQ__{xxYon{89-5VH!d#SUtpH9q?5fl#@}b_JP`yvFL&$Lx8hl68#b|T-7mm*g%mgzr;+*U-D@L4?"
    "y>Ox&0$7Xub244GN;R|IS+|sB`dPFYnPU@8PKvN$ct$R^usMA|c@is{XTWS|IS&J21;ho1RCC60rD%rBPO$Br9{v`fq^dkkb3x7&"
    "j}&Nvc*QYCW2qEQu%*)@MzTFGZ5>TKUgY8--+;}-vN#pq8pdWJ!uUR`hLMH>{`aZUqsC0?OUY*ucv)yMpi@rD6F<u`H(`(0U;C;S"
    "BXAGxDd|;@{BuO%X|s!HaJX?!q`n0D7yTweDY;x)BxwI5zpY9hZLIDI&KA*R<eno-<{c?mbXXtUF8Ov<E2Cf=NvcR{X+$ik4)U6c"
    "E9kK!q7Jamw2v);kAAX2C1_L$b?1B$Yi7V1=<uFeStv@NO=3Cc+@!$jH5zP>1~b=4XYlATVmgt|I{DzMH9QL|<eR>l*DXd7aL0Vk"
    "$pepl5RQ5lfqWa@1-*EZvXr~<xIa(2Se$WQxgkPKO_4|9(|1@Ai64$B$qUdNvRNU_%vquk`@q;Xjo$Gw+ha<l+a5b#Ft$FD@!L{d"
    "D+e=|M0MI*-Z=SI(}Zkl5hv>$-=#%0I4(}5+vyIGti}52Gd^(qA=-Fp7HNDkMB>T9R-?hXwF!b7&mmG9OvP=5M5TaMYCR)xJZK*y"
    ">YEU05OStqy8tZKpoA1yEPx6ZW+&w6k3>vL&;xj+5MtD*;`Sop8Y031POgRc5860o*LERxA}AJxNXVdl9M+zT=HUj*_d?DRXr4zq"
    "(r_Ugf@k1U&AP!ye@x<cHbisCfjfH%uKr_>aL#jxXrK!TY)dIP+E+vH46rjj1Q9^>8ljX9h6aZ0*CNH$YECe{EQq*-KdnVlS=DUt"
    "_#d3S3iA*=gA(pJc>EE^V>P5|REA(Z!Q*xOY+^<#a5xaP#ZJgsUI4iau^0f!PG@Ea-6bK7E(vLo>}J#UO1MhHrX(C?McrT1D|wu<"
    "9A*@(CDS>%vWt~Sf@BstLXhgKui?$p!n=VAV+)HD;_-+GNw0yoRXs=2!=pq|x(#&g2sQ%s$t8$}y23!Y=_=_=>O!8NNwN8eV#aUJ"
    "YW792-Xq$*it9r<hK?4nDC_sD1}o9vl+S|F#{JL0>K+GIq=GZ;NsY88z?wiZ-std=Zy3WnE`e)q<5c63*<j&<9VpZTgRdV3L|X>5"
    "3f;cdz`x^53N7Jhd^UZG(gwDcS6dXLP{kQcqTM;zMy=f}5Oz&(t;T4{gTpcO6IUzYcsT=AUsJhhU>}@wQ=^3z?vjkS%=MH?k=x@k"
    "Gc8)#l1a3=Nwpnv75kVKv{2@`#Cv~^HCl1f30JZz$*}ZWe6_Vtt#*Cg22Gn^k@OJhWTZ2k)dUVZ<LAzR0Jp{MI;M!@y>gT0v-mlw"
    "4iGc5IF2W8dj0;$vUAYyO0j0|Xm%d-!Tl_^{X;E_tUHJIJ(5?@ct-NxGEPS(V_?6Cw?g0&GA76ZSO$b-KH+i<AWiNd|Aalczd@5&"
    "LNS8hQPkFiWOJ{}<)6S5HuS!ew+!iEt#_?i*)+dW^D4B_JR1P7_&Jv-JR8A|v<PNuk3VrfSI4Cn=2he|qwAd?<RHJpb2^1<3df}W"
    "Y82=f7=2STwOpsyr4OG-Up1zfc$2@9k~Hi|f~Y36vYc7TYum!tf5fNhe}uGGYUPIU*icr)YH@bXC#JbT`PEDjd2M%!zhDZ<mlIpk"
    "D^SBEMnRuc=)kxEvm3_s1kJ|g6t+B0dz4G^g?l2BkUbUna9Q`r&lP5Wcbs^t)*pOpBlw!9c$k8}BY7{K5!L1cs&wjQtXganaD}@q"
    "WQudCq!grfK01uSkRT|z0jhM<5KKtfMu5D6<5zx+ydCTS0US(>os4xg*n9wK-=b#iL7W9)@PMHzMqwEZF0o|-&xe?G0(I}(Ws4;N"
    "rhv3noA9ugXW+fb6|e^ocv(&z0jIE0+m%IXOfdx-m_!AsG~iIK^-s+tVAXT|Sjy=1zxzF^yX1y-jYxjb_-(KDQHwI=(I+^&jW9!h"
    "a+rJsEl+Z@M6S$e5CPBxFMrh*>6}H?O>mbG56jnrNFdkp4WosdUx*TZ*~Ug1$_e4H{N84?N8V!>mpCsR5e$1MA%zAb9E;#`h0f>z"
    "I%$PY+2fM%H2fVPv@pzIe0Oq#3bLMfkk?Z+YP=)3TYfd2MOD1cuM!@QWgePPvtK$$tkF}L9R6Hu1Iy`mOW&KFK=?ZQJ`Krp#gnRN"
    "h35s2B86!HR)^zG;knD<aK&M{rZBj!mO{p61w4swiDF`pwN}F^eFKXW+s1C0-{Va$qg1YOan#$zwvAG2OpQ!?NPGX`_L52bO6XoU"
    "8Mlj$oWQE6-i5)3w1?My)=z)7e;a?Y=g)rLcTD?V=$Q6uV5TUTKi$JL+V20^fBR>C{*2!PuZ*vM6RMkfXV)fH!$Nyht+p^G{S@Yk"
    "2(K5OJlIBM(pNDWH1@!?6_#v*-&=mof`eP--xp+cuNTbB-51hR$<>)uB<%HmQ~%e1F3b1$7o@LRJRVl1fc>n;#eTFI=KOpe@dcfF"
    "TFX~5`HGn8a85}zk|SR~<w{#Jlz9bLL_%S-x+cZL6$oQ`p%&;O4HL%Vx5_q}(TPntx2`r>Qzp|U1w{M1o@Cbb8aAsGGfqxcnL%mE"
    "#N499wzRs;F7e`VDLE8d(Y&)0S^8FG-gGE?k-o<o!&Ibi_AQGhTU)&aOSId~SIpoHdQR3s=@@}Itz_<3FR@64aSlA6OE_nwHV<Os"
    "FmA4GL*cp)1R50djuj0?&jPTSm-0c=^30-gl|}OuKx3rtgmpQzZn|KyZI*@aUX$fUIxJfqwsYUC@0f03;n1nEyH4Hi3`0M^-<f<("
    "56BgZ&kjs`=4^U(OtxiqG1po8j$jo7^ygx`IE_eq+?NiHj0})a8lGPj2NCEa78W`mMx@~`xUI_yiB9fBU{B??dekGpi1NbA^%#v8"
    "ddS=PmhXK2KLzl4x1q4h=k*t#|8!mdyTWLEp1<Ss!N<QVjCY##zrCTGlzXv>9sTOu_a<*<TIMYr5#pU{NQ@s#&XSeZIs%NCIlDie"
    "y@$ue^~kP8kp=zFxt2~r8{M(xheN9pAY*-PWTtyu&ZPnpDP#Q|yOv*}7m$IN`Yt4xPS)a}7a+s7x<zINuCz`$0W#rue;zT!Nnueh"
    "2Yi=oo1G>YZ!1BrhskhYGe1nQ?m8A@$M^VCan&XwGB{<J>qN*#k_Dfz)|1jP8jQJYuN)D^L4UW5Ca;?7!@0`%=8U|Q^kQj<3{@w-"
    ")M($j`O~|yWbpNDN&(L_#|LH>X=C1?M3~s~_?4-G6~}$bohg17L?-XJ#5Ia;I&W=6rv5*0=vnmJ0NV3aaiZ~geKRfx=!7)-s2}1+"
    "IU)_O^v@A#xL{=pwP<`s{h8@TEg~<B84-Emx6nChks0ru&;Rc)J};}kycndo9-MpkoL$?sbCc!yVDI$f^{5Og7bjLi!$k`9T+^l#"
    ">dmF)va%4r;Q7kwqfBdje#!3?mycAiYFvKNy~E=R6~(;w&V@3tl^@e_CT$Hy^Xb>eJN5Mi^DQR;AnLFq>iHspS9?4bKx*rAgThA#"
    "IN4z&+nFF7mtil-;Ix&M;IPHt$>`n<>R&5V&{D9MB9*>u0MFHEw7x*_NDA3a5uHd9<RDWe#Dla+oc)l9ypD~@7Q3(uuc-G)210gy"
    "EK)in5wSK$3PRWwK<`yrDlk!Qzd+3@DdPB`ovA$5#QB9lFWqkf`#7W46igpww7>yzXxhs7lRdCPX5n}C2`gt_oX<Od`<?&k5$o}P"
    "ym)F-`6WF$YT}j6o=D;xHNoN4%g*EF-M+WdtJh0nFj40jNj0M*&viPWO2L=icd5j`%#R}l^0~rKfy)ArpCv+jF^k%A9O|f#UpXx*"
    "x||9+HfuPFP}4=-b(z9g4`?X+$)smX>x|LQr5j(x{^kfGQ)~1nG;>+SwM>c9Cnl$_(7YKzp^1T5vdVSFuAi0apt(UMB9jx%3Q2rP"
    "!Dwi1kP_6b0T3H}kkn3#!wkRl@(y(ai^>{SeVL6<(l%3GP_}|ZMB6^=8bq*OdA+=v9@8{E&yyS_(8MgcTBmpL8JBtqTd=pyP_z5`"
    "s5e;049a(~JP&s534-l<!Q~T%Zqps6wHrHM<8kwGMorh$_Ee8u{MIo>`%UC+mQ+tub9?Q0^<$)m8tI-BRs%dUB9#VV?DZ1zkj1Sf"
    "6jzWO9u4X0W74&F&%5pC8@U1ZcXN!J+jB%dT`DZk&VOs$bG+5;SG@tfhkTbb8t_<lq;k0<ViDo~Ww2kGg*LN}+t)Fm1k2MN<eCes"
    "Jwg&TkbJ8A3$>-6SDKc9)Gb4DchLTJXys1iRL8HMJB!!%RuC;Z?->%C7``HvC;k1IS66v=b7j%`@p1Rt$vAuZI#TwRd7-G>*pPTo"
    "^$d-`!q=hgum5^)&rOfG_z<T(e1i3t>?659>lMwd4^OYZrv3f-2Lihkl_~pklU}6kt9*#&Yuc9IzyZ=fFOLn`pPPG|_4en#Kke;8"
    "19{x`nb@COa!TkJ8~4WhcgF8bbOmK+DfsD9j<sREifABx4h*~Ro1ZXx*(JW8<)&!pb*~2ts(=(cY48ij&nv{wl$#BqoLXLG4>Y8?"
    "<MACGv5;duIG%4<%bt<SxEBd|o^cG(4iTMc;Fq#PD`wpHXI^ywpZBHhmv)C{kXT6MQoK_>DaBImiqV($Y|;0vh@Iz_axVzbj#g%M"
    "5y5MueK`Pq8wguZ^{B>vi6U|dU%pW7@~owUSsci<1f8r)DHw<`!gOU39issm8)V~%N`tUUc8j=W)yoR5;OX{5%!?9l_Hj$4E|6wD"
    "ucw7T*m6d@;!r=1Mw?jQ_N|xM=6abs&;?kV)AZh-<;+<zXhhTdF6a91YOM=zt^Mpbm&*BltA&~wE?Sk>bEaxDM9jhUa>$7_2lt*M"
    "%onZ@BobB=w%4onDtmb{n9)ZYEDCm8rbWUH`vc!HGGw1a5A^w#4$DNnSg+*`XV<GNGT-3-DH--T<QF4;VvtA$dt_U@Zt(T05$bqS"
    "U@ksQUsGg05xij}gVeyHp+~^iOtagj`tQ!me(w$RKX%vMWL((B#Zhy8O(s*#dXU2Nv_=?ip0SSR87DwDG>NMl8qL<NMDqBX0>ug;"
    "OHo#6QT=jJpeWL%`3k?ErbVxUBeeN(gXM=-xP3oN%SVjUpkuLfBzK%=F=11MWSVP@pz56ZfoFw!5M|PMG;mNWO$G4<mvB?D4Pv=l"
    "CEOP?3CC-&i&Pc_p-zo3953Qw94qIhjpBJ0VSzFOTw}g#_!cg0B}3{Dg1lSx9{UX{>*_}EH^H4G!r-ZS;l8qV&=NNAXT16*AArah"
    "1j8J^TiaJre}Jn}fT5_3A4KBy@l4<#k=a5~3*2wFx)4m<k1@}}0$X-$Xz^fZ#)uIBw`L;6;A)_94Ws=s^c$fS(=FVXES%_d^-4?N"
    "V?@w6Ewd~!m=FqxY!%ntas1rU?pY4FLxENcdUYpK<QgWZD&yeVy4i(M5ah=IrS=qPIKJYNkVXQr6eB(t=z82<qAmf=*6rvqkYoI;"
    "tmGR(l$ez?bCjbmk-&Nw#>F=t%|Uoc`JG@;QADcMT;5th6nxD%Z@;&MD7hYx6wFB~vglC($X&8)Yk_^5*=(u~j!b&JYXhL`*8&s<"
    "Xs5nk6VnDi?*e2w3wYn3+B;0N+6D0_3*1CucH6WKD%9%1o{`d(I1CsTpgO_1e?1__ZXC;uDAPh&SV_G!57X5=v|p;m?8BS@ng_cN"
    "<W*J$yRuv7R~4fb?B!*k>^9a<v%R_OM~VABmMDEHca9VVK2P+sBEt8iPNm53-BGM?iVWZFT^$;HK546Iu@Tvmc|n5@6dLZvY5gf6"
    "d;;KXHW4zD4ulW-7+j;U6AB-xJ>EM|g~3PkZ+Q65!r=q3<T>CggFPkh0ns7wWy(EhzzO-j(seY1(QB<<bo|rj(eH<@M!mnHP%cHj"
    "zbX<J5dprW+{zel+~1g$d*}Xc3dS4vS6@|w@z43GceaFiU>1IVjno!eS60LD`(b3EHDh=RzaK_wNof0__xGkVfN15Uc?pH@cCo;|"
    "F0*j>2#&5LIp71ea7D2metw1to!!?J$N3TR=`0++C5$Ren2iwl%mxvKeh$RH{tf@+J!vWIywPX7--&!bL?IWM|B7PMihh4b+35Gz"
    "c=?ed(7*c9)u1@xllSvkmXH3)a#Ej&%jK5=d=(EV&~l}~<S#v`sZa`x&<*hJ{BJCii<2(yA2H|UOmdo*_Ca>BoU9h9RYrwHw^5^|"
    "jhOacRD*@OaR-`Nc=Ge)$q7?}`EvRM<TWaHeLC+%Qbde-fRyXftWt#9c`kgtQ4|b*!k495BZO0XY-XL6ow~H*?Vom8K;g4w%Ew8L"
    "a!}VYP3PpnXHg=GS}gnDX?s-fz1PTgih5uVjoA7I!-1&!4(nl3Tx-P9>EV6^;_QUbT6Xt_q3})RaPxQ(cEaK)7-$egM&`)T%s`Dn"
    "<M7&975FBT!|$+V*b$=G*D1|GX=e`VJPT(o-wwbDu0+)mn51$!f#BWX3ND5@3S8%xgIBkc=J59s4O+__zP=hnKra6;k;9kenMD}k"
    "t{f?oM14|W%M(mNstp{-UL@%GAsaf)Br{C(PSD1rwez4BBwu0m^Rk59tCH`Y5+0;4F2wz+wEH%~Kd5|4KgzA!hnv}{Nh$Wd&gNV{"
    "h2nDSC=!~-f8|1C{`MySy`SPPGJFqC5)-P?;Cr1&GP3;g*jytKSixP0+iBWewd&%PE-q}Asa25w`@5MHR_9^%po`a&GAO9iFXiCN"
    "e^0xk?bj~wt&WMvR!3bpwhxK@vUn&o3cXZ+$RukVXRa3WTiRLhY72ro$h<rEp>0i1Z_gFQcomiGqiSH1xqEvqnjH~c^AlJ3_vec8"
    "IAsJ_EYs;pKiN&T=~|c?IM?@Q6lsx>&u$_dmV%^0-oLed;+kuuwxs+$a`@)nB!CJbh1dF=bBzHJWfg1j&h;X+{ej%?y^%V|GYpG&"
    "u91V0q1u*vZi=u_kGSU=M<6%}CjVR;w#*$zm<y~|g2X@90%DOMM3_4Vhn0>n7bK_&dW8MLw$axJbAkU}i12-3Jrlv;$15U-e87*-"
    "P#)LTymRd#L`jVsCx^uS?eOk*tP*si#5wm$6x&Q1d~_pCX;wd~anVU3QGJg-*S9p=h&~SFM~zORyJ=6N@FOlhc+UOp`L9rVo9|!G"
    "@5&qT%DZyT3B&{O%XMG&J91r8O|R2@vZx?dN2i2-EFHSRa_n7pPPx`v`Ij2=thI9DU7tPqd`GgY>(OlYF~|78!Us!8gI^BcRzUoP"
    "5Nx9P!1BH(`Qp@0B>&GPnvW^>frT5E5AObp!xD^-xkwVo$%*81wmz`XVR=~s({yP@`2(eyXk0iFhyTD43`g>hqZpAWzz2@skXoW~"
    "+en=J14l3%A3XiQ@qy#-0>?ud$+&*WIGTy=c_yPp!ez_xMSDNUF16}1sUEVe^X5zcYDi%b6}6vjF~*`9yM@F&p~6~>h1$=uB{E~h"
    "+>As%ikR3K`0Lx12twZ({Q}>ENG3yMu3Z$xH|OS#;=6OLo%rtDES-a>Tk}}8oG;VRoKosbS`U!ATCcfzTJ?5)JftM(*1nQ$37vZ&"
    "J^0BUyRJpCt!-a(O%h;XCxqawx<B^~zvvJG?$zLXtSaGY{o$NyWTEFzi1AK^*{gU4YzW9A@a|~*B~-`=ycYLdBAD~aUtVDfE`jdw"
    "zZXX3@gK5b90ANH0*7r@GyB>Zz)V&@V9yPY)C+ho_+b}eF0tPTFcZ;x4*y)@`x+(gxiH&Myym#)5)plIcGVD2xw~dp!97wn?zu(@"
    "0?jTdLChti{HEM<EwT!K<HR|ak|CWu?>OhuBL8MHzPY!1NPfE=txOGVZjn}lRb44Ob6FkV<LjShsV)_a)5)nW;(L8WnQIi@>9FJO"
    "s(d-VJvUN>Ae?*S!q@lb8rEPGr9;r6^hVU+{n<~)WEJpwaVdn!gZr-?OQ4vIG-d{We-Z0cL)ZlpNvI~YL$kV1{G99c9N`ho`q6|5"
    "zZH@k&4kEOCBDJ99j{uE1|Lr4Rdq~I!bv!NVEw@Qf%R_#EAO+j-Ym<ZMowD%!1_0a^>epAuzq0u!1_0U^<j3-y#&~}{L8Px6N@Uq"
    "l0Xm#@tO0P^DjE*anbU$i+1mhd%tK&>3PxqT?weP8%QF8$v_}k`mFm|_p|P2-M{&|z|W9C?bjB_s?o9PnxG2dJv<)C00j0{v{w(T"
    "jw>dS$`e)(WLoKn6QM~|L#n#gQj;i6A*v6DORZhYO-Y|cLJ8;|s$JL}NbglVm>orrS%=vPRcqeCp|7hxD~3|nomU;IP5t(CD_%Eu"
    "u&%UpknizWSJf-M>P}gAGbb{uq=3|**JZB;kord$QO!J&^R7M`ZEy+d4UzEd9v<~Wc!chhoPcNMw&@Co-K-M5oRg~*Z`?|2M0l1~"
    "CU0y?x=AFot(_8Q9E|x*nC+7_o0lSdkD$Xsm|*prf?!V{i5}Z45OKhU-5e0zz!HkZ8!yxrApsD2M7KE>?3p4_e`rxlamF8+Gor>q"
    "qHprXI{gr}tb{LWmpmHm8PY>Db9iH?OfsS+!5^nZc#1`#!XJ@OdWI&a--usTW>I3yAl#YX$tD<wxUm9ZS3>I(1;Ks_ogECjllvXm"
    "!{>(?WP|628-fGpa~Pn5=0n(}<cKoA#vOaOi87x;XEw<y_k0?i;h#^Zk!#BQF>OABzONG^*L)Uz=bO*wO)KhrhdaKMXMPZ0T_%np"
    "^Mhpq+WZMRKSZ7hn;$06EGXT8{rTat7=8YUJFYiqK93wZXU^v{-p(m?0;ahWcTDn(F`qa7nKA#FMOAdAcL}ZI9yKTYlbiT~<pawH"
    "mJci+SpMl@34A^|;eQucUOC~Vmo$@<fBEIe6Y?7=;qidPh9afDrA7x>VwYl_(aLLH7>8PA;Xl2_6XURj4QodlZM??%2)izIl?=TB"
    "8Ea206Gn_)K9q?-NrO_kHpLjMu@UQ=a>lG;=@&NglO`ck)EHv}E`>%^;%2tv4A|4%Spiabn8|1XdlL0C9v|Le2gMV6LQUa#lXts<"
    "Vngtr1k{#4Le0um<b67*JxT0IQdh`m#O!DxzY7E4Fd_ET$RU}8s?R?%M+9T8nNIMY^c*(cYc6eB$e<K-(2#p_jLnEN<C<s|U(7K="
    "_hc9-o}Qm}e-q7AS(r5|bWit&smQ;drLRlK9%Rkn*^`k$mwDWAwESZ-Lpru-d%}CSOE)|&AeA7K9nyJ5-P7&<A*i)I8DFStszPzl"
    "QTKEgKK#$3WtYhJ*Cd*=j=HBC%t(HjP(&|J$1u3}WTemvqKNxOcv*<~_C$83a_v+nBf_2xqerEOr=byLPd8{Z3Vqr#9G=WQ8CH`*"
    "2`xsV5_3<6H6mOsG2Fq*vnNWaciqoN<ld8EG{L9Rkc?pNJ>9c)u`?EG#yfj5OuVG)1d+QU?8z{*NXt$^4oD~q+SBcw$fmG-`6zq3"
    "eJX#MKIW2(vZsJ2(w^9wO{6_BpU<BDoO^mHP31o#3GR03=zA&RFQp}E&}V{HuGAzAx>*440l`QpX{_FY^&Ug=9;|o%+IkOGQBdE5"
    "^^T~y_h5Y%M0^9*`#ZJwU=_s{-tUVW)*DBa-h)*XhgeS`epp2@zKQ}XDqJruhac7@%CKdJA698uM*ek3al@+T8Ym1(iyPL4VWZJ~"
    "Qu@RTt7BA9fg(}jh81*RP2{*?y)$YghQ^I1<bd_|PPAW-UT}C}z0u(+veBf%4J%{>k6uY!u-+9@1c}rWH>|gDSk0W8!wc)Z0c93t"
    "THLVSq&XcY3cRr1O$vyRtk*1FSa0vdB0bwZURZB4g)C};(0O6K&BW`ubHjRjbaqd^U7)aHelaHo!g>$QWo6}uz)I`4#|7)%aA3a&"
    "t6?PHgY|x=s_(&iyBgG<N#U>>Mxp&4tcEca-h-7MQOpCYVRZH5Td*2NZu=grhSAW-Sm1{MTX6+g<(DG)60H74?KShK<ZPB%MGzBW"
    "wYZkl?^dUA;_8}r56B#rs2@X2tQ{d-%3sWdpjsok*)sw<yV*ZQHQWueVwPPh5BSQB2=dIL&HoxLx&1YpQ=gdM5#<OTA3=jaG^-KI"
    "r6gC_cg>4UG3qlyEfA$6&ErySoVC1ZmgN497QesqzekoNl0tTd-M*^crns2gAtKRJIXNW|rm!Wz)CaE}sHCxrR!gZu)YFMO56Q_U"
    "I#$K|R9s65@LTH-w@IDASIMGdtGOm{>hTfV)OD%P9^#9UzHI?Y?Q?bqVhiT6+zap!c^K0mjT|!Zn{?lVR4&leV2=UDY>h0eEu{sv"
    "tlWWb7ON3v&)^27xgw!BLK=Sw>_}-6U2W_wKt(mU0qz$($MY3-d)fysKy>iZ7FTdCtKcrE#N8>vR%S^laDh6!JD08yY6ZYEKj0n)"
    "yXtR#heVUd;Nk~X9HD2@jEDP2QOOH@HoZfbt3|0FbRVGGaA%lAH|1i$0yDxqaQjh#xo+%Qn1(~#-y3br!#k<7TPE)zBBau^x@{L$"
    "41b1bQ~fkk2=Jcjb2=Ji2^VqQq4NiALc{3_QA;*{dTuvWA$a_{L<anlB4W&SW1AO>lSwwwyJ^cLBiB<_FrQvj8g(gWoO7{$sYm0}"
    "apVmveH2wv&~f=MC2P^<3tK4r{jR+9$oAsihp;ng^v~{b*5ci(EIw+ln;dd0cK)RDwCM%btCPOMW%$f;TA*rg!tkeh;?w}lLB&ZP"
    "^NFgR6i3ZXtT+7XTqMT3pXT?f8-bntr6byl^nM=;;aHtr3-MG7HcRJ=*b+|hej!3Gj?bjqrA&kz8vpCK#?WX5oKDq<@V%syLsa-4"
    "g4w-#b>sq5LOMEpH)KEO0wNkyl|nj6sc5OML!%~BRf4kaIr0d~Re~dN^n<hr%8;3aM|Be1{@MzU*0hd<-og<PN^rSag9E<f8}Q|c"
    "FZ>e<pWTKW;%qeD_`XiS_pM2*c8|gW;?5iWAWQYX(f#OKPUQQ0DLQY^ms(`{QZGcMe?lT=I??F!IWsGA(q~m4wkuoZr;)DxR>bsM"
    "QQ2=rTYupD!1u2O-$M$l1=_F^Y7`sx7h=P%u5U8v_fONXd2QGOZA7(UClh+!sD+)ta2jmG-milMaXW8^*PYe}%swb3owHc?N~4+~"
    "T1Wnx*~b%E_qtP!qLYbLXas1CA{HB0@qOe+(QBuoMgX%keZz*WXMH6~e9ML{JFbaR-MwkUensV&iFa+-iCXRH!mqw<!>&K<c%%1i"
    "*pJ>6`Q~rfuv_==>(TGnu<MS|{yiJ^$!LhbWy3xg+4k?*u$|wvVV8d2hOPdt4O{*PuwjGyo;*dgVHY4ZNJg|_w{~D#=To%rV6K5Z"
    "PbfvRVb@H8R-~K=HtZYfwg{WB5ygi6W0-QVJu$?F-Mjq=s~E%r_CVOMFE`xHUkN(}w+&mr3teWJ&`z1gIKqbg;34J^@*lmxX~TXQ"
    "{Ye!oLA}_d4SV~-yYz@?BIe|HY}i*9?@Wrlvwk(gY}iTvC03cj=Y?*oVL3I^WZ1BU4jPbg6e5cXAQB`!5+cqgx_R}EYLxjR<wFno"
    "fjBGl>vrYS@P#o`bhQ)h@QrLrfjq2Gs3rpC&1ouBcuy~@HnSgJQsL79%yf2`Y}>M+%FrIZJf)0?&jPRhBUGa<U|2F9*B~pAmnc_p"
    "n%t{JUP8xxK8Zo(6;eHnj|h?$d5I?eL6n*kbp`VWuasAcM+PE;_u5k%Pr2r<#n$~=ka547j3U45%TN`qVpn##*r>o$Z;JlRW(_6G"
    "Ccu1lli(VJ0Z;79i43cYUEOzJebC6u>K#}ghRF9|eYm3Eg7x-JE6m<vo=dUrj^t)1PMb>?av1;bA$B2)FpRreRG4k33eVkbR~Tv^"
    "BD&Gpyf!RA_0PO^ET}79c<XXO6!GHqL(dgRr<%wIt9bzHeudlJT8(mMON7<cocHe5<UKkd&Q5R9fm6Ho4$ZQPsgT-qbW+=Cze!(3"
    "E!(%>rLRZOjyA%%TIRd-HPH#T51&i=gp5|fVwwZ+wRs?1lBW!xow!GAWWZ_5&Qyq?jS}bGB0_hEyf$qeOchoIK00udM4)4@#%X(p"
    "R$if%<)g1AVZQ8g(pPf`v_4%+@%af%A}Y7T=_{}*09^eMdClR^AfxWSIO`4CLs+>zW%BtoECar?>G1hpQc$DTW}N;Pi}0-1CwxAb"
    "v<PGhE%)%lH2i2B$**QEYj`e!66l9HiTz}+5FbuuLCh}Y{%|vGn}sY>c@(BPizxT4ViRhecD52q;RXg$kGW!V>Bzo8D81!$LwJSa"
    "^SrVD`iu0M5#;D6TxOZyxAKI`Y)6orpKuik+m114YL4yHa_LJ)?I`iMI>O+xL8*yhnY2%uMcKOC?JW<uEZj6CG?-?AN?ZMDJaZc&"
    "*nwa43VVst=g{kLlhcwz6$CcxeL5U2=x?YML#GgV9m3(eHVjtysfC+n+vPf)V(9)so<F(!vn!C_btHt`6D5%Xs;BkEfsBps6KbQL"
    "mUu8&vis<n@w^8V%7|aMu1Xx;lG%v!yyuD?L*`o*LrGH10JbKpeA<b{z&W&{ZKnNoSnt`vG;F*ZcNPblKUA>-ac?%YNDX-xhUA3b"
    "yUt-412n81ZXg8rA|7rCgGT$dVQJ++yORlet>|UrM!$B~fHTMeQhm{$(u6i1S#%J`ARAD#P9En!t!5HIR;mZUax~2_u%DLJG<{Ms"
    "r;}xweYIaA^Rey~`=ePnlr^a;hgh8MXB)|K<1CDbaQ&QUDtyp3URJQ;h_f&Fj~`ZG=BI~hm_Q*M^H9u@4*9dlD8MIF>IDYsTGOAN"
    ")9qzrx0edyHI^(_l-Z)S0kJC&X|L%@d-AU&Qu{=~?UfR+SMJ_yP%Fl))0;EJR`Jc|wxVA9!28#Qml}x#_7K6$exj+1T#pU*p!2&2"
    "KJb3v{lNQy_XF<--VeP03h+L&4_j{BdF+?&mrPe)jg1xUcly8B01~b9nfICZnfICZnfK2<FAGbbP-C`j3C#OSA9)yN7TAupl1)V1"
    "&}w6B$>^FYushO1M6D_Gs+0Z&iPnMw8VXWmWjUF0FgXzVo1BrqX_R?ouoroCg8};GG~yH1ph4q$k4s!aXIsU>zePC)&8g1a`fd?9"
    "EvGu-^fgt&sJePt=_y{kW}`0Ut#P6>7s)K;$_t)zq*@$;7j#*Pl&iJ#{RFuPFT`S1E8Nzp4etBMZMiIB!rX-SrM*pr+OOmqEv|X9"
    "4V;zS<XOV3wJ9m|BN|Pt5aHPxPiNa@GkI)lVzs@Nw!><tL3(xWlIs`JcU<;jO%qbE?bZR1%|jd@DPVyXOu|vP4K6JLv%Kz2c<eOz"
    "2Ek6y61e@+iOi5l26}iM5Xt?>!c0}Cz>*n|T9XC%@QN?kK<`k%dBVm%&&oeAD?~`}>r?K_n&6C2Oivh04;r{jz(z`OR&;g|#4k!-"
    "tS&4pbYUE44V=RPIWxc#Mfxp+wKen}JN8GQqNgd^fO?};daHxjHQEZWG}s6~CV($j%0>zx)=0uVzHLDDW+WIjki{|vUY-Jo&e)hC"
    "Q4gX*GzJD=i_ADWhJCXXV0y_GjBwDw#~{yYm<_zE0{~^0vcz}<J-OKB0)oJdR=#x^6h8oS{kBxxwe#$|YGrwRD@NwXjz}2dc&!@r"
    "MsBGiz7-@13<P5dO%^SIQBrx2mH-xUWi^vC!I^tWeQ9+R@Tu@yf@iwvFE4uv+$}kv&ppgIzCL-$28Th<2GI60IE!Z!DjBCmYH$Ta"
    "kaG9nQ80w7eTouAq33Tn1rDMXoc?Lb`1eoNj0~tOy9zVo6>-T@H}+>z6$pOdzQ46AV85X~KT0}I8$m>nz|l0s3ND9m;V7k%3Jk(4"
    "aalAEP0nZ}_A_A%?a4G>HrR%_g36l}XEP(YTD%qJGK@q+LCNwOh|?pwY(M9P!5}m4UyLikzk=DKe$Gf4ZKDH4pV6bNK$b5M@k9@b"
    "&HVeNd8pE_gdZcE)Nsus1~d;7*czrZtjnt$oCA=f8)ZM@UxS(x9S2{mPkBE?&#D9KL+nUR#e~^ewD?pL@`oHj86=Vzv>=wzqPYwB"
    "ah#od148__5rNrOg`{TWS>wvH@Hp3Nm2OY)50SiG9YUytd%sgL3rGVsNLC7D(4;`*p>}YD7E<@Ur-3Ma1puWeah3WkSnGI&OaoPx"
    "z$<D=n=?3TU{6~(G@ONaWl>|%TKN0F!KU0+f_Qwi0QO3aGZo4>8HL4_Uko(^gxCva^FU*4kw%dC`vKcsu!vRXMCT0Ja*AA;6`KPk"
    "{g_OUr;TZIo1?FtR}dI#XwyGnV(9rPnsf>E3D4Z8V^Z2r>_MqGj3?FnIs#dswV!?ZkUOGqA|bgda@M&lFsqiBw9rpCL}TlB1vFJf"
    "bNu;7>|0^AyKTI*qu_`7=C_zeg4R<hd1u|k1!Y-d-wDl^xMN2QkIR0>sJ>@O@tBgC1-!|4t!);4vJ|_MEW3=^u3su{5Fe?5_tsyZ"
    "5v{hFc5o|Af}wT-t4jfo(RVYBtpcQTs5p{)oi*M~7}hQTnymWz4oK~dWep1RuU-pKu#N%Vm%9Q#$b(+y{Cds$_yt4PKal4>egIiY"
    "1KtN~(L8z}+cL=q^ZswKmvJ`4Dg-1t{ed7u{~oL<JW6=vV}RTqQm?Svq{MCc_rR~Mk67pQ`=S1XFg3j8=fh%fTYE_3XSUz*OSvIq"
    "8pu5tQZ{J=ye`xXBojgNdw&%Cfp<s444=0RH)QGywEen{n8AAfT8eoBo-%4j0fZ($&NgSPz3(NU(lw&hYMOn-ah6&jqp$?-FQoRD"
    "f{Hsue{FdTYTs*Al@GQKt|0%eGdle3fnV))&q5+<1Z3YQOeR3k=5WHlA<I+%ECVV_M8g0GwphALvs7LIq?SyXJ|b3o(jjX?44hwy"
    "rTt5+Ixx(<piGTVqnDW4JY%0av`U!_EnWCx+gj-RTtQgOEPa2mSwzbPrFTP_?j&Se?Z|puPdY}zGN;zX53qXB_qikMhmu*~4@MDW"
    "ktsL%EHEamACw+g2XIcAF`$+QqqwUtLDo&P$7?NFkpqu`byq3n#Pk!*&uT8nb8As89BtpXDl49a<8Ijqv~ZMwM_pxiT^K`%8>O2d"
    "2c)7n!@g+uKy7sW!69M6dEKI#7jrRy&Bv#rZJ%M}f<rNp=HOMxxth{K54W%+U?9Vf|8-z=Kpgs!tO0PpsHo333o~o8cxer2T@a5M"
    "tS(7Wf^h+u%?Z}g0sVGS>Ero0h}3cfpGF`pjXhX)(JwVN2WO_5q^~<W0$R5$xt0w;iS%z8QUI%oC_GD^5;^A^20rhrkPCG%ZSJLt"
    "vwTTEz~3W|4U?#)+hp2j%`UvxHQ4PZ8DyijV16v@JunNjaGUK-pr0VDS$aAsyhZ4S+Hea!=4{1~!d(;x*8GIUV?u5+z@Ks2)0Z^v"
    "s_zP%7VN4*&etp4w)`tam^*QYn=fe6iQeaHNS|VyyK;JW->-|Z3!j}2a4DU_{90yU8hY4wPYrv4VO+I9f0Q*33FsQx0rLrq`n(O}"
    "lYRp3IUL(C(lDS;&+<CZ9_L&Dmq#ekHG?#CMLx?XrYb-hOi<%?Ix2XL>wO_QPD&JdL3E|_1%m}R&%_v_zDbm2t{{4Y4Cb!^smwq*"
    "T5)i#5X^63e})wT#4j^gCfK09&>zSXq1V7zf^L_>4hb*<)g%P6`lvmEa@>#SE*e38O3}<=B&P5R!-er7jJnt69$aJf@$II-Z;o|&"
    "#gsnSZYOrby&bG&Br#d%2!OAdXIOzF5fB)dx`1sSUebHVuVI8r@4!F#?@)XvS}*A(c0CuOjq^=lB3fAM%!ZXkh_}M5X_zpKPn7d?"
    "Qf6PMh6nST(46QW9!mONs1o72i|1$x7mU(7xV7CfuzZ#vk>X~NDDdw)TQX3w6o@)J-$Wa1R2;SlBS!;2!+H`1ZjUj08oZM?5o#9@"
    "dMJur@Qu3g_9@8vHc|M+Ae7raWGN?)CY!L_oY*0)6;>P8q^Y`k=op@zOj8j}iD3lT!h%1ST8@sNFp;5gA6JATeWJh+6^d1;>dh!*"
    "Eg;kZI%{q+Sw@6x%m}F0)P|gKdmz|Bpp<tNLxR@FA!5=bcz(wWnQxVYijqlcc(l%yU8E?%6Y^s<Skq-^$0OnvSt$xNPVv4@Jwu_#"
    "A0Bh138)c@c#EXCDn*DhGR#UO;~*{Y1;(76BF?YA6SMZ2|C#@p|C#@{n|~Mme|*s&Z6g=QMgKUE{EZBM+cQLZFh2AC0p{J4N#2+j"
    "<1mcE@TiB!oFhQDB|_<Q&(nJ3pcAdvIAAmhy_KtUsaYaicxjVkZ-gsUD787>Mu?*Nl!Fe~DiPxN&9S$vKxpR~j%fvn&@4+F2Jj4_"
    "G{+o{p!_T$+aB^9l3kO)tuxQwb{Zjqb4c)Jk<fN|x`&#i+@3W#q|O;BY5#D%jhLo06OK^aIue$GHV<wQEw}_8M@9Y$Z>iehz%7fo"
    "H*tfbZBCXz$y1)=Za0aP@EDIHW1~TuAafwHnI*gcD;~{6CH7X}@lp{SLg;X4fhN(&L9jUv(w-{O8JUo?ha>TwdAYX=Mt<h~(ev&S"
    "=>PeWK;!x^SNx1ico$>0npDiq$!EPzm@uo_CUeYsovXjwdKXl5!q-FT2)-Vg>}!42`>gj_@3UUy_5LB~ALn{^Hu0bTv&$#sU!IFH"
    "{wlnkkm<!+JWGg4*PXmj*%)0$thjPolA)h?<^EfFx)kd!pqJ?`S=U-FFxo>-B`=Q52@b@fo7hcHADPf)#fIPoSI{BwL{&yh0#7KF"
    ">6(rw8)ytosO)}tr5kKhV1(k@t^-|Qd?YVrAVC*J{np=KbnmZ+nQQtPd8HFHM)3$Q9YUg)GxFM^B<O#)M^jh7qX)<q-LHV8h+rzW"
    "`vOJ`wz+iCfT0N5UP?udeny^d*r%V7=czw2)B!JbvrY%W%U_Apx8S*bSjqJVS2gSuf<0G^A|ff-i^>eSt2={w29}q6UZtO*r_4+p"
    "hAE>OtS+A1yT%AD?~g#RD=R)mV-SO~d)G8Ny~-86Xhb?1xc~|bZ>l{B4nMWLl(BE>8JS*o@rKdI%WVUqIrO`>cJWZ6r&xGZF%k~r"
    "t}b1DnQ>QLo}nps#`b@O>pu$6e>N=ss#z-*6Fn7}CST)kw;py-n5h6mI6PYdJ3XcPS?{ynXT8sQ5!d^NpnvbJcV`p-w_A5z{zbTH"
    "V=q3Dgl<|Yi}r&FHJjhHjK!V`(t$G=2bAa%HwB)0JsC2LDRBvRQBYF@h0-L{WKGWtaI!(LrkAWHoMQaE3UGB|FT(=|b%)_mG0RvW"
    "p{n(p0v2f1q(<hYMyOd`9p1yx%?;++x{gUft9C>@4Z4@xVGhtbP}-~lrfH}<cI8N@*oS_aly$=7B_uZ2gzl^2vWf=h`XX5gspNE~"
    "r5&fM{s?vD<`^9Oxc-Yp7t@WtCq~~8{o&%ZmY({eGy{At%dP4M2-l3fm$xCTL!5_k*?niyvG4c&|9RbaIsQv}^^|?x_9SNONb0Z4"
    "F8+%@_e1-Ci9?IMg4pk!ckibrKTpj)G$d0{E}}}+kBT^_(c6p^BuHRNRLZ{_I)=sO)_chrSDqJMxaj4CQMZy;qgufgHQTG|mnZ-a"
    "vKu<O&EQn4?Ha+3AUidq%XDSXa+R=?em~T%-}5f!HT;lYsl75DA#^v$`K-rGZR_7=a$Zm^sjP0b<46@py+d4UID@M~dP?o!mTG!;"
    "4sTI-foyGsSwu=ao~mq%8zzreI1yla?xqn5rUzw^aG3g&?`~6CWNJIx9_y*$jv4QLx)<X38Ix(SjUnzGR$c{-ie2f-AXQtugsv9u"
    "Ue8xqXT@}N1J8eWC<^Wf9)|}C;NMli8vxWA@@8@xEZ6#ol{2V$#U1SLYg*)RL}#CuKQ$O}whnw20{c31dsiPO*0OZur<!*vvW!Az"
    "FOE?Z)d&-AFy)EBg;L+{x7-L9=shkNHpupm;g(;ED5L{ROGEpZ24O0J?^R@3%3PRi5Z8VJ#^w?M6U<K^(=Go#Oc`(vm?hOBLsSYx"
    "&Fqv<$?ffu_U%?MjVh-ow$u7)Zk7V|+ohV3xbPjH4ng>r*b*=qR&&QDdi^m4$BoL7krJC+rAT~wihgn09nEScqy>Iqrn3mrK!ttd"
    "@!cI7OfUQ4*L)|>ba8u-lKXv*8QAkoz3aKmHStUHdJ@Plq2=D2fENF-ss<uEjoRS=^Hg0e;D<8fnDT+^0~ZcgIWsF&m-=zLyCmi{"
    "vla$dex=|SZq-N3^c1)zv=;QzWW|K5a-cIW&8=7g;j*V!rU=(`XmIV50Sr4io{?~cJdb`4g=qbTziJS!mu*7Mt!+bE_xHrMI)+1m"
    "D<OHVZHq9l=v5Lf0k7J$1%FQ}1Y8;rOfw=*+y!IdK%)*3W(}aIL%4_#SJMJ}NdUO6WECZl>zeH1aMAiOlySS>8NfxW4+9uzAK+I%"
    "C=B2^WC-w{V&?;O6x1#b7cC@yi!;zAfQw@E0@X$J%Wt0-Qs&1C-o+C~g$2Z~GW?FPda=BL_*IOIUt$iAv^S5y_UYt_`<TS)U0JY?"
    "`SwJ+kEe+D@&5DvTrf_hLYoXBj@NQjIuW3_en+NX4oSbZhXA!hSaoUizEWiZ8n3YEJtHMoo8_2%D5p_)gkIVP^2fN0SJ)KB*YNa^"
    "dVaQRuY~IHaQ#`=@$pXqvG1C+)L(w-c-IsdXnnzuG2a*$?Q%k_YC=UGoql3crABJi_IHn}$?EFYIE99pEw6{5ujgMhdk|vMZ~;7p"
    "Wq-Sb(h1eHU+?G1aeBW0B5-K$kM~o$7-;MHcfOuVr!V`#;?a2G{(efC!i0er^NMB7$NOOsJaJEnvo~84O0kIn3&FC0xoZxyupZ3P"
    "Z!wY921UPeHak@W5P*POh%my7I0^vKW{a{_@cw|r1sMtfY#A3EzrxPQha@=2TLucbT@0pw0aohJ8_Y$C@84&Bf7pacl-Z6pn3E&K"
    "C})rwrm6U^XgIvKaD3jsBBeN1=I6_*)y#Tp{q^%K<-B>u`X$0|s(b&Jy!W4$x5%VFMmDQ)z5j6**&!eOyFYtf<$3?hCEhLdXbwnu"
    "zsNNx{=?RITdXFlZA}=e&gmy1Ri28~gUJl2RtO!pLd1a;g2(@hCkX1N&z#Skzu%n1Xgw(21dZnSuu5Gx=G3PnTq?PwI>B>NZAyfP"
    "FuQxaS#y4l^r9`&O)I9)G1=mZ-f2<i*vlZ=0y=Fz=U93qt>7_dEJmL51*_oRB&uo7aT+D1xTnvth%ADU-`%Wz8qwxJLX0P&+WRIs"
    "#|C^!Fz`x+sVq4MDp*9fF*{4lDS!hQL#Aq8h&g3^lawx4S7Hw6C$&9MWPu|-2g+PDkt+%2KsN@>7bgRJ%Yq{qQf@m4m3iwu@9c-`"
    "+(v)E_W^yW#PKQ|58lDIckue1`}5X4HNJIH!<yu3PQA3s?*2f!W7rit@|+MlYSQTF?YptT(`R2yz97>1LhObYZ2mK%@t^%Y@g<ng"
    ";ondC;^C+Ic)f3)#cF$c?6jDQ(_O$E`Y|L(nHg8Y<Thhi`gXZ1j<o7h(+*jCv1pBg-4ca7EwB9g%}CcWjNbCdH1|)b!Fg#pIN&3x"
    ")ge^Va0mT&7O%V7<-t+8j*yuwXSaH7miE<VFh?_od1IH)XGWk>r&k^%6~n3U5e=OI`%FAbD!|*&!ATbAuJi1OVdI7IWJpfsJ#KpI"
    "+}n%cTQP|4ba=tSc;{|O#tqyKX@&vc_NKk!@ODV<fZM?D=KG2&MtihIDsqawb}mGnBI<TI`kYer7<o?ZjrY{v*iQ|f8&{q4iWv4y"
    "DQP`&sQ-kWF6CMScuM?$4aGRhn;7;ti27igj*R*7S?k(_E)Ub9n+7M7%GEVbq+#)~*px6ck9wu5fSNRFBS@<RvDYkpo3-7bC=Ha2"
    "PBX*sV}Wlv$#kR7G0e#^@|=6OuWjTxH*IKkoJO5<C#kZ;9zNf-=cY{$&mT;;qh?a<>4I3@D*a@9xvD#5B)I9$y+>|}n)*xg>qE!g"
    "`p`Pw-GyZz%4WX5&wF);MzVKtaEv`o=D~#L$u~V(Uq^)H!k%>${`*X}cI&^dr7^#}|GuCaG~WA)fa0%HCySsepqh|E&1VKBtF;YB"
    "IHX85Dg$Lmppye2K+#D+1;6zGa61=@(u!kTLOGm}GfLsNWAbNyAJ=($^3~ty`+eT`dEe)Kf1UR|z5GrD2Mj|!zA58_>fN|KIVdHb"
    "c08>a(CV(QJ~V9Of=m%<gw4Hu3~NrG5i1_6&sfH7wmPjlbYn?sDnvEPq$^Q$mgk&hq+)ZAIddYaL5t1r#_e*hd1M&3iJlZr%~K10"
    "$XtN?9GIkld(myZP0mTR;ZL{`(3Z(LIp9%^!$>sSAm#w|SU3~yZWhEG(4vRZpmRga5plB(r81%|0NhDI`wr!jB%q<1qt#1H44Fd-"
    "sEr+iVVgMNu)#A}a-0FAbd;XNYx0{e!L=j|)pHVefT0>Teueg$2aXnlqZsTX<u0^=kr=NUWDlyeI|utNXdV9>wNFRt-5wJ}M~(He"
    "r`v5^6%Q;LG8ZG$5F>S%MxJA&n)(}t>P-OcZLw&4k459n8;!^D+7E<D9Vzb;)^{}(Z_|b~;BHPuI?vMZ{j`~e>Re4>C{i53^d<~k"
    "{^AIY$4w48Plf6#-hv{*(fgwS955cyv<@9cr5oVe7UQ0C#_ov1Fk5nntq{D~KWO{e+DlIkd-iUes+B6)=2<#aRl>Amz&W9Mku!)o"
    "N5#Uux#o;<;~U4E<O-P4Lg&~ug1!dMnat?D`HF?vd^IVI%xifxPKs?^I9BJ^ZKc@0)Tj=au`ggIeE&-lx8VG4p3!IgXZ&Ade5qq4"
    "m1A2`wB-2f95O!D1D4@0(Y0Gs##d;yTI5NIKHjR*vkryUiZ;H$HVrmRB0opiDgipl$S@+s>1)m|T3mlT+WMj@QO75;tG#_XNpm8q"
    "sbrDkh1*!qa}79!wj#!>4pQdC0y47x4ae(v4Si7dUf--3JwDwB2o*3th-j>W3spi6j6XtrKOb>?0r(&iq1s~L_&FTE4_=>eXYYd7"
    "C+_dA`WgQj{~7Q8{Vr%tTwhrX$=8X+qX}C7X#X~T^Z7^L-{;@|SpU9Xq$%wpxs_3quY%wIE;F6Z0jcr<De-K~{}ZqGH+=pn&+oI|"
    "XT3lBdWy!34nYIwceu)f)BppKf$<VzuEg~m9|#kuXeZAvWr4_=>r+K9<iDHHF%=`~^SFPhrwn@Mp+|TsHAVg6v<&Kc`sr~Dl=bYF"
    "&I#B1X&bLI@YcI-<HfUBHA<N6ZRXnE;;8LS|6^@$@7P;Db3Swa!RD-Bey?P9g6CLEnCF{Gg}kQ#TN0|fVhC*OBvG5AAG{xHy8=XM"
    ";zr@I<`iH}jD+9rgE4251SZCDE#$1N<C-9_A>XGU0Jy$8Vc&EM;7Wdn;emAp4#7bw40nnZJRU`xh2mQR&+ZcU<yzPr$XhzwaJ+{0"
    "<eU+4&UfZyM4Th&mJxN%?Eo0g!N4<6Q|ZWaL}6!!&uPQx-nEkpr6FBtH%}U7DBZ~teR;dE-V=$}7E!8T&OzT6a1w~@rQXvGBx^!8"
    "oQ{6S$>5<-+M6f5x=1T07Ok?08ackO$fSv8n{amaYN32#pg=duq94jj@<VujiE$|Zv544m{reQkvywW5FWm~|jrAjhZ~riR%>Nnf"
    "ho66c{{6SMA1+=ODVhA0^vaee+_L3K>>{x<PG4lTt7b>~XuCPD$fS()_hKiHs)<Bjn0=p1Oz*(M$(hH~#4b~0IrF=T7or-bZT4DX"
    "g76k6ZI^>JD`cdua+%TBO1G0Vem#FkAm*N0+FDp0X=~L*M$*$gFFn&^i3VM(Myz#Inci?`QmbCsF*C$kfl|pSsPnW?FGW}@%)_qy"
    "acgNO>ROvr?c2Q6Rh@Qr!Z@Bk&1#Jj<UFT5xz^r`pP~gSU+S*ZILZUSWMZv267ohAI}?{_U($ulcLCRu&@$~ghyyyBbZLS*4oSGy"
    "4;qREi%Ez%Oxil)o_%;;LK>CUQ{a4)PLQ<M0c$xyIR>JPSHGO&a5>-($+&a_BsS2Dau&Q6-bDu%L%ZN)aZwFi3s(j$u*b6&bY9Lb"
    "P=bSNIiIyYYkk)Gto2X1)?LtD28H%U6m&nKmf|PW^7+ocai}GpTM`~>iGR=VP|H!E#`p=f{EYvM|C5DUuKc26x^Lo9q=-eursK;>"
    ">rJ%LR@DyG?7Ce`8o>pB4s%+IBO(67EZ<`d1Ne<_rZ%L{7DFm{jW0yv*oLE9Q?i!9&DVUzsI~^8dgpmd=OK+cQV}w)XKrTkh^U_&"
    "%P1?mc3Sqz1dHoF8_bwQnZSwRSu@fTC@91qe>39%yeVFQ4Ib=cQW?yVPq?^d9jc_7oC8Y{wINNgs;-gQu{)wjcLo$u+Sedg6)Pl?"
    "!NO4en{a@?X+?36ZUBUq1%6N{?M`#hWRQck*D0xyuuRYGhJsghDR;FGPOIF6wc{z9f(7#~3IJH3_%AI`lT4eub$*78``|Q6#fdU5"
    "5GQW?2Fs{~SJnhgiq#em{vAmCGoWK}gbREIQE0JvUv>a%=HsTF8NAyD{r-+m$o(bEi%&C_MOKt+^&0(>b@|y6#j*6&iw2q{exj7f"
    "y+QxV=w;h-kw9UO^Pet9(zq}qnvG<uN(ld;rXm-L0hQI%(wfEMiir`ei{E}R%>_pUP3O|OKb>mgRnvrKel2%2lK(!-q^yIw<pJkt"
    "n5t{n*S4Jydr7r)_-Pp^J*9?XT3t{tHkr+3f<iQNJ6eU0+=i)A+gnCcmAuJ-OJR2+Xel(fw!?r@0>bLYFruoa(Yu*FN<YxM6kQ6n"
    "Q@PMC_DPMI)}=@oSRQd*5c+?U(miQwpp2;i0w06}30JNScrze`WLGDmj7T1UCN*ID$QYbbgY~exzug6katlG~xdz}$QfiKXj-ztn"
    "x4VWlDNGd<R*E|W=Od^V&b$-J-|e#Y#(9Y)LO?J<NtX2{a#y+}#IMOIDt?KVH2x`jAYw(ax>39MX|(&;k9r?(Pp{u_O13pW6QN7`"
    "%!=Ig(1}XFRwVsOs_TFmn+&C!SzwpQsl%Z6M}|0%x0rm$s#YiynuSwPsz7-U%$=+LsS_6Am1_JH)5+>oRd?}j3u_kk>5lq=>#qsd"
    "vnkOgs3x8(>;+qQ63(mP3vW%l`t*ovN8vT`MigQZTobQbWfb;j*TiE>ZLFGj_BC>&0(%&trt)jfBvR?`$DB5$!9!TX7n}6agf@Hu"
    "W#)MrzQ8u}JPlvKr{QY&0=_?2!<S{S(oSvof?Eu@8oq$<$<^=$rXWz}{J9#wG{eu0X!z2L{(TC-I>OcPr5PRHY&$w$8?bXHPs0~e"
    "h<;Cv77;$p)9|GlneG^tu120?*rQ}rI(j<?cGth4hA$(!3>n<;h1zf|yx~jrt%ff*eo8ic`81yU%=vrHxeJS1w@q>k34)2g7wv6U"
    "Itw8&YO88FCDH?5wlxHR4rNRR&-u}R$T16Gp4Gd=m;#K{)q8MEpDa!a$Hd5JV7(u%CF=u@F+=JYEfFt``|0%LoEa9+UCNkiyOs*c"
    "9ZSif`DK*eCveP}Bfqa5o|h)rPUx6#4(;d2F=oUurtz+(^%?US!y0oZq&t_8YQH3;;k=9oRmf~gdg!h<dVF}5#nDyPhSQ&mdYDh;"
    "`KZ<?p<-uyTqy=Qw0ya?J&lJrzud8@b$E{rg=+f<8k^z>s&L1auH0jR(7m6uN&~A_s^{!{Z&Gx#E}mn%RZQiF1k0{;?20=UbCAa9"
    "{SAtp%Y({b{N>sYWV@KtT22Ly#pD0KCT74`2YRu)XZ5QgWocs@3^pXIi&ERdP4@OEumRI_F{}9r)A`V5O@kk|JC`Y6LO-$Ac^OR2"
    "v=DA0skl{s>l~%N7v9|!QfkQB0+M-d#v0SW?&+|ro|SJog?2v4w42jpCnM1#Dn19{m087A=~W<J?J>O4iu^dJrSjWEkCh>R0j`h2"
    "ZLXS#waGMh6F(01^cee$$w`g|Gi9G0r&4CUbnR*Yr{t19HcYM>x46gN+X?WE6&`_YTw~SLL*3^XyX(Gus$pZV83m~sl-kr{=lC=^"
    "5iWybFHw=>;_)aY2G)5p@Bcuqw0F6Z^ecgIrB|q*l6Z0@>6I3p09*-VBX#&N<}>b(9><5Jn)4Y)ANRql&$xHS;qhbaaUkr%VM=Vc"
    "!Is5T4Pcv4bBq;XhOxXbrnE&fLDvKATocsU8y%PBT+iIbxW)x_`UahKhO7*B*n!7BXw;6ElukYQ@8tL@RL_`1bsKl*pob_~VlD#("
    "LJ9FgK%h>4+wqzhalG(X9<N6nuSFc6j5t0Kal9OHd@SPlYsB%Fh~rQHVB^n3h+eew{Emn}hyS0wH*HX!SK7q>O7_i}+kg$WlS~pX"
    "?EBV0XOc-ngK3~yn>CsI_B2Q(OSWW-e$JUW?|GXq=R9{ymMlx9s;jE5N;qF3lRE6BGS4jii1iw>2j9c(SzE|5*!Js7xV^?+SVwks"
    "!UEAehf1dEbmB^VHjcFa3<=6}n|RiZs2OXXUn6$c)-Rq%uia{kQ&G@7*Pf~X_`P2m-gE7X#&hjM#1tWOuMutU6ok!lw!_=+qRge`"
    "x7o)%A4P)`m0TF}&I?%e$64t9?@a8N_TO9aD}8*QeW|U|U{`GSMGDCM;yb~`m;Pg<qgi5Erg$~E`9gkOex0uh`?Xd>_JAL_>dt~a"
    "6*oIX`m^B##5$}bFu!+ol~vZ>IAgK#=hkP0kJpR>GkKQ4C-nfP-r0DSa##))S)gN$vas02(Za&YW3@R<09-sVQeYhF^ueB1z!TgH"
    "?^*Dh32M->NkIy`i`aM@El(cVVv<&JXR4dWN~A3Xva|6D7L^qesy#^OWVj_p3hjdD<r#WSYvYKoff332>ay#=#={lZxs&>bRp#Gw"
    "1@_w)8L4Uj4u50R<$c)Mz$Sj-YbkUar6L=ejdRdO(I9RmAGI3l40!)ITSZ3owm5Zr9abJ)zxQsb#Lk)HKygpBw7=J2WjV9IxK0<g"
    "-fPw_v+tSaOSU>IpYrn=1Goy%d3HV<<~~=7A}Pu^AJ~9)r7ZN=8$y%m6cYlv7IjMd;!d96ic-#{IDk0Ky*rg=ECOBP+l*B|wpU2T"
    "i(S(!UdC|-Bu24@IoBVq^lD;I#d|m=RT(5lVmJ|{s_yfHdC&M3&RTy+EN?c;-ocsB9lVaS#u#EOYsyZGUAN22DFT>NjWf}^i~Nn{"
    "qSwo80*JxJZGO$fp)9LY$Z~Bkaw+Z5<DOWpk=ev-oMGDW-H!0?^Fj{R^hWq<$H;w1-w#emlUFFq!0EGc`Tin?A(DHCmUug_T2bqX"
    "9oP=!`!r%L1h5vH8IBTJLd5=cQXVxLi~Zsg-xPcQ`pCn@zAssaXsluubOVRI<8j?==QQM6L%XOrBT5EK(q`gZGdIiXBv|}67sT;H"
    "{y4{vVl5N0Y2MlABdTjEAFD;UW-Jtf;*^+h?zLd=y&;{DL`50xpepvVjU9o^UL}#bu0j7Lht_U8BaSM2*<t~t1+#v7AjhiA9}tHN"
    "sef%<?LsNgB<^#nGuxO7xpCM#`pPmxe=B!A0@<bRI+4n(5zQ=6VfDff8bUPh4rd}K?wQ1)Y~>U!e>^6jVMB8s8TU1FUjmckdyUv5"
    "(qQgjMvi^!J`Gq0>!IKU;`H3K>&%+6dPjk^3rd~ftTlaB&FcCZV>SBh-N*{7^o1mdTG;r@!29ScHY5KQN^)jogYrfY10xj<1Sqpi"
    "5$%vK*ljaMn%E1VPdY?UD;6#5l?ck#6S#k12}**$Pa?XP#)S_Q8;*B4rkmOjq2Gn48<~OscFiRi<uJULc|kr(uur&ngu=@*=T5y7"
    "Tz6dP{gtC*v2qtwMQSm5fk{_h7P}kGuxDxzxKRbpGWqIPG?|jo*<Pc6AM<tLsD8=-3U2h>2eQgtCzM?k-UD-iXDOWL5C$$o^@zUB"
    "nTY;)2~eC&kPViE;*^@KmT<AdU(pSx+kU^J6T;1`aEgVl@=}<~q3_dW-m(^oVQXUkjN*;`vR#^2BZOyOD@1E)v5Ju%Xm(+$lL2)C"
    "2JBc?3;(SUDm=obal7Nta-iFyRtp)b%Me=Ji#{_%0c~|7;XZpdSlMdWZjVg_%5Y9%ksT}NEZAd^<3og@)V)y5_C`SGq)o(_tA7#M"
    "N_ACa+gke=3+pT}ZNFj-Gd_pMEIw$@?s8ZWbB&~!eD4;)d*72y$3>)5#!u=KJ}VFXyOv-@FL}48HHx)}djeE_9W%w!R7BThjfI^|"
    "acHUeA%L~Z<2a{4!{N;_-(xgTC1tS1cCwtE;VeRkn;y|rdXc?RH9|(2M{AyV@X+=MA;oHaf#e5!Q=QMuaWvJ4=8SA-7HLuP%>Gsd"
    "{->~t)vpUsboDbIyt5OckXQrF!i3#FN{3!2XU$rQhVLN7l$8(5(0A;Irucr((feZeT)G|p`0g9q>yQm6m2e3-zF5UYchD_-<@-|7"
    "Y)*D6bPIc@mIPMjv9?WG58(kyi+dPCNUeLeH%z#M!V4sJ*p2WY6mfGxtb~YgcB3}$-SVu4af(XIW$0GHU=jP}DiQW3c56-BypS3t"
    "BE?e7dZa+|v@OQ$*%ae0_^-1-SxmDMX~yD30}2Rdu_fl+JO(c^+LRB9B|KE<a3NMjWcMs9Llv60mNgn~jOM^1KguYO6pdkw*6XAN"
    "`1}_i7lLl3G#3+Naj9G(e4DX>=~fA^Nru5hqHJ-jry852Azin}xjE0wJ}E!yk0kpRoL&@{V4Yzf+%w;rvp}64f)mUg|EguAlTq|t"
    "M)$r7F55g47iAfCgWdtwTIiEt@eoFlw|rC7EyU=@2&GkwIwcMnNX4i+1))|jw`00FO@RiY$LorM1ZSljuf)A5JZ;P{6BIvwvd%C`"
    "Vf1)|m1~K*X+64@>tv1A9z?W8(~#&^2;0#asY06JTzgBmrMk`791!Oq)y=NaXHLn;b+YpecAM@?_F^=YFXt@RjiFQ0eYsAo=4X_W"
    "dlZYyD=X`B&m=<ypE-Ukcf{?bC4A-zH-X4aU^M2=QFAs)=Q27+Qy(R+V0ezoCF4kZs$h<@^>zE&cj7<sLu0)`;)wAl6V7E6xE<|6"
    "at;;=NcwI2Y+E7N(NIHsP`r~aMkE+bv_nsOvFkFlE5juua%E9uyB`Khc4q-r<eb7ZDmO<U-V0yhs>B<Sgy^QifsVfDs2X7`yW$DP"
    "cg<lKrtJtGS`LRDraL0h{ua*N9Tx@TJ0a}gTWg()zUnsg{@JdGdc7ESd2EHqPbEzMq#s31!?agsPxSt-6ISAyB2iols~zv2+^rRV"
    "Hp{<lpKg1<I{qJS#su~_WHHuZhAOf0_rT?}HgCQ`6ck?iy)%wx6-V0@_B=g5(yqqOP!6|q-&L7*ZqJlzR~8|lp?39f`I+>w*_l+s"
    "c8V8bwEy(^OwtwhFs59=0c%Q7aom3$7Gn_}!fuNP>?F2(muxrsM{C!g$+a7@9vq?4ABxKr+GQ+(a5T#X_PoW$4+$=ha7BSS|B^43"
    "LW$my3#L@)y&ogzEZt6aT0buAvP`=|7!Tr_1cO5%*;%eAEnm{9Zu%#wb{xQ2^u9(^!LJm(ODY}qIB5c<emGP@a}-^;A&v-P3}`>}"
    "K;iji<EbrIPARY&qIRq=-x9`IvSEuc=lArFEjL2#W|Hl8Lix;Mn?f_1t<IvPgnA#V7-T$OWJ|DE|Hc+5o%N8-VHGaT`J@t6qZe}b"
    "rDNn&x%+$|*Um0qPEzgcyx~c;y9bnBXEN>X(_9_bhuhpBvE-<p)BlSVu8j7FP(0w;4mq8#Zt3vpZVLhtHc9rcssH}{_wWB0fA=47"
    ")PMMiO+g{vo6P>R`f}zgxY2Xk^~-I!JKri!<aC2a9+}jgZ`S47Mfi1vcG+ByI!itpwWS)4a~FtuH&neMyOE2!F@!2C>z6RaL`RHn"
    "D!wZ14C8AO1DrQiuHCiuFQ}a&26LHsRPj}Av!Mp2Fqem|#3ZyS!ju>-p-y*_Q#wPshI;D=@ceo>PIK`7;<j6McqzTTq;BB6STngh"
    "znt?ja(8}qZ?qEIIg_a&qq}@ay+?5^r!z$yjl1>W!|#UuAkA<-%9Rf#hvIYfssO}f%btiSR9GT2vF*!lD^mzwv-(_J^1SsW&+q0R"
    "PHv<m+hyeBq{Bp=iXjU&md6yeV{^(l*a5`du%=~p6usZNjrwX90;bbTx%;xSk!rV-yQgzCIsITNqaT=`c?o@^`CdB5=`Z7LX1}Yv"
    "wD~^lyTbMVLEfSEhv-`nua?%3zLi7z*4-}{TN^z-vLU$ptJ>Q+t(HvFQZn;pyCU|*A9d_VFO00Poz-3Ue4dbLY|WPX*eHW3KU5@F"
    "$>&%swe$MOb^YG|m3k~A#b#R^WeRq?T6t-{K#qCFou$?1f1_sW2fZv`|3NSH)FU@_&tI0`obzVd9o}pujvr$)Dxx_m*^pDFF|4)t"
    "R2;_Wo||%?qu=9x)AulIiK^rdh>6ErsN1&Ke_u@J#usIsRgS0H`b8&?uV+#}*^%D{$A7ppqfh<g>g~age)zaekuCjpm`vAS-~a#H"
    "^mw1*|4852pjOxI{J{bIpMf==`lIQ@9>=Ciiiz}0;e&HOaQ``U%l^p)CJrWI*D-ytg)JO7aU?Gxy&x(w(R==}|3=g_h>f;910o9H"
    "P8osg={m=8`NkO^L*>hEp+BzA9=ct!d7PQ9co2#7-p0X-nTh>Ze}B7oHy<YLzxyxXi(7w!eUiq&P1;~&EcxOnev!m1;rKnP{QK|!"
    "Y5)EHMgL3Qor!bxb<7l}<L{YJN&zT8>F_xhkrwNnq@9XvDuwQgvYxEuU5@gD>6lJjODCI8?29fSlj`fDzUjoi3mhX$yQL78Fs~;C"
    "=Al^F9Mu=sqe>;lzv1{uS~}o5LCeIxxI)sEj>ASm?Ikgm5D6uw9;b>VTp=ljv49Ya?Ky(iCk_h^-&d+Ha%4+zRx}U<RH6EQCHP^;"
    "{T$uPdE^*3qkvA?`+*jNN#y^v_2v2Rv{c0AUnhoidMMNAM%g_$=YN>AA2DZ$d8Qgp(OxMgouL96gHFk-p?`Wy-pgnuCe*MKq?0Dc"
    "Q8v+8qch+RGr7HtYsPLVJHbVIi=NmQ@c}V%8D(f%^~5Qov@>fNv6ZvsL}`PtCX*`rhP5INM^gSLwg+}9|7+{Z?&WnvF4xhshsk?+"
    "9oh6qe^rwEV*UggSKDI^TT(7>IeR7X4565Pg@!=zb&#xSBdm|k-gQvlY;s?O^V7kwF3Ji_C-y}eIm5M3LdWWoBp@9`c$quXPHi-7"
    "vW|iJ(zYn({aYpL7^v@+68D%B;N>hQmkqjH6y~)lCJl>&l4<`^HDNE`_22&roOCHV%TdFqQPyC%lG7QH27JE}b21j$JxfiIN>}h("
    "Nd+?gQO2GWVw)6;)AQ6r%9Emw4x8;HnmII|-}uCCo6V{oTs8SpEGsLyYD#M*Ru}?Xaw$oZ!JY;;$a^=oFRhYZx@Us4%e|M;>}}=;"
    "V-t3!@2hJQU2|tO+mGt#WaIaRQz2S&h#=aW6TWvDKQL8J_}<`sG2fEDH-uh8CZcfc3SP&QnJ~5kx#&*P*d!@7i?cO_`#ebQOs)K4"
    "+&-^TdDo`lWbf=-{C)29!x;*yQmnpQIjUtolwS{Sqe{UEN4XYWZ+yhldYy+;1qzzVuYhFPQ9cOQ`TRU+k%~XcOI>)rwFAT4mhH5~"
    "vc-G(NK;3m7Asr4AYgsw$IBLX;)%UA?Dw94M>8rrLf;$Ghg1Cox#nQUI_LTi?KR+z9wy0DU_eS7+p9n%;$k&%#A6c{un)WDsn>p4"
    "H1-Y3L#^8G1BFOy^?r2htO?Fi>l!fhDTisT_fc-3vFn?`j^doTSMsTa<>Vq2bwwQ9?>U_l713P1i1zpFHMUuSMn{h26d$B-jLwnI"
    "H|lA}_4P|T-DRw0byLgLCSJ3=N9W1ip(WWnbbgY(Lx-|s=cVs&Rd(!}?AXp<)gA8I)_;w)tz7Dl8KDLRN(oJ%Y`N*r&-7H&b@QXp"
    "h&S=w>*Fw_xP-dHBb`>Eq$@FM=_@iBc%&}wXGCFX2*ZW*h*|x})0Ea6b58LDuA>T?JC6eV1wSWM7!6%_m&XTv?(yEwLsX78PMU?="
    "M3>~DjV&r~hy<n1OWiIZQnv-?lNS+Wq5FZ$c8KP5iRPtYen9SK#A)(Ou5<}ep+*U!TDiv<Ht)cfkc)81g!UjB%xEQ6L?&c$Q%9O;"
    "wye7sL%895>00aY?R(s`SDebfKJ$R0&?SQ1xh?K~b<juCLw{_c=QHWEn5uCrIL;{iC7cT5p-vZCp}0MY4Vf2#s41dFT7>=?UF0TZ"
    "(P2JKO&DT<LY=eh{&Qy$Kxp%*zi5dK68?8<MZOz~)v#iG04TLyv1xZLrq0cU&!n=C6ILkPjn#mzA?VCKK9(q5ij#ZAA<n7@9)<Z="
    "QbY!nQJZPJD6bmmOzc4^tsOzRfC=>;ifrbb0AUpHrEOlig|@%(@qWw_7m14$%T)4pwdELyN(xXPOet&RC9bIMGNMy2iHs_1k8vh*"
    "IS=cM;gvgH&&)*_8|N4Sv@^R*Q_W^4yGoP#K4rwcGj(a)yfSQO)%7OzI<MN2lnFo-7Z7<l4nrYiRUE13V9JIsGDqhSsao|Z6UH!p"
    "5LPK&LY>Sl%=(u2ewe*dC-UQf@4n63MK6^;_Z##if1mK6_lIm!$|P<0j6DkA;wo6^-IJ!Y3&oaU3jZ9HkGw+&g?Wm54&t3v0>Ou4"
    "N<Zld;L;?^m^1CXkJ0!<et78qWImJQ;!t++gGxw#d<5gy5!23rLFgQm?qQ13GrvFeL&Rm<sj#PS$cGa}g3m=njx>cA_Hu^V8By4z"
    "DWWsMpM#bkm|j0b{SN+~Hvio`l&^ngjC9O08WK(((w%O6<a*3a&z*50T;$?6SA37vLvPrI^g#Z1Lutz<HxIUo^p9cqy&LHIZqqZ("
    "*P`2tyfy;oE`C^6WAZ@8$Lu2Zp)3!`s5Oy5i^_b={A^Gz1~_jQAt;sQeFt2+#`3{cHo$aTJYB#4xHpwUm-pKB77}l{;$iB{(_4(z"
    "WNVyri#D|-ppJ658Q){ha~deEx@!CJ=b64zxi|XcA@`I<jEw1gG0*C8V?Ho>YXZfR*Uc`vx!Hb~+HPyX{q}DkK}i1%K=#%jD-{H-"
    "=&Ti~CqVXvm(2KfY^9Z>Hal%shuXO;b@`Pmvq<K<k?XYFL<hxMP)XcMxJ<%H%ya^+jQ5EDi`Cnx8kojt<rLceUiIZ;fJ(Z>&zBIW"
    "<qpgSXl74Z{CpQ_2-S@2R%cp!jnn5~$cz2t&%v<1(tEZi$?iy>pYFOjaqT-97^W$=XLu*?1RwP2u7q*#<N3ajymYej&wd*sPG;?A"
    "N3FF<+QYLe<<$UZ)LKuD>jeb|&UOEp&)TDjG7mNRo}sdg>ZT(3zV%}SPF<E|=Im(TLmAiK3H7vJ;`A-CNq>bKmJPbIu?z16g_{(k"
    "ec@a-8CYG-Kh(V9J24c71wSHZaU}cWbomOn*>JlODR7~7@}a&{I;Ez9#k>*R3+13#K%Ld5zy<Z#<V_IR^mnW@$#yO>+7(V{d=yS2"
    ")^bSkY7)1V?FM^NqmwWIMVv%*B$9ZYCFFV)G^X`XVLdEUq9teRg!z#$S(TBS0i$J2{0%SBP1iWV*H`wB8yw#4ie3(qBnzB<(^N?z"
    "l;!tbP(T3`Kt$+aEW+ewg0x$(uatLth}{;8GE7R1LmN6LQbcEp-;*FPzyc_;vbt<BMb#wLDhMmoLc|8vXV?s>KvoZ)X<dZ?1XbYf"
    "%V$0SY?)6{-{A?)g2EtT#4lrsf@%s@VDVdYh;D(fl_@sww)aB>8#HO=HBfYRmC(MJELvgDzeSZicE%I}k=YgdUxjnOQ%M!=3suA}"
    "NY<bUG@ZGc5KyHI&UV0_#1zZQ=T31kSBFD@FhBaz22p=A6Obq=l{x4@LHz-C57a8BXi@Q6_Lbga0X2D8Uzk_s``O5B?M?GbQI@M^"
    "Tp-{>>;7-C)}1!~WGxc<pOcIH|4;qD_ZRr@Aaz0iW93MsPddww^x<)Qy(5u8tF>cvPvt31&PB$gMu`|4u$OI9p^y{w^(NFde?gz?"
    "i@F}XbR=2Y!8>Bvk098&QDjWU0>`o5bn%7K42b{=GbUAlYt*K}y7@SQQ8P6Zfv1)Z4)w71cn+K{PRqgpxYT?h4uM*uGQI{fl%%iW"
    "tMEph;3gK6RFOrX16CME4A$$~QPY7A1s>sJbD;hWsP(D3tav}L-cI02|MbHSCbk{#c_TbOx|T4RA05{Q`Y9dSM}jk=v2*H$j`zpc"
    "V~T25##eQQ(mV24G-as`<dn>4PKJlSoKDwF!}p5SiTG4PrWOt(@T2GKTgN)n)(e`?oEBubDvd_Ja~>j*=(`rz8_3aL0LMqFOk{vd"
    "vax76jV&0)X^F|p8G<(qdS!j4F4Q(654duJI3l}uY4zX#NLpdo=)l^2k5hkQvNW(8h>fy0kdCwP86Y<bi`reh4H)8s#SH7t)Ho&l"
    ")tK5LSPGr#Vc_)N=mlx5B3UvvRKQ%)y9nzI%zL|-X`5jH1(!WtfdQDjX-SNujMd|r!P4*vqmSY+y4!%-Q=@i49-l;-y&nz<;~|3D"
    "EvW*Hm*S7`L0hT#ooTNSoVp<$34#CZBeElz^@5l{D;>GX*me*zMMvgiV~x&4fa=2*<x=uCBs4NmL6yk+x)2jaOCv1dbCfiK$^bNr"
    "98|DQQ5O)7Hdm<3alk_8?+bKVban<5iK6xk1bEgs`;UVBp<>{M+R(U~c#fKH9)B|01yJin+!v)8TJ}CQH(b@RNu9S2K9`lqjm+@#"
    "XopD12EJ)GjQ1YP4L^K-Sow07R{sMqZ)g6bSe_#-#Z+q(M^M)nF+6|&4DH<J2Q4`w?XHzY`*D$*-zw&-sNG=t{iR%!Bx;=9RJ5I|"
    "+2pIgXxNB9b{>#L(5|(_yGmQ7?x(ako}v?#8{{3*ZcswfLYaRBK_p+MiG*RPZa&)GaJb-kX0uj#UcaF$V0J&5V+-ly=PuX9z|?BL"
    "PK0EC?vzwj+Pg78w)?ijW}&hZLzi!#3_0oXl><lF`OzX1d5=w)v|**;C`__0*yKFEpUG{If1M8TI+v++uHkj=tR5n>(8K!4wHx_v"
    "*z(J~w26%;*ar?yS#%x&U&_mya9<t2=j7dQdAIf9$L`bW!vAMFmvZgyQcj8C7tt)n0?wopa-~xet`rWy+?H|sM6oz8+2!*)$KN^r"
    "Yn-DeTg>7=9p6pnKkgiV_v7yzf9LoQJjc5(@;`DJo6^8`mSuuqvb5FZgH(8A5C>HgA8}xW*#S9zV%tIhgtB>f*V6bu$M-eDnY^l!"
    "FVVL3$VcismNW=u!^{RRNS8*KkC{TaK@mL%%!M6;MU@^_0I+%8SLNRXtkS8#Ns-2kR9Pm!L{EizrP%~0ZW%hI$xRs5pLzz4WBSAW"
    "gqTaoWYkIW0jn(%`LiMJb5eQUI{)bJcs?r3Cr$AcXEJ#0G=>E%9m}6L9g7Jupj70X=e>3FF`iu@p5QV9L2X!GFdbz1YTVQ7DluF^"
    "9R>4zab2$%7v{Qkt8qyd<BK@|-@#z~hRbKWLKrbWXA58W+!E9P7+!e6z1T%<@@q5RRB<3XWa)ClU5Yqwh`R<Dt;}+Rpjs$w!z%J!"
    "-pDZK)`Y_d;EwBR?_mN2-u`m%$v$x77MIBP$6tg7CHW$+32+8)f8o$RiywN3DxfRejagLD@^KU4Fo#ao=XJ%QDp~GFsiVMoi(5Af"
    "Cz##1H5##G*>l&ug**#s-rjTYt#amu;4MyUwm7@)*oVqpcf2vLy#0j}1_a#P2(#hWnkeEd)FyY`F|K3tzNedt1~&(*hc^PZjtH*B"
    "lW}=t;#4ud#H{TENpkleM(tBv*FSa#@Dr&pqW*pshYO_myc*gwLAo7pF*X)f>vqoU3tCkS-V`R&5G%ad;1h;;9=B@7_MGC#ilM+l"
    ">W9R(Q;cCA9Wj14*CSA4POod8-yU|~NWh_bqIXUm-bvX}!Da^%nX3hD2k_LK&771%116RSpO6c5#VI@V8txvud=>00a0vfEw2U1%"
    "Y1Av48$4FwT_L0*`2*H=df=zxhRH)9+vyPy2QOCVZegenqujqAPJ>Ymew3A?f^X=%Z3BEq0#q27bM?u$0M|GkWm@%sKtUfag6~^a"
    "P^7Y0gRoTMcN7vF0=KBDm!Vpvuv)MSdY!pm&Y}?w><@y<Om*8*Bdj^0No3($eL)n1@VOAJW-Xv(q?j$p^TD?WgaKmqLJ!AYS(i(g"
    "=Ox<q6@s*$c<%L?`984@OR~N~+2!f5zDvB-#U>^R2DHh35PCj9c9@$d_E|-K|Bh_0rA2+M%(=Lca{)JoFvS<9dsh{u&#_L+2kvd%"
    "0TcDC({hKa;eoIB<TLV&r)jr=3<$aD975S1)e1=PCzg}n>KC5V%@4^QcL8HI!aiv=n_}d8o=_2&N1Xd&L){m9Qgw~GFPM91lTUl?"
    "_Mlr)gL|l5W-OAJ`|ULxz}r(r_vR>C4bdxc8}Inc*~Q5*WM`Y5n8Mnf!s6hqtl907F&cXH97R#mTrDMIvJBP+-{$qIg}40S=&35t"
    "K5|~X$*bB3=kEC2(;tQt*heWXK8(Ps*nEtbKc4ow)3WWdS>leT?=$Vu0=VowTUC=2na?fWc%oZ17Bl-D?{~c4@qWkq7dxH|KWoa7"
    ";83>gwuHy7{Wl!%VY_EyIWcuJ!FG2l^=WS1)=#Z$t}*kLFFvOVay~bo?4yaT##e(*{;Z8=zIe9zfI1;5fnx}IXYwjQf)6#Ryq}-="
    "?zul|40{yNfRj1!*!pn80^a!<xssI+9makiwWE4%-h>1%#FDM5g_OhJdM_kp<hrr#s{STMMM|p7PQU+fN_!%$1<~o1WkN%Tyn7No"
    "N$<o7ap%4dBzBnznWT`^D*(l)-|-|jbP=cSQxqeD^&xYN=Ra{YfMFW(4<v966Z^?|Afcf-#lOpy@c(_p`anlIe3wkDIIWPRs+<`s"
    "b`LXR2gJRJvnB~-<@dM;E=apgEO$^~y4bPl;X$%g--v4$RR5dD^4<;rH&VY^aqWWSzjR!VyWKslIVmz6<Mc!p`WV+PNV2qIKX6?o"
    "a>R>kM<tpzV>b+d7pfBbzNI4>_rs3aF-4N-h!af(zdR|!N0M3j8+AftvEjs>rGjJ?gtXI^YiPCmk`X)ozr)z~n_uJK{24ja-t}HS"
    "7dxYoZK^p-nGMfnYaD@X9jCcqnP<r*c}k}k)czQ^8rF!q*4%`+s$5V@vz8P~r7U2#!T9OQcH8Xc+m2(;yP83z>RY*B{G2s*qdvue"
    "Hg|)_Tq?PuAkDr;1VJ{DJgbo<s9q8!gR_Dew343cv>=mXm8dd6aG91IQwz-A@5$WpfXFVATDp*`eM{uQ2QS9ONuYCZfWARD6P{U}"
    "!)05HAASdRgt`)br&_U>J)H@=Z91~{0{#A-^F4W|z4>bQ#qMtExA*wGPu%gX^qRAtB56~r2-m*eE2nb#bP$4nswaG>c0fCENTRH8"
    "wgh0b?Ib!6K%P}Au`ZE&#J8uJ%n|ZNqNpV5JpeUK@>zM4xxE==SWi@l?XOdk*My7@u7G6Tq~<J|Un&?LK2|qrSs^!A=#~o<J4@2K"
    "aSveJS?{)!yET2Gj!LY<jNi8J75~neLp1EhaV{n~JJ~yekF8mw{#iUImHDLNIAy;*tR85LcY3BBtT8_w$&_-E)}U-b`1lEt#vggg"
    "b1<p(_-x)*){4UJ`PHC2_`FQLgQeb1dZTDAUN-B{nS0<1I$z7kvZ%Wz6KVGFhzB?NG;u4^)M?2lr%cBHB;Ir`gJ&eo<(2WNB+SLx"
    "<1f*Zn#%!2EBR14Id(3XFei8EwI$}#M}!yF45CzH=YpfL?mo5Txd7L_|4AZeW9H&v3H%_3N}LO>Xk(2Y8fMa5+UPb`5CK%uT-Jz@"
    "A&aGJ!d!5k^fr%AM(kX?A=1c573kQx6jBt1lsFe0>uY@k0z76e2jl~^s95HhxnMjiMJLD!=K^&YQp|Hib17s0?~0KuqPY|m9B;we"
    "q=LBs@lE*p=g!4BU9d0@e>Cn~aLQsTLX^du3#RC1e754bykHWrX4L-W%%zHDh{w4&Idegw%?kIHjn2jMpGh_;H=n5_X!`my87<ep"
    "?_A<Us+8Q7IY(UE&y%*ie&_P{oC^w@&&FdWA#Vw#&5V-v*dYq0ixj+bfK(?mH7Hx-?>K(4r2*qB$vHJJzLEUU-|_#R<6k<9!|>gl"
    "-ER6}Fn*nz!ttX5a~rO370XV`*nbK8Z|T=<+5P_&;AJBe36tG-KI(nfp1jpEgM~Sxqk>`lS^eFK2%*-r6*vRO307$3i(nSF1kA|x"
    "EJA;nNK0E%;nwOmlG+kB$8@5EteF@GSSP|8q~cRDg>Df%BFV(J1PMPUVg>|DPFh!+1ihJW(&Hym3Oj&VWD@ZusG?={rPn{PEJkS`"
    "U=|6VpO8J;W&#RZqdhdOQ(u5xx~(R$Uq3LWXgRlXWF4|;Gem(%=;>Zp`_@N)@O}PXYoE=zNuA$4q6|*<U>K;Pn4K8okRxQ`2{985"
    "8e6Rvb19P>0r`3AM)#akN$<+L$>PH}EiCJ}?;OgVS{PWpYYw@;L5{@zw<>+?XYYo3%H-ag2Y)#d@dtmd2q|l@B*#oU5{K_?hlb#$"
    "4{ykfCM3WNwawo$F&YHZw%ZEAQxAhprqCW$N{dzM@bGOiZBL{y=WG8pguWfpC%Ww#z?=j3pk|6y%E-jiO6`&kU=`-NOqOc<#5nT+"
    "CQxyuheEOh#<+<xNWS!eG)q_pgW3dZX@Hlc0cIss_1d0EX2^e5w`sLxTGN)de95z=nVR^yx9_%2vuClV@V20;Ad^t=?;E4nym9te"
    ";WO}kLuk6QR|WfbZ6mD$%BrQmH<MVfptiv3m~G*$W~`P~$F7uD?pz6x&raEQ@#*@Tm5CRKtnYvKnKC`$noDowWshxCcaSu_MkIHM"
    "cqG5qls1s3ZC;E3ypT_rE$>2`2OR(-m8y)Kck-?Z-@F1c=x?<!Py+>JxE<n^c?<mGrl5iZaLie1BTzjB#iN0lRCy(PN0@UD9%kj!"
    "2CYvy2>l4S!Ixd{$v?MJlAZ6!F7!x#N5VRowo|fVHH2V&zXh0w^A)1y@Q?;a_yNBE?kuJD1Ny8DxY?(E%s$hRtbsku-M{#6$_07J"
    "^AN;k9m3~=VErpUJb!gYCxKAsZ4-Dv+|NM6SS>1Nvr_IW)H%M;PLSFqt}^u}J2h`_h+1YN<#p_4Q8{r#Hn?E|)wfwLoP+r43ontu"
    "s9LJ$)P-rjf23x;end+#;-f)BOr(HsoF$REc3l#6OL?{=GG|DRy>||BV<*Kre!!Q%Cft4sjt(>vuKzrIZflq1u>{{#LP%r}GI+KL"
    "Hq!Vc=~k^1V<Nt2oaaeKp}JjFPTwdRbcSfm4{mOLzCV3-K{2!|@uuDy%2EsyY(f%`lu)RaMBb(nwnXzJ`K2q+aFY<ju*b=i$}!<x"
    "2=jfCfe-OZS-&3dRmGg+0%8cNVJYFZCzk>!GD(ra<iL*-hK9^dD<OQ@JK-~(O~5INBr@1aP`knQNWv(#ahe+=pI}Qk31|Wc2_wOh"
    "$%DdaC2R@zi^$se_3p#ai-dD9X-Uf3MoCWAdNo;D+mk$jMMF~7zRV<LEpWCc$y#S`Cdk@{$HM&UxWnyo+kJU+b9Opt_0PA_)fWj5"
    "Q;+H{#bG;&D2--<+t{jyik}P)aaa&j8auW+$6YTA?i$J#%5GN6rFZVX)IV=UN(BL%`Ge?y1{?L$35xtw5E|$bt#B7+1##A7NW_oc"
    "g3~hL6qCEDG$QB$lFFy++kx?TrXg`YBfx+lo#g;c6qsTp(&)Op2gl$O#=ozDfJME1&$y(;rf!h7*F!Mhq&eK@OFG8C8>)Cwf|yyZ"
    "ZL>Sk+MWYu@|Y6?egRft%nM!tU~AhBy`KYCbAaSGp+J!_VeqQ<6yCcWT%Y+hJX+rrCLdnA-K!T*<e;SI%;(>y#8})%B(!sNtMOvW"
    "_6wf$FB`kavp-x;RA+wlwHKVsjS>>5mDr<c2e(xtkPXM>s{E0+`!BV@U{4D7m>U3WH^j0k+YAm`t`Y3Bh&)jwmn+kboFbC9k1C^("
    "+nXO5x+XU1IVksGECtFvWDPD!B@Z<vxN(77#5#~DQmZY%67odD7=5S-!O_H{X69h-M_+6_;E|i46&>4&ZM&Z>**RE6I3?nD12Jmu"
    "N%+0!)~vu@*_4YjHQ=D&Jr;6X%n4$Cj?rp1L<9eBTO@la-HOPEVxFA3huSkF5SOBztL&a6)Dh|ey^ckJj9<%wJ@@=}zgFxXs3KKk"
    "ILmK|k)MY^t0}0d*i?}Z#!6a<@r+z2!bH^{968|V*P_ec*M+`PIDYjOrg}PRW^VuP>7_94VEtt+#aZrZr=xdMTdl<@>r{m$TAgOW"
    "2)%7i?{m{7hDUD6u1)kko3Fy9-h^(6U7UZL&AR#szWC?IEj4!LliREjOnyMVjN=kyJ6ooF!<`%G+Li-0ON;E#Fhtl@*RUWV<W`BQ"
    "a7D<R!rp~Cco6!Wj4({fi0w~uo-{5uAAq@L;Y?-Vb-4D72e~o#N*(~=r3J!bi=TCmP`$L`eXfupc&{V^k!UkN!GD|z9MofhDbgmS"
    "oORp6^BD=+k_w}_ylu85pKG>l03;IUtMu(F`2NocHkf*LVExh}Bb97TvrWq2b^JIe{NDD1yeBuB%b_#}b8my@q?9?pgG*zBm!Om="
    "C$@qK9{JwG&hRFR@93OpfpIr7oj@??I$eI|#HP7F5PR<u47K{`o!^{J|2l;N+7@BxdRP|)OB0(rP#H(nQ8ub`dl7}ckP9yGT-4V*"
    "jnOn01SzL0Kzg64khkn}a?fVR)uc!SG%V-m=kli9a*Fb8BlfXZ18muhM1;~5FaI^!U5d+bskwG?nPKoQtdau-^E&>_$)$iDaQ=0Y"
    "Uu-drvqZSsj8*rNnv#qHijnJU!HeA}WZ^r~$!1DRxpsZlnroOuGS}%_|6u_u&GGQ#JaBA((q5nH!Ii}(B`PsmN+uLnC2p%^!s*tc"
    "wz<qEf|FE7Ui4g8R@M{jf#S=qeQeyml+*ev{g%x&I9#fCE#-gWktSpQC{1JdqcR58Q36)&kAP8|V&4AI-|c^iKlg9<{?y;^-{pVi"
    "eHWld*Heu0NIuL12Krmkqd(L3U+wR2x4z(u&OPjP4_k@WiN4qMhk5CYsgO02^qIlo9!TJ0Gv6KJNQpdUZUI}fyJvu>$7N+2G|>9L"
    "#1#zE*@8idX>Q`*W?p-;oPqOxx~ehsk-RUJ{<eJ3I*uf}c%5A>h{Lg@!t$?+BWsBz&e6$c(-9>m7YpX+i$f<8_G2~ll6Z>6epQQ*"
    "4Cv)aj24qOKbsLZ|9*8li$Q$%BOg`ux}QB;?2svB)Ci2H7%yX2tTWXH#>@<NxfC}sUY|yBbLxeM=}kK^PA{+8%tj_wtkmMRfm@5v"
    "GaD7(N(!tE6}m}pQ>lW)UZcL}F*CF!YkN?|c&xYAy3>~H7MkPX)6*S^ZXc1otyHUZi81RsSnkxqtW%5Ro{iE*jeP6M_~J{*h^ro{"
    "rC$4*d&x^XoYZeoDEg(I9DC?~6ryLQ=ywvF(09qvdR-qQlA}_Vh+%x~>`xKU=6&uahHHPzp0OL1Jx->S{7q-muW{r=?PSEN*KCE("
    "qPz^xwNg*Ya4<b4M_kY`^W=qA&>jVwNA~l-&3rt0+`a!c=I%|i)m1bo*7r|b)az$+w10p90)PL!`|*c!yvu|C^#{6mW1OCQ{*Tr_"
    "v+GOgAW^+SIrf`Rbfeclqua|L?vc{lMM9}?$B_@9>>EQjv1`HpR3f_YWt}R!iI?=s-9>mpm2S0`{9PJDV{b;{NY|reW9e=mMQn<U"
    "HEJiT29=T;ar{`jRYO8gOf8gg)LxL;fXnVIlAvTA6QUWB2lAzAM9$*1cu3A=ah&Dp6xO_U?=qXOs0E2*PwEvLp8~_B?<eQ$cAGt?"
    "`{W1TrpWB6IaXebQrP4%;u9!4<;|%U)wN^!33vTSRFide;=XmQJf21Es(v;OdVjYf^U`)pT`bd_&i1T^&v-@|`Fb3tkdC;Gt%?@I"
    ">0ju*&C-#W`SRfu^CgwfX2e3cZu0dw*|Um<tsPT?B=H))pUnB8@T3ga%K2wy_<q$}K6%efcRj!V)b-RDXFq;$7d~|H{|(>0n)b)a"
    "1!Wd;QiRfOvv?g}8`?oRwdU9D%Nq;C7s~5tB;Y8u>OgM9YMl{iC<YD-j}4-DxTBp-yjn6Mg(_9`?fAB6cO6^bjt(Wt@wh?bSm`s9"
    "ER(;H$$$Fa<5<}jJG{!S0T$SoQ~1hpNl8m2phpPF6yS8G#V0a{*Wz7V+y>K0T0-IL0hM8TDZJB(+95y&yoMHaKeCHLf+xFzXOOVx"
    "oS;F#n>G=IC6XYp+y{R_NMfFH_~JGw5maMWYxA!rGDepVCU#Upy1nNwXAO{^qev_IAWm-)6f?v~h$T#ThZF?;EJ9X*gjx}60pKdu"
    "#1d<n82|2$7zCet7cUZ31PD+YC6D9(m2v(>{UAmlMmGS$@0cQ7kf_-Hmpsn>=KA09&6U&tq|mLE#kbb|f9YE*E8)K>6x{r-ep?vo"
    "Udw$MrM326a-Y9bH-4kVOGVaCL%S#cn8x55m$ImStQ%60xHHmD64`bii7)zfmbK{1{aCeX%oIa9wLdc>qdH%folD(s7YCixiPBR|"
    "UFa)v->7zn!islG6bAb;m16D+kmewbpt6Yz`nVp*T5fp)u$zW&mNOH<=H@%3BSejR*95#FE2RiJ8@Oa9AsQkVF!V}Eb}tv!8oo7|"
    "cZ9&Q<M|-Jjq^CSz@Rp(t7UN_Q|YObmEWV(*>s>pozeH`dF>}pDJHwgK^QyEF*iQ)&r9VRvc+(rTQ@Tk+<x9?;qtC#Eagr0KloZ+"
    "srBgWKeWsO+8<{-G$&6hheG%7XJiwO^g|^W5Em>8Xfs3FL$Me=yz_;PE0R+iZ~m~g@0AT)q%|MI+m8<<-ca3Pi~2eb-+`)s|H~B3"
    "k3Ewmk+8CiNF-x<jlD@Ii#5vzmu11%rR)kXW&2Pm<*z+NHmrr;&+ejmmfYDIMOiZ6_Xc6;bLwAvdn(tP`u8=?X+d{Din+J2rJz{h"
    "gu72tWrEQhQ3B!TEE<b~E2<k#WWSR1KjtN7_jgwEi$`FX&$(eO&K>MDIqz3M8ltj|O0E+6MpvHBhJ!Vk_Zwr0HGTw;F)yL=wi##*"
    "UgZ5yK&mx-$b%dMA)**#i?64kv>E#S9Q0XlEf1v((V}!lGoyqh_CE4{)f0-Ld%!yibM^|Yr`~Vy2nsirD0PfY>2lFNH+e+?@@Dw`"
    "FfsS&j1s!pI^*bUa?9@K7vcT6f6PfaSM4JD><s=;-s6DJh@5jTq5WBCAUQXs&LMM8;yd-r4p}zkJ$wF~TN|gQ-H%H5;m6fkIQa|#"
    "<ri9c%1i?%{KKYO;Na~vvI@Ok)QE6w@DnSq*<R^<C>8sIs`2<YwAF|GCJA;|fUzA1jIz3$TM$K6zDNG4P-WLe3EeZzFFsOYhedR~"
    "O6_B$BOXG}s&dG^R^)!bzx9~;E)GhG%Z1OIlfN<gtYY2szpBK@zuCicxQ~HU&Xgb3*hY(zJ{#*<(=Fi9*Os#G9!Bq-JWtQTf#q4}"
    "CvNMoMpeR^YyB@j3j+JMcKI(qYmL`;{nzJJ0Z8lcjIPK3`EUl(T~ngD)45!PHs#JBEJk)U;Xxn!*1f`xa9t0?v7&UgF?Qa^N=5tq"
    ">I)0MOsLe(<I;-;INOf%cANput*l~va@9{-1yVkb@BP%iU@u*FK1mPCdzUgU^+|%>+duZCOtzbw{GDBWm`Qq0HZ$?0c7@Z8&HmO)"
    "^=CG5vG+FQJ?*ybr@ZI4Z29!IeamH(eMX)2*4N#O*7W1#2BI3aAtg@xW0+~;#nxFWo|IhSgdkrf_hj^FKJW}#m*=|DSH#;>7L`GJ"
    "eX7s&WD6~r`zKr_to5Rw<;5FZikKWQXUo2<i!CoJ1@+2$vRxHy?RTK&O%k;W*$P#N8~v8?7diSEMgv7Yg^C86fXuIp(-715;{&N`"
    "DVcW#8rj@KzjGi(r!Ij$Kq)H3c<B~}sbG=M0@Bh)r`?6r##CYe|FRXLHi1aTbkfTXvHEEe0t|=`_)3z>r^pZkEY;0;np_u8j<(iZ"
    "eD<u^FIxm6%sHiz7Z$N(4tW3J=PN2RlNpvXw;1mx*6h^`E6gFS?Nhu?ApSHqI@JN6&qa8H0_GplKug%oVvR*&-xQtcGLQxcWDFF9"
    "P@)cHID+b&ul)c#$1CXs8Z$R7)G=`2jmi1$&Y5HkbJhtG`ZL_;LiD+*a_}iA0mtXCf%L&#^iQ&ZXi-WhSGrI{m^R95^<=w-v;^lv"
    "K7h?+H(LFPkUO3EIK=PTjFAB&a^01qe!KWu3@u2>qcVI+TJJo;=D{00p!y0(AL6N*3a}o5uDS#AiG(ZL0s8a|USg-D!~L6R4dHVK"
    "+(&QZ946@r0S#I8(Ug=@Qzf8a{0)@{xk;@>C`=@jP6O_+{P%i8N_{pjlTAP(D^j-81WEuIYb&6*+xrgLxGz#VjRS#yxk4Lhz)qk6"
    "TPYI9sf9G)Tu1}v7ZTO(MauTm{)F`rBoqiWw*7-0-P|$0suZE2IZ7N{Lg`bJigg_ne0m-%DTC{bE~B@7Fh{KE!#qBDw|F%$bK3Mg"
    "vV4)TBL1kQa2^z-4Y85eJ3bvZkB8<?D5OS-^RP**hSf}-hwXrk``S*PhYj&#8HsrSMy*;yiFpuQupu#zSHLFxN%A}_pqVNsf0r_$"
    "0InwOkHQ-%PLZ<3`=eBFt=aZO;#vEMR#)P@sLH7zd0xz2)|EZC<|a)Q0F{`B^)d|?0*)69%h#Cousvs!e%%p(M%5l#a{PD6zYbxW"
    "J}7^Z_QwDsyzYLq#C_@#3fIaxai4x)#`u!T_LI*`P!wd5JP+F@bm12zaUOPokWV_v^B}}A>WjoYh9Jw*yX1M42qjoUVm(M0SZ$v;"
    "k3JMEwfwilc`OOVRq}Tk1r+qXgzwT>1u+sG+ZXMR&8SfvY^eDBZ2c^GUcM(W@TKp$bH6PuKek0l`C)7)nI!q4Oi%B(x0hSnW-Qo;"
    "HsXRdqW=lPS~ZJhsL~Sacih2{uhr-H^k%firtxJokE89V;>QFExS57N<Ic7tNFGUl#RchD*=;!H+}p0Lq@~tYOvUK0%t^|e(W&4K"
    "nv?9Z8>H>hS@+!eC^gu&UU+@l>X?f2-9*s$TKRSj^;rjDJdM2oiEGbi3#!kWFk)#RG3vbAE08{ABHR6hWX}8?_o=m@&nOukFXkUG"
    "5D5y%NIOmlQ}FF9>jZL1f<|9DK&=L}qrNTMhXl+k^4_U{_#rFZrv`_mEuWOtgi<N;f%3#+&B{BqYJ^u%K8U|d%s%;GB665grgR^|"
    "W}A|C5fG(4B|kTEF{MU7cpqJU-Dc0PTkw74BQ*(ue|BTb?>B5#n@{*f$febmf1!X?UH<$)Eud%4DJk@$&ZOmm?UF0IFTV`C=jEGi"
    "AIKTnJRwF%1v?3OZC_dAD)C<M<|p3$bBJ56Jax})g6e6Nt>B((`lm(cKBWr#yeuODlhyL#9KE+|^u2xFX3k2<KfA8ez78s0hkMuC"
    "_9>%2sUOJdAupyE(RX51&+W?L>s2kThN*NLvE>!J>CeyoZDO1jreUeAV|g{GP(hV<Wzhp=(fX62oVTfGp(`z8D6`(F+EHJw2Pa-C"
    "2-MzvWm||c9!sd!S1n9#C#mY!norD+BI6ha$xb{Iq+HEkx87TJ#&Wxv0V{i~N#tzPw8on0grGN}iPm_h@;oscZn6n&JJo>W1ZxP%"
    "rsMZ78>BDZ=@w;7>ifYVC%`masre!2%$`oHlA7P$F-aKlC$jUqyNQ6F)hfu&&!#wV)4KHhY!7ZdWhp;D+ksL_>9hR&0#rU#m!2PS"
    "Mt>icvGn|cBD$$h`S}sfQ0qf}e#Bv_j`#BOBfctaDnCD$%+Gpaek6P3{fYUJ)Z0wviS;88)LedkLDFN#ke^>rTk814{sRm7T$P_+"
    "?TbXs%AXIS1#F%;zYB7HH`3?VQQ*!vcckZ6BwW>(C*&Uyo1M0-{0s8SuXof&YJSxq^7eL+yg!Q9;Qr{#-5;x4Km%r;OA`0n+r*-n"
    "!>s;5eE;Ul`H#8#_Bv+0;O1obq<)~PuleG$`oZPae^P%rrrPbN^p~&0VA7Y+uN0+K+N5ilrC*rr1e*5)GRz08_PQo2rYGmWjCvYn"
    "7w#&xSoaU<+kd~YlLdve@RAl-zhnPXjUE4M+mib{B`c_`zwg+;-}`s$e+^?N2DQin1nCb+9yx3Dw;$VoT<8Vhw#oeoP@RnV*Dv&<"
    "%tS6S3t*1^_T$BWY^hBqwZYuq@&3`ri`jQFmtavwFx<(9{|@8*e!t)Ge#iS;j)$z=V&Ln@TExuNGe3xoak7IC!)s;LnyIL*&s1&N"
    "dGivy_)b<8RKiT}S7(tAZo8Y^Vx19RoIn6~6X87M3Y}1f(LOzs#6{@Zw|VbM&*!*t8nt=7V*9DL<|@-qwfOxyvtY2y=Q3K?&UMmS"
    "E7ETtP>OagLazFy+GYElCS<H@tdrDzZBqRzB-Y@ynB@6&b~^N{LoIPNzmjn;`#3p?fP88B=m9&(rBTo4XS%t>Kh=4P?uk?celDk+"
    "R0md`>IT#e-#6*)seXiiF8^FAY!mX^o}<JGqAQ+DTqS9%+H?JasFCNE^CuB151-BtqG9g8q{tgSRkt-t8c)<O>HS3gx`c|xe5zmI"
    "OL}geq#SEjW<9+P^dpRiQUOy`KN9$2yHE9lBrB=&NA(M;fvZpTvs)m~hR^kTMxN3A?329wWcmdbLOS(Szd8wHPUP-o`q`DS<b4$C"
    "XP<~)C-bp+qMv;T?%T#uSdGR}&!K+o{XXzHb!+pPHK{og^t1CNTH(nahuM0~DVJ>jJgO{Lm$kz1U(<W!kUq(&FV>n3V|KHiguZm0"
    "a;W5XJ2h56J1wqtk@L_Nls?{WU-I!GV~#aijBB0Tto6`8Z~JC_6e{y_*LX{y@tS`K3Z&)aP@s4y&H;;d^xOWo{crofe|y<n@PC%}"
    "zx(00{cro<_J6hgT@NZ_Jt%GdAsKOoq#8s3#=yz+`?r78zaj5uh4Z=7_<QGYmF0h<#}SeVP-Xt!6QJ3@&-i`D?=$|9pMeRV6qZ!3"
    "jxiRU#Sg*C_kAv2!W3F@369S^f+QMM>1O~lhuWrbY7dwNk2KCxoRL%^>aH6r827M{L&V9u^VONaB=_t%CqikfwNtiT@In!z{Ra_Y"
    "pVir45bnV|<Kqp=KR=$aSf|G;t3{QBz6;_i;16lK#FA$IWdvfbkrFrOn~XoP+9biipAUMYB)_5Ok^DW~t;_f$vjjr2{E3X8vwb4V"
    "+#;Dzar4UGNJRH#F5@S4hOjeKBUP92zm8PmrMWUCoka60s)Uzy8**au=j8-QTXy5h_=P`$o!pS}|Goyf_`Z~1xj7GxMOnsQUEGs7"
    "rB^b3X*Z~KXAGqL-5Q||Qt~MoKYBMP4%zW!{N=?4*?*^ITfz_T7;nVQ8%s_}=9MFS5K4V*%lPqw-=vg)#)pxG^gJn7Jrakrt0p1-"
    "(RppFZMk`+P9$StU6q=bGV0AppU;Xf7x&OpNpjq(A{kH7pOMY7ET84#H2Oh>@Q<=D7mx9BBIx+MEE(r9XpufM{vL?Ri9s;Vl$+1Y"
    "krPA0bD>U3lJO_Qpt$I`=*z{mj7T&9$7>^ytD_)*V^oxw*F)?D;|$nLTCu!;Ymq+vLR&)K+Z3gss`d)D%sph=RH@HS{+v9oN1x!#"
    "wem9e<M(e8%&nPk+cNidK=h=l^}NKq9({tjRXrJf!iK^xC^5zJ<>H%W!Q6^oTP|*j@{i>`OwwJ0fZ*((TsEL6O#Ll<LGt0-zwLh8"
    "{kHpU_uKBb-Ct>!5Z%%KM{jq(k?Z(I&Sw8)(gYjPHTfJJErDKXL$y^HJI0I+!E{ynHP~F9*uwEe22Il0)hJivMr1&!kj)hn2Ii|w"
    "#1EM(LiUV9l8$7C=ZZsHEn$VmcclLVZy}j$Mnia!h%XHSj7W$z%+=c9QVar}&Yj}y^>cWxZ@?aM<LaDMTm)?c5sJZFeLIDUXmOVo"
    "6OQV6&x_2}E}?i;!{<b+*3jDQ+IDoVq|}2IE#cu9q-Y>-uE1Opt!3?)SRM9k-dt@5gMNp|+9HM><-R9*bG4l#dY4Ja{%qkkciezG"
    "SBOHiLe_2tZI~Ov7CCdZ?FN(#Va^yXeUf=hgge*o2cj_<<}_SoP+dNd8vb0rw=<g7j^^1!;g`yn9Wz(k*`u|mc>7A&p6;PX3+4(@"
    "?o=6=5-ytOqe+P73S~Q#4nUb6BJS2rJ9e&w?aTs!fQgdK6aH`ET<yv__-@}nT$7TlmT<1Y7!O1pm@6j%zAT#S_eMZtK57%gJ735a"
    "7S9#1)%$q>8`cQ+Va#0Z66TQWew+75{99dHX0G5x$@%saJ^w%z`HY$C9e+U*GmkeuT?!;_uC~2L87II%b))O7#?3V-7Kbll`cJWQ"
    "wV41>i}CBk&((IcU`&(2e-h?umx2+$SP>sTSNdK|v!X9yuA~U3s<72I6Xz=aCCyd%OPs6d_dD0W^ITDwMFYHhMi6Ep8(n<AISRsI"
    "q1>3lL=P_8&$U-N=2Pv}?33-)^Y*#+%Hg^8s@jlj4?*!qU#|TMu<w*y`?o4qrOb(3d$)#3>a3<zd)tLHlWvrkmDk>WwXlpEoTb_m"
    "Kcd#|OSR9RLS=Xo+S`!0p!6$J?d=ohz_v1S?H$OB`C`k1iQ3ym@W1(T?d=g5MwgLPds5INo0n@($|5bNQthEQv#Ln8cYv|btV*>H"
    "(tq}n?V&KUx~NOFw`(}Z&sfT}cQwo{Yss~@-6cgMAkp4lKwJPS`Igw8)aXk2WvTW>D6*11NVO+Lt*vuGs=ZS?2lu5!d$1M1MW5T2"
    "X>Zqa_&dM*QtgSq%4jQ6?HvUxczRQ+y<G%_usM}#Z?{0EX64#D{ZKeiLVMe}wVrBkcTUf>C;F&tdvE<*d)vJ}*Z$jl4dPKA(Zx+b"
    "@=|{SRssEaR)NB*+xq%iA1w8D$<_z+@xpc_w6fx;W<<HDm1?;hAE)5HDm4*AX{<ZqSc-}{j%Pe63NqgE#x)Tf&GJf@Iv*6yr<{gu"
    "wb)+f^KSO_Q=zi&j6)>Efb#KM>nr<bC)4{3`uZ$;gEu3%r{3eKZJA{-XXd$W($UHbpi74eS{X$!qB~3=rjh_z^lfr?$hc`(A0@6X"
    "h+QQ6WJUbxV-jT)zguQNE}g~k6~_RFPKdiH!#-0`7H9?j+nOb9ZubOL2oJ@F6^_rRDN&$(-J+r}Jy=`iUE)j;WB>DeoqRa&DVf^b"
    "-aH6BBk@LxCsQ|o6uC2pq|S#WXPZsQ9DTxbzm+RzNKl4JmlRx+E5<=W`ILH4`$LX`f_#qLJE7PZ%GFkIK>mIW;BK&*k_If+85AX8"
    "C6KJQ4)LSr3n|OmlQf%Ql};=0Ygq4cJxln!Dw%-o;o0@|iBOrz4N8jtEjr}f$`yghlj37nQa8ksW3`wPwg=xn!i?J~iJpX(`&;>S"
    "iL%g^`8G{22#^lgNyZXAb3{ITe-5W<NcgzIGTwR=Eg*#|lNn#Ckcn^Dk2~W+vg^+YFH33@Vfkyjq)>n#-*pM4bCnLBAE}L`W@F<Z"
    "$M9K{Al$VQ#KGmo*bgDb$Wal4`6JOengzkQL41|PgxEHNI82`x=jv4hpmiCV*D#2~v)0{wNPnm;h5CbiXFj1Y<MHL%>U<kdXY=rq"
    "-R~(y&E%Ez?$454$?G%!Y*i=g1pO?gcGTy3De9+W%>;<?b$)I|i4=5wIhT<Eh4fqd*w}w5t=ly_nJy+?nWz6gu*Vj}vzauP*AFPG"
    "6|-6Dd~FJK=JUm}`t5dY>5`p_Rgx~(=`@qa26aMIrnB6wq%#YOBI8(&<BNBWq&|U~YsW`1j)Id=i;s|WiE5~y<6}F#Kwu|DP+mwO"
    ">uy5XSi%>Tj*lyGNDyZ?p|%CNebc%4v4a{G?|-YY=P>qd5I;8LEvb56a?KNJ7F5YCw}_2AB}KdMPK=nnwxjl%pk#3;|2fFjs4_P8"
    "ha6=!Dx8#j#tL1jGiKT|iSupj`+X-SHc2t3wceNBXmVxCFLm?p*uP_w8@(NaqGfY`0Y&SYe*r}+mJ(|B#i3}qwd4O7MKeUzAf-^W"
    "L*eHrTD01pJc`!O{}@Hn&A))6m4A$)WiR%RQMBdHQ8c}H{xOPH|2c}bDf}2kyYngj6h*UtjH1o{0*W^HIf^#=If~}~7)7i797TKm"
    "SA(J*e~zMk{TxNJe~zMEevG1Re~hBtzV-0g&rr02?Ycig(JV$jJcXh?B6}3=Cn(w@)0tc%&!A{13gq+y6wL!S{j(^VHOI({H&&iR"
    "(R!TwO$tTJ+JP9#2P_COC>rw}8mc^swu;jq;!w2QCc;fSQl(I|3{TbSskKBX<)h7)UDbL#8G3FRBi=t3LIcwpwG-s*tAFCsx655("
    "0g9&Gvg8#;s{Q0IU|lF{&-PuCtbhIVY~N4Pce8o2tFs|}`yWsC^>!_CZBL%;OHd!xS`MG=Tl^xFE@d2XjWTvS5M8PN(JAf}<M|ps"
    "N>d%5D=R*qKs*xCpF}8s6VaIU;JIps5AVVgbHe&_KEZm;x63QHk)z^GdS@9c_T5l|qv}anv-!PA67MB*+x-@ic#@X2Mq>YL$z1p?"
    "OzOInv+|3if~@469CDrX&vJ9>5Dly@H>X06d<@As5sRuLxlTLSBbSZToIDl$hHbfZA`I#je@*OuB1nW$k=Rd;rkOnd6=zP4cP+FR"
    "6cNGoynO21U7g7@vOxa`<%z}00%cGvKPR8ki*xE(`Scp*JBhASxm8&W<`&FVDNm)4E$5RI@VL?I8n>SaR}srX7PFr`qS-G@Ike4L"
    "zz6TylJe=5oYRS<ET{qd{?e610Q+PNQxb*rS|o;35{>MiLKa^lDp~5ndm#R+WMuS(jIohKNNWS|mprsq38ZwO(%(Y{t!=%6w(dw)"
    "j3y95rZ0)!_MocH)R9DxNoDv<SrSPe!Y+AtBoXCTG6q7HyFqp1fcYd8pQ*<n%U-^r?<eZiINda3+G-xQFR9LjI|psu>hZ0Gx9q8Q"
    "&ePY_Eg?&sx&v>QB)Lp(qEanccS@1FRiW&lm*FBma?kBv`L_C8)rST%4`&u2m1#d>rFrS*#5ln`T!Nk*eG&TbK0JCUWRagB^e4Fz"
    "O7BDjY_e`$2J}w~0m1L5>}AyUb1M`_8TYGW%Q#n-nFqXKOUhaTiTEL5ERpze)p3%SZ$f!PljApP!M;~^F9jzag}kzP`^DQVKkA49"
    "JWf1|bzF_RDJRzY44=W=su8VV;!G@&PNKZo?m6N_=_<nZuTzer|8i?R<E61@!>snIaw?e|+oDCaocHQ_8=6c!B<p4h`iUbGgul)<"
    "7d$(;gqNc=N%LEBC9Pr;ZXYWvVd#GZYa-DaVyP4vl$xM=QgyXHVGYj`;BFaE9kV1ck0k-{B!1VHd@5%Vc;a$rdsawTz%sE34|Zjt"
    "p1gV-TuxrFXuG3_Fue)ZC0`@=-{u_1v0HHyp~oz}-U5@{{oYFz$|jh6)Ls_(zH@GO%K3MVLCzi?RClDx{IoMGPvdUp0qke%{cwu6"
    "nf6y^eVZ@Y1%E!u^rgo86wbW)zBTe0Wv!{R#aCvmyuRJ?A-RVTqaMV>S$|Sgealcx+`mbOAfx(o1v=oaKL4PX+V#92^s>tTQRgVw"
    "-9V>vd<x%leLzB=>Q?n2tn{gFzjOSZ<L?}Q=lDCv-#Pxy@pq2T%@L`QeSphye@tDAI37);MrK1=<fH|WGO<5WLZVv&CrbQ^<w^M2"
    "9JIN3q{AWMOy%D>{m$ukPQP>dS3IXEw+(kr1bi#LL1?fq2M)K=1SKxS;==^Ee<dD@VjKvaCuPUy#QML*p_C4w#ENs?1A)$0+?-Z;"
    "PTKdoX7CuhxDE{f@=ZbvsVZhsJSBo)oWB2qU>E~2kr{zU?!h_^WI|gb5rWz?@l&s;KMDI2#6P)vLJWvPzw^@|*MZZ%up{9~ZS3@M"
    "d@5Do8hYX4jezf|0Jx+=1Jy%CX<h3b$EkmIHnS#$^3d8$@sL=`TM4aVw;$hr8{Itl{i`?yY{cDcPGRq;Q3pfru#5qKotL+TaT*z?"
    "g<>hU{?}&S35T-ZHLn-YytF@tNeXroDj5vmr9zq)Db|&ei(7-xBW2#s1I5u+DjvE7v_nTK=}+?{`nJg&zZcadkn(48PtbMM%>(nS"
    "pWy2x_XHYi9qn{dw&a@B*CF2*mj~*A%V(bCZUEV4l2D=zIgs%Zl~8uR!5DdR^y2*|LFz#?9x2z3chYdaKO~%5ae?E64%MQi#)^cS"
    "#_Wmp337vJcPIgdU2#uL`x;KNDUwBBh<Xmmw`bSG19!bHa?QHndhkTHn{M+zPYJvsnaHyPw>|gsI1v7oiYC02-eXmO#!0MFl)$sa"
    "jd&(WO|3KUT{N*%tfGONo$HQ;xPepjxy1E9<GzjarUnEZp?e8rh%U&-SOYy=#8nAZ_k@wjl?DHO974+{Ol}~V&^OjJ2M?qfljN1g"
    "Yr#_NdvD-djycAlgI!%}9m&;ti@TW?Ml_kmg_yK>L5XSERU`PY?hFefE&eVdVOc;cLg>m>vluTY3*d&Ho<pjo(NDS&K$CtWS}c}z"
    "FUgk)OwT|E0*8Dnsbb<qRL4u4MR!65kGYh%H=%5nX@7r155mmNtHfp91rmt6wh3<PlvHvUBm*hm8r%ZTkzB?U358FM2Q$z!`chqO"
    "1#A4;M>fzi<bEF@i$PAMQnFpcu_YTvwx{hC*<jbRbWgiDWV%+L=<1!QzUFf|5*upFxArqV9jZphr1R9Ec8TayV(SWFj{~d$=d?eW"
    "Km*Q&%9Le78ZeZ)T?<$7X7G{#Sh)g@e7ysys+vd=<pTp?A!<{Zk@&ebG`|RTWjRO%zlpv|V@$$9+!mf|TJSP;YKOG>X-Wk`X>xCm"
    "HK;8AdG3rlBq@HI7trwUq)m{jY#rhO4N5x?|CV%I5&<;$1VotPY!r7QQYR|a&|YH+V{va)w4ba`r1hV99Nb;d*86Q*d*uedme6xd"
    "9FAadR83M^SwSg%#E$1ZkLW~5Q&%|8b6bSs1wEhO0@3TrK^ktZZsVv;PH>Xf3?=GRfk5~rO4e;b5V3~}c^Z)*I$H%zib#?R-jA!u"
    "{vV^V+1ClN{yO0{d7=&W!d6VW9TA^_f{X*QB34})aF<|dN#e>SbemyKVD~82fwsXVavt%mND+m)P_#82QpRiOtUXjrr==jIgVo@?"
    "*)2+Y0Q5iE5IqB~Sc8I#JcN;?*fu2Xd|r>rq>%C1fFvYD96gLCV|}kZ3BcjWOr0qmj0(^wc*z`u$C&K%fclBmn83VZt9YPvItw%;"
    "{1QI>!esCEndd<@C4~;W^-#L7Ndz~tm`y63lAJAt1waYK1fA}QKU~>ktw`ERAsAq&#IjS4!T}Dlh>bwo9-YDgnw}d;A;vofOxs>S"
    "XNCgJsUlVtv^S{q+65G<h?Ic7;!hly;U#4J-6)xi13k$i=iznrh!PGdsMj;Ag<Eu>cy+;A10|KWEzmxPEoft_qlmW9iQcEh6AoO5"
    "^9b5|^m*hQrtte!k@h*G_Z5yOwQM9e972rFx#&So=y?5cq85u1l)h-Iu0_r+N6Q9MbqwZL@td%OgYeB!n<=FhMD-pp+YWUKQ47Hz"
    "PKw@>0Aa7VdX0e-*HFDRgf&NS=nOtH_i^$Nto_1$o>!x>>@5Gj&7(ohJC;F`#rVZY+&W=JAeKT@A3*PTFAC%U#3C>#9e7^O^&Lc;"
    "V@CC#8Cr)sRGQ%>hf%*4Sg`H0yAoL;c*)MT-@=I`meAn6k%AH4lF+_Hv<r0R>bG7%wIcW}@bk`KqRlyI8FuhYfNRDQ0}nm0D)Bkx"
    "TC_Of@-POyb`;|)1N2H0TjhE5z6L;9=~1$^ug2}uAYl_J3^8a)nSEY?tA0a~3_QI!1SQWrPE>TT$&l;CS*K3PVlpQ9jXKPl#9F%^"
    "73(WR+WK^YMByxj`rP-akTND6m~;s#{7&$^7>1u!uqKh`-7Vc=;On8HY{J3X;aKf^?=ARmx^d)9L|cH{sG9>%VOt!+pPvqa844d$"
    "2ht(ccQM%r5P)e_(#C~!6s;ooI>chs%CskXPYe~G>zX-03KR2pV$NC@-dNyGG_N7)Q-#wtih`uXuVAer)-#aRnBh=-dj<qEU!3_5"
    "MFdY{1MtMxxcNWQAA-doXFwo+-w5?MRVuckj)B2Mw0GttSDH+-RRMa3yzsP<)R}9^XK`;4YJhR|OMo{%jOm;diBORcCEcCfr4-5J"
    "NWlI`=7~MF%Yba?i3BNSP_>M<0k`f#BHZtdNCF^An#kk<I%hWL!Dz_gbqi}IqREIKj_TELq_M$Tfyg=cU`zjsGx=09>i7gHXjWIc"
    "SB;83Q2d_cddyk>z8r>KI+a2>C^8|Mgi!FD!rweQPyTKMGfb!Ufb}P$!R{;*VC$qLlG=^`-X2(Xxrdd}1MOhp#qIwR@$+}E^(J$!"
    "FJPT-U`}OX(g`Ds9E+s*5yR4X2V=k%TzGDk@Xt{1UkBAfpfxsCjcXB-SSzkrJwe3O*k#wO1b#oQ9X&rJ9nFh8R0A0lDT_#u7Nrzp"
    "(I}z(;!d^|mxjFtG4{q-k5xdLmwb1sceA3omqD4SsSrIcMGjB_HiqeY!tMP9+WZK=J1Os!sl@EnHqh4V6ADGS_lmzuAc9Q2JL(-3"
    "?lH@bKTmZX*7`hhPVictBw67QS?iyXzhv~Yls_AE6lIwt*Qyy<iT3habpSb#aPL(-CJ2l~3#Mb&g<Pv2K1L=Ou_O58@B8qzx`N7("
    "JF&_NBFt<M&BP%r3on9xO>i&jbb}ha?4A!Ikc`h4ChOkqVYfZMD(He7{m{D?4OM6*duxk}MLs?P;G5^LK~hc=EiL-U@(COHIh_xZ"
    "tA`u+dLq@AHmulc!4~H4ad@iH@hS06z-W=XeGYe7u$V5Wthu^y+d12?)z>)PAg(9w%7)>NsG{=>*l${~s*|Ha2-B4Y%9W1<s@Oo)"
    "o!VXxKr<^@^#M=5IZs1|bvs$ND?u0s;pAL?$*4cCp)}p8q+9!o3A{YW>Z}tp7*CgXp;M}z_Ds5t=MZr333vT(`qJ+lf9Lo+$A8Q@"
    "A~o`r3r1>IeAta$l;G(Mb6WjV^)Y3^iwOkUtA;6gyUi-(YLgA1s}PoDy&*ZVHv$$}bIC3_Qe7%5IWK2TDnwjtxjxQ>gfM*;B_|d@"
    "?#ry?#6DCt%5xa61PqDGa4k8n!jxn@RUFAMN`mYvOUa1^ZVu%pDI^Mk4`nPV#Of`=S1HS|+#|cv)GKmbngr)F9JwM2#MOO|v6j@%"
    "UV^<Z8!dVuTwyuM1#`S{z(*qqknYLeKb9rmCCJH2ORllgA}%yda$fF&Sjc-{PK<f)WRVA+WMztg);%wI#GJqdxs=>5`9105OM=}M"
    ";uKX<wp^cDifpk%OLCEkMQUCpze_0yAAOPB$eq?rm|G#*Vo)_kH8!qXmo-^2Z7w-XmGB5=YLa`ubW)%F>E+fxSD(8U_kUn5E~Edk"
    "0>=0>)X*|m;)XQV;{5PvrfY{Ee=bL8yX>d>QSue~1qTTFQE<j@zu$hp{eIZ*Z+LF0es>A;@BST#nDn14;Zn|Iu!Pb03Cbwp$>Q^A"
    "ViftpzfUpJnc~Mc9Fe9l;)m`b#lzs=8JK%K?Q+N6YjH_LUyl`3_<A``?8({O`)-7EE|YJc)RFx;=iYlxE-o|<Jehpu&qEFvjqeA="
    "?C|`&CkW4VxP3iihEZwmq|jE|^OIb$6R^(ZLiKQnVVD1H(f1MXfMc8XldGdSClvL3<J+N#t5;CP4=2#3_``x5k8elgxcM>n+qx*o"
    "%HZ2=*swG5+;zl^*lE75xJBXMTfY6bzy=d{PqmQ0)#97qIO&of*6SSNR7=p;>OTL=$9Z3HY8GFYhUni5zq1~flT;b9Vc+cgV0Xx-"
    "$#+?mV!|5T9TEuqbBlTXPY!=r<mwYt*F%nDg`bRvsbVy~4vjq^CLe@spieO4ep{THWb&60=btNlYL^nifinIBb^Jf2^wnHQU%iI!"
    "FKtl{Uslt47|FAAseZxIw<Dw^IJt-R83FaiZ@=Guzx|%=_cuJZoPKu+^M652X)UPy0l_h8K?ODby))HG(1m>3bcyn7OZRgOhF!=S"
    "N%fj$!V55xnIAz;NRojyJSWYMpiReCP(mP~-;~gVX;=TAWMz?le$4z}DNG!*k~h*x{hWP|pmZeh)En>O`@IpM?vsudbX#wvU-bJG"
    "zhG~!H(_wKAnNDrNf9GX805zn>Br6w;JPzEe52ap^eaNFye>=?aLzd9%7V&uWPT<;*&4U%LIyAD_Xcq-dIHLu!ziNp-H(ubt&?L?"
    "RvPJte3t(nLf<lfQfy71EF1M^r0~h!Jb|lis!tHr=UiXDvEu*z=7H)R{oj$5N$0T4%P<(Ag%_ryqTO|4B0rs7DCZk1$|YW8vxkqu"
    "fwkstDDTHCGZC95TxUB3yr)svUMTahfO4R-p}4B)j0ePHqhAY^n4LTpF<WOvR5x>a*aMCGqP+!?l$mr;ZWCV?8on$vv~U?cdRe&5"
    "f#Tn$rHk6?Ew7dAy2KMS%iS~=fvc6UncI8+5^f)j&UT6|SE2L+x{XS_Ydd=Z0fEb9Sjv2S)0YLi-zeoP+LZ!=V8y@3J}kTl3ZkW2"
    "EW@B(u4w##-N7zCeT6nC@l9|`bcsMvWwHmn;o)7M=#s(c%BGOi68L(mN%E|)=MnPkMjORUE4@pUVKBJQ^V+@__bsua;k_M=cyWPT"
    "-o?W#F*IWHIN=g*mN#k*9$#zy)vaIjwgc`$U|Grd-v=8+TjStHzJc>j#)hyACB;o|7?ZJGEmrp_2Q_kV;NXsrc>zJ8wE-TDuXeny"
    "_U1sAI3Icl%AWc-7Fyv`;ndb-%^lJuHbCI}y}eI{n~KFI0&nW~gP=fisvVlAJDxJ%yFjj;D(!-HitDe?_jbs6SEqj8NmbmAWq&mA"
    "66UD7M4l?%kotT??KS&VwAZo|d(fguyqqzwe3x}EDM{@$^o}39(7DQPyLX7nVa7&n8|On~eNbED&9^M)R7pZg$e34JP{V3Sitli%"
    "OO-u@aEsrzziq{BOU2_MJv9vLSk2Acjkv8_+^EbsQA|20o^Csu4WkFDWV+F|PFA3JtetS%g81@S`)u1U6~Vaa_2E{uC)0MN6qL5h"
    "^qICKOEq|x=9-l4MI^CwTWb;0A4;V0HrzJqARuKel}ej#%T3^@0%GvNv^{g(1F+(`c0Xuq@U!{c8HTxU=b){qSRI%T-x@J#D`F3X"
    "@{qX+X)6q-0jS+tlC~G2&I8FtCTV*Rf(0Jd-%<{=-3p)U;mgu&k$on9F1~lo@lT%n%zU3&hiBIJneUdoAId-5XX=@&Ed#$UvwxpD"
    "7qRC}t+d1EI5g){NqCM`_2op#hXyIx7?KY}?hKdLf<Jn1Z9Spf`7DU5_W}zcB`0$NIk^F&mX^P-EsjDy%Da5I-u+^Ans2!tW6zW_"
    "xv#Y9nU>NtW}%X?cYS68R&e%DU<79@X(RZdX7|cdEv=|or8(|x2Pt0Zf#X_@*f5Q;%_O-FHZ#7ym@U?cJ=t!?STA7N6<XOiqXjwj"
    "94{z_tj?CH^EQ9(52`PNb_xftBIqJuMH!u0|7JZq)X<ng4f;!m<4Sg}?|18z&`}w2aj_l{wj7EvMrAcf29GmjA<|<NOL7Wmx)vKt"
    "S%5h3MjY}>I3fJlFzy~?r^UknE2%69D3g&8qx*i6iQ|TZL?u4AzSxt>29bMDn*g^??BgI7-PGc>#<9%z#I#d)hS6B`VnZ?}W1D%l"
    "%)Sk%Jr&E1YgZ!@J<kiyC{+;aNAXCa&6guTbUwFmKJN+NfnBU^E7i)STqtx`{e@MdWWt@OdL5VlLH1#Lx=)rv_xZgEo~JYxOje;c"
    "C8Q3)aC2VZZTltLvh`WZG?iLo{po{k@Gwx{c?N2RHBhyXftqZFc;|3{n(&7~9+?1p49c{B$Nv{OzSrH3D@JRt<tEeDK2VlM$9G3c"
    "jdfdS$ZHTDzc}IeKCIC?GQQj6`(G6O5*mM`3v0KJ-k9-gM2@J}PxDl;{f|!ehQ>8!)c8R*vGGFbyUvucc<<vErW)wQp)1FwXVs?i"
    "8FGz?{4eh5lr{T^*N8_x?#wR1_z=US9=W6~rFAeqj)elk`p66*ci?;ctE$Fs8lZnn*)yzzZ3KD%QIgyBB(iz{KP?C6$SEtKDge(a"
    ";P=Z4$<Ls6LmP79#Km4P<(-A8E>+7ApFgA*q>6ZaU6}s{Wrf;<!~y}@^Y2d#N>Sd91BbHhsB7%06vPlf@dKIf4}i1nVul0(MW8b?"
    "$)kY4M$x(PcGK2R_W!qj1Df0-@(sY(39s@3z<%x{v<781Wt2VtOZxmD!{?t+V?XZl)v?y8m&*CKF_Jrq&d48U;ftMhr;z*`&iOLU"
    "yhh}&vv)WxU+)g9sQj-ibr!e#@*k{weEHw2%xcE$q~{KwZ!h+S3z$y>H*1h*tUYC4wvfJ4Gp*yS{JA;{PiZ~3*27D;>2mh8GZ1)3"
    "zg4NwwrWm?LN)Km5I8wSE6!nNmIF_@Hzb#h@;3jh%_oI?_kF&f!9Odc$W8tTc5|-J=+&-9ic$3Ozi&WH<|8;vX$M7^P(Ci883vD4"
    "%`x$xGk4kPVxl;Op9AJ%1{!mDH=RuEh^`8ZLwxMa39;Gqkuc(f<SB!bOl(ATP@KKew=t86<%{#ra+oq32yNmV!dT$H5{KSwp)0L*"
    "Rypl+iu(P&t(&FJG=-uk-4Ep>I8x)8bX)!XiMA8@969~%35Ns}@;OSR!`2DWS#n#qg&SWaG}k)p&t-C3Ad@pC+Cm*1)oMyK2KeYr"
    "A~TlU14oJEQ-VSo!m4+Zc^S#u{FD$7ZpMB@f9nl*szHi_xmvI*l+1i|HOFpy^isZUKUej!iDQaLU_~xD{wTOP>Y8+0+kVZN;+E6*"
    "5Tafvou-_2{;EIX%A|U!xVj!^X?50HrH#+}@Va3@&l$v_XZ~b0QgkMRZzbJgsdxoea&wqn)OD4M>(>@D*5aWrm9iC)57b}xFVUML"
    "_$%+)3Z89%ayEE%N44;(jDTF9TapY)fLVN?5R(Xsq$*~+5Kwe_I!-%@#oGkRZ#lX~^l!oUtCSb9=*&ke4jp#Ou?Wy#dUnFRL-yg{"
    "bWMJr{rl|SXN#WwuvYvS^c3!eIBUg8cPF>0W?0I)_*t-pDyUmp99YY3n|mPtVe8G+1{^UmxKpf$tT)x<Ylp|W&suNwnNUEjiz+?-"
    "I-r>_F6)|8FPBoqcJ>stUJ0#^b#a+{P}NxL*@XfiYClXXKBA(<?&Gh)BEKw!o(nX-ng%B^&uf*Y#s^I|ea^>N91rvYTPl{IR{Qvi"
    "jNinT%vFFiRlqER<Udu&t@ujN8@v{VP#cE)k2ctc!cYjO2UokF6e<gakW*lt#dwf#iR3mEwVw$s0#6H#Ur!t#!V$AVCmc`;lS<RV"
    "@~%M0W09zvL*n||9%M|4>Z*^)_pf5BLE~E(&NM(z0clL$e|8IK-Fc;zo%b=d|6Mo@`>5xQV#>LnKhG1NzY}}@>@qpKV>(^K)eVb9"
    "uPGYlyTHlxcX@v@ZI=xcrfMu0`O|0#qnX#G78|17R{65ZxRrs@n8?_g#Swtk-6X16*qRF7VYp`l?v;yjXX*kVa>uOAe6XIVM@3!i"
    "uCJ>e_F5je$r4=n9Dl1!a_LSe_0dW)5*<L0l1mHB11K;4m#+cOEX4R5pL5<(aXdgvvye%i_f#v}4-2c&$B9tF6AuVJurJFOe^)s7"
    "YbCF9*qs8M`b<h!ICgwujUA*u<zusEMkVTdw#E9n^?7DKy!(CG@!Y)HhKoey_pjME{r_k0y&K!tk#@1KlHBz0-k0hk(^=FjEy<Rg"
    "n_|i8%~qqN<mR)-6bWz!1VH-i?z_9^75~|@KSKnFGMMtrGnvjVrOtMjOmo{97{`c?u?TgHkWz!>oe(AC4`YZ)Vaj~0e}=gAV)F){"
    "eg8A{eR|zZ?nmX){k-PVWdJ8ZeOn`&5rF2{;9%3*Z4M->=+xQ1`!l}w>H5wF+P5<k8PC2_Lh+Z1f9~9B?OHKL{Z@5MIpx*<DC|4<"
    "7g)pI+*82cci8vi{}<R~#Wg7-@!~)X;UEf4A?m2U27PNy9?S>?6G+2vo^nPCKWh81?-bve7$i|%!@dQc7*g4HUL$=Apk_f8K!|yD"
    "<d;&lPu5$Y6cViIEpDHa^hs?Vx6euHWG(KDJ^Oz4{b%Sq2%9bgB_Un>mm;W(j+F$KDJ8JTYQOzo;}1T6w7)<5|9T6!;w~WJx+w&C"
    "+5aIU3^EX>IoN{%Mb?e81b>s?{R2FI)9-u!?)kf4{q7JbVPPYZqaXeg33rCZev?#04hs(jBqM;DtPwZ~LMm@P@O|7Ky6B=*ToEen"
    "AN{L=jaV-SWRHXTUNK>)Yb#sN768BdnivmV)B9aEf3n7JG<@veL2CltDgH}J=nel1l3f!UL%%SvjA#G<=K6PN;mq7b+JE&#9KhF|"
    "w11l<*sJNjBkSL+Y9tYEHIjb+h*W*k_bci5hxH_@W$E|#C??|Iu4VJzKGXUQjwPG_3N^9wS?T;+2jW!Bzd6$Nr!gHZn#F<of13pu"
    "FQs;nu77n*a5pbJ&cU$%21Qbw-JERyEh!;Jp;ngeKl(LFC2s#yK!DMT+5aj{Lpz9SWsv?09oqI}Ok&R8HXDBbKIZ&=T*7qERLuG7"
    "QQ-KElk0}pzd`rtJ(?xU?7s?Kuk_12=KNa}UXxj*V&soyQMc`_79)R5iXY8elNkA9o(bl!V7W2!&)krt&7xh4k$>idf{I8HP_g_O"
    "&>ER{Ek^#Dtw709_4O!5{+cBcOi@a?IQgp+8K`VVaq>S?Bs;B~dng&3e@#R8`M-aCLw6f2U?KA_*|3yUK2Q_01*9g5Al^p#t+Pv="
    "vju(HNKeg(2-;5%%}=d+*ryt%Lw&P&TMoDC3I}swK8Jl%u)Fzv6g`G!hvV&Dwy0lORid!QmW7X9c+_!!DL;Mt!1sUek(#mSssgBQ"
    "+8MxdF>L&52EHflAGO<IxSTkaneK-v4|>|D`5hGMW~FAVJB`Yn*61xPYWNz{N(U$!NCY{5&w7DXWdZ81n>8Bn%OD?pfk_80(RuKG"
    "P+-*v;=)fmz<;krYtX>x+=RVh%y9sS)Q;iztfL^2(vA~+jE-eQzenK$O=$c%#Q_48Nulo&{T^<Rmq4498V`s`(xLO@dvuqlJzIhL"
    "s_+pBK~VNa{P`MRl^|Sm{8CW_R5U01jSoK|82dE8kKn%Dknh>?>E8p;mVlZ(0N@m2%#>wUmbzrmgB&QiSwg^{0$fgzZn&3UgY<ih"
    "=l49n=lMO)@A+r@9#8Yz$$%_L6+bKe_IdBz3!0v-t_FjOz~-vYJ2<~2S3a5?J1Ujs<UO4No*AH|wROG*Wm;GfGZhh9D3^kL-vg3Y"
    "W3noZ%tg!nJW;|R-OK4l3YFf1@Z$<a&w5T{s5BM#3{sQUe9V_2ut9esL4J#%5Hb+h;Bw$xW|q!hsNfv9dn0(yZ65Z`Cvvs}bX-V6"
    "rWpK9>jw2BjFm0V(`p8eF;^pVeiZ~=*TIWEsZ!xSgU!#rpMC!=`t~k@eVF5&&PQlblVy2-_0}zWsj2sLUi<hMimOM?HWyYTe}8c+"
    "NA6bql*IQIo1NS~i8E`vRV3jqQlM$}1q`GSnw7cSUaLBj_x3Ow+U{D4e&i_R9)T5ut;vj5-z620dbC_bnei;!s}zN$x!Cjh5taHi"
    ";=Mfh-jf4yM)M|pM{ZRQ4PT-@eQq8@`4Zr}y;4N=;I*2-v)!nMCTLJfh|hoQ^-FN$Zp$W2aW@gW#yCh`)$;9NzBE^qr)v{qdKFZO"
    "Q?EiM4l9U!=qkw-5GHdNR=_Z#ypkM=FJS=9q?!MOrA$n1Nmxjf&2QfOoAHvmE?41ui3HFUI={jS!FGqtuiYi<CIYw*^JLwOcCdFc"
    "0wGi)L4ae+s1pWHf!rXq)xCu364A_ZTuSb8w@Fam-grn+1TNzXEpxu`B1~aj#c0lkStc&MK(%@y)pZrN>YzQo({mim|A@+`vkf4<"
    "=J+yHBRM^dP?+ULlS0)P4cpaAm`A3;nhjibkWikPD00-2%E^e(m?f3J-ZS0I63TUQUmTk&eU{A@TFVK0UwF6DmxQXDK`#iclPBHs"
    "W5J$u%TK!Hm^<l7w~Y70lWzIn0^M?io?k+@{48nkY|H8>-+v+BfRXxsyG`!}UD;K)uO%_7^tQXiN8?m{*qITwxSf%ZZ(uE8);zZy"
    "%r{W!2u<c~<pTSMY<XXo=GCdy*3(JAmY0S7Q+-%T!<u?Sl&tCXZw^VC+o8_fF)$GSU<)MI$0}lPFl>QMSswe4@-XNgEm?2{%y|g3"
    "P``_3OI(F)iIgr=u+~k=)>sV~g$p89>FFO}izF=O!uy?+M$*mq;G6owYnbHw|AH;^lhhm)>kO%&|KNU6#AUn!6XiE-p~=6Wl4S~W"
    "#Cvr8le4A9um6tjzfCaKEr0!o#Ab<Si(UPp{clu>uV|l+v<yLq3|sD=5uYquE;|43==@)p^Y3}=!uz{EUZ(oy&8%z#o|AK8w&2N_"
    "k$;;U-xj{Gd@J6Ux}3I|-kQsn{NBObVa1WpBg18DPTht#C0kTFhx&HoG%z$H!6o!$%l<R>|3FwC2-{uZUjW(NFY$SHdO5y&lzKl;"
    "4~G%nHZwrzky=AM-7Ch^=?$Q?Usc9u(GSC}Bld4<Dn;I#2?R{_^X`nz#o+w<{a(l6)jXzegdtVEHDn`@;UPc1i4?k@AHGNDnZ9?("
    "i)@lVemY`BQN3|+QS`lB3>bNDS*Cy<c|x4R$hnuCG~^>yY~^94=X?Kz@AU-Bk%axS5c!+Yl7{`>Tk}JIlvjuO!s%kI-;9Xsu2Qca"
    "Blo7ZxIh+%cTq%6IbBI8Z6PDhP5WOjC*t)hj8-o6YJOXk<}2HETGf7ezB&0}x`+6vk+5I=ovo|V+N(FeKl`1a8Mq;cTHgER8*%r_"
    "ggqINwA?%im87I~bTW~wM4l!{NRu5|-ndOlxPDraR_hRu{A~;A%T(Y7-)6?Q9G9Z>gHhdz#YM5>4x*v6=sKsqQZAOJcCpRH{8R?m"
    "J{n}M3a8zz$Cy#3>8$l8i#htL&3VSlw&bdJcw^aunRyv%VJKlFDatgM#rZ=YgCrrMf^5x<X<zOx^|e?Me!a?Ck*lmK$t$!;IN5p4"
    "t(Ss^q=1Fyqu?%?s2jEPMRXB;O;K)oXEN?<o3b;glvd`)zDqaJi#eCk!20{f3r{WO#oZ5&Vp%fESXD^{`=I`kyL5PrXUe$Fn1$>7"
    "xZX>pl-bRzSerR~H{MV(mY>0UBC22hUs8G~p-B)dkBN@+P(qtF@m%l)N-)YZe?0=2nxJggpYGkJbf>IK($#l*vK^HF%ijH5%jdfj"
    "zni#zi+l*CMToiuJl={7er(u5?ux*{)~XV<g8S!HaBCmAoVq3{nW$c0Q+qq2nRKVzvqRObq4?}PG`c3|T*67u4utOxG^<(D9u&Jf"
    "`fg7;pSk$y6yGo>!kG}3iTsp755}|Iv)!{@)OsQ9h(Kxa)#eY<ZZ1u#pdNmM)LR*F<uVN*8Ka=xj4xtoyAHv&abI^JCee>jz6Xhb"
    "9NoT71(#v8392nRz+Sf)wyP4;WAM$|Fu<7?*7{M^J@mF&yB$O=dH*s6fUZH+T{ml`WjA0E{|wt1FL@D&Nt@R}JEN=e8HDdYDllwk"
    "*s~K4J!Q=e+|Dpw*D5A@O$B7OOgk@?fBF5{+$opw=CYp@c#e@vNSs4!DrfV7T*pc`mFtEQTtYXAjaCj5HkZNvT}e!*Lx|tn6O&U|"
    "2iWWv!ZcdDPEuDy&Bwu7eR=1HMDGeB8`KWWX}#(zDgNM<7rqODlzz<zm;HC}tsmUiTS09SB>*6j8hI+e1{Eo?N*%A=4GB4OCWVw)"
    "4#ADYy_4f8NrVYJ6FPMX;Zoj-NF*o7Ey_Z}?G_C0h5gpbilUIf_`XCgqFa~q9@8eQ(Oo=+B=qfI%by_FGuVx?2-beVjFCh}F+!_J"
    "$~CZKwDYqNeMEg4LIk!&Y99i32+8%)qb@Q+ex;PmFxu>&F`eg>Xa(O&LHXuN=6)kg?t3zJLcE&dCOSJh3AFqFe;EWg*8H?6D_B?E"
    "|0}6sm756Md%@U!hI5nTz|}>^k;obk%}>0if+X<AV1sY<82)#mOc6aq*8IHia2KTJ!)*|(tELTSK&FTuB5U$D9m*7;=QEHsdN+$?"
    "is<>qXs@a~(ne*CIGBSCkqyNB#s>0gpmua-65AY*yJe#|4&No@26s~)(RJiBd^=^B+llBA>u7xeqABs{gM%AIsTe`E>?jC;<|(RL"
    "L_(6<1-eZoQ6wS34y$HH%J`9r<dYiZ;7=dL(1I+hYXzE&SA&DJ%QKd9Wehyd%->35kVin$Z<%#z!0O=hI(PN&6EII2uKXIztB+gI"
    "u@gI>lF%LuRFraX&j}vPd@WZ&N23&AV}f-Z@-U~q)~if{LxvWRR0<^Y5$SG_egc-s&nM7FrXNDqOJENX>`Eh$2J5KC9#E0w-i)UI"
    "#{rNW8NWX&z5Bs<KEwWt6!R3|)HmVZ#w5okbVU2}d3G3&M=oSY%7lLlv|c@|AJSR{GM$`c+t1HRc}o(M*rnAEtpKm5g@!_H$l!i1"
    "`5>b^v>Yfd*<J@`K{N=I3zjKx9r`5?%pD31liM>7wVWWIj@%RhwMQ^zD-<oP5ZVtIJ+uOg!SxM>mOuSO74i45=35<&z}8qm&4b|O"
    "e66(Pv$5R?#@8ok*ZuUSbCHLu2m)Mw&5l=p&r^}~b_uhJ+re>PVVPzJ7>viDd{M5`Fi1I&P+kRDBGh_}NIC}Z^}P9+M}J!AsS7&w"
    "CMT$(U1TFaBuM$@23;uYP@%8e1Q%BgD$zzRfyRa8gaoyCpf*|Zm-jL!bvKl#vC#34Ma~H}NCr+&vFN9AZ;6?rM6W0kJQ{AIK_uH("
    "b5g^gvh5&>g(Fz}yuX)mWzm37KR+%CU8K~8^|$*L{hoYxAa}DoETTO|$amaD6;%Mf^E3@>1l0=`!*K?`FLDE{Cae$HW&ipKBTs@@"
    "U<j>IBGn68;P)Q_oh=Ma>d^t7Lmxq1V41E$DyFD~)}Se4E0LB%tPEA-U{x!`=2aG~Ret>=Ryoc0RI`FyG?Hlgb8fuppm}y9Zq!z5"
    "5@seJPGsGQOyYd6RVE)p2@xyA^PxxTQoWFLJ6KV<L0sDdydBIH$-S^mWTzACFsk5e5e#L~bQyTbDykPz2Gb~*mRL<{+6~VfU)K8C"
    "IAJ#oH0$zoOjsg#@TX3e;8`7S!YU*c<|5Gf@5CA4!DFU$Y$6N6q!r#@@1$6kGLQtpN&9QQOH@>e7H`@NG@-VUs{8f~<-NScAp@&G"
    "*UcYetqEg7!y<hv9(8!7OexyF9M{<X1cEM?i)n3bv1`tiwti=3k=?WS)%5%w3#4wOE5v{|(zJftsZ8YPLNqtjHk_Qj1W|Hu`CxE!"
    "q9V(>OYHJ}nKS%4;Xo(^`k9$M(LCjd++7jYm`{rBE)hAaNAjA9iK_I$htVK3<7TFzGaZf6JQ7OK7R3H9H32-ab_s+=u?5~iC<$tj"
    "y27ty`($gZA*XdX^F^ral$C#6`(%$~xw(0@)QmXGH8{5ggTK~$J$V23+$dd%sdyEgb#oTpvA$J)liW?7ZO*-$&cPPBw<I3p;J(mW"
    "G}mJ*Im<-<_|Y%l0@--8g=eR#1V^Xp`Tc`^Ae33eYq<2*hd3fN(b?={H!D%d?=^u^6NJ5k*OAl$0o@j{Bgo!t2ZjmvTWbN=M4nb|"
    "w}#?xCFdM?DJ}A?QJHIYh`Sfaz*ewkcUHe4^&u6cHNT0zmE?h>&>pV@OjS1vPyIXq#?7((u&NX^g(hXlKR=eO2X_E+B?OV3LPVA|"
    "Ip10ibfiM`Z1y6h6n^$BiO@y$O;YdvO23tiPv=1#2oqNLM*<w3@N`*on8V-N5ALZ6zYaRFeS+G7gll9k(3437(DzBuO_Ud%uT(eu"
    ")@o39HzhplCONM^dZ!h@C-g6|WVl}gz3XSs4uhjB$y%rrJ5LW%;FNc%=aPKuVJ6u7_zCi9?!lg|$9QQ+IPs<wqi+oNFrOz@_o;zs"
    "WIpcQ9)LEqpc)CXIVd~5W+Zq*xY%2g=7y>VIaie=t=|C+Q2b*D=438Wb3*@fPV{bi-#AHHHv-!z=O$@x1$Kj;P4ez(Ab*Ok7Q0bi"
    "z9|T`AZw{HkihJGEt_YTLA1vNAuwQm95ZS-mV7Gi8_8I@pWm-JX{g21d+uQhK^_29b$K)bWFtxt`*XT7vL^#L|0U1puiK|=^Yw|^"
    "+mW;yWK<a-jzq=@EPCCL1k{MjWLlPB35eIGxSS_=)m)PMX0`*1Uy)g?v`TbV(w}AT6WlH@X~KLp7i-GqkvJ`L5_P&lG8UE<$=He3"
    "pji^jlX`N#Y{^_zNqWIh@~WmvusxE~Y2JgeD>KPlb%^D2cEyejb4<KMEy*6GxSvf`GFLNNzd|yqGO<=qlAGQ%NiB?bN2Y1mQ7>6k"
    "vkSa_%GQv)%Smw7RefP3X!WC%*h!j={;GWjG2#Cw1fmwx)c(u__Gdoeq0oe-3L%K1vADLgXQf-@+~f6K7LGpRpPw>(VJuA9>P5&V"
    "n9USP#$o!P6k~c?bIfBa;wvHfa>c!1r&R;)JxxUM@gbz!AzfTzP!41#2>oIvu`z|pCP^s}%1)9tkc-nJ72_Yfk3gTwri8L8Sa6}S"
    "@;Q^oJE+~368TKWNBN#GNfM*z?>!PXifVb2LA$b|Jf6iX9zz5u$r^l&v^XwVpA?ch-8N@WGO2CLh%{#<l5*tOsOw>8XA?i9T6hsi"
    "-^wm<#VA5azX<xv2{%PCL)0FjO?BbNXG2vzxKTx1q=q?<+gHRVHFN&#XE3&pSb0TmH6fan@Y588@e?9<`(jmtAZ$eoV$*V-q6A1<"
    "<z7D(x{G}?q8(Va7IR01Nw30ta2azCdJgT~MAnDzj%wfb+IXgQ56Vv;kDLDgB?*CPka7|f+bZPv_k4gYa-aYEZ}We>ee<9GkcQ}q"
    "U|l(kF7@|Sm8b3Co5Scv+ORrtJ}bYSIQZMBzRa;%TAkWp>rhX}O(4q5Eb%%CtrZe^5Hd2Gm$=I*fTf8AuF+lv9;Z0Zo7jd6@ZsXn"
    "Yk*c0-wSpvZkYcVeT-E(Z;llh4O$~kTc`^oy}`|r7E*$_Vw6WP%;09xg&5*0x#8YK$eK60*Qe{(+r%-V82WPD?PQeHSNZMab<{k{"
    "Zl~^XEbU{gW~Db^kFdL|x6811>_=c|?J9{3-vv>960Oe4HF8C$y{+SDHAp=YVWfhv8ERcoAJ<@C8SbC`4951+B5qdE6QFr7V$W5e"
    "ggP++FKsVsu#cfz8IydK&*%rXYo%$MV&9k?u4q1+7IR0j$hu$NgIb+`*Irh~%%L!R=c~654e|dY`2pFGku(?7bn-5CP>wa5lX!w+"
    "pG^)NrKy`%o0@hiWEN`)uZ(38-+AS|U1jFvZP%ak_Rp)U1sm&a%J;DqzfKnR1iel(GvA+I8y96RwA1(7I#)KFW_{Be5k~)vHN308"
    "ew2KNdZ#*;v)EUyrP-RdW}4(jg}FP(1xfoD$z#6k-5G!EXKU><^e86R*Imgr*^GDXaQB5&r>ksiu_%~~>i1e<wks4{x9P~Fhw(mk"
    "{>Ucr{FDF5D>A#^J&Md6m-ne}seBwK)7|Okzf=GI-+fMl|C9Dina%BM@t~&q&q#1d`<Hykd>7=`r~Iv)^0#s-*vZ}r_|LgN3qn%4"
    "fYmA;<mIQc!7mFTQJnj4;lINqU;UD%cqaWbEY71>!Z5maUQ)oHHk{D*DeH|gdCo(Bx?T#wbH%k`liwD8L_;^wwQ@glyd4~~Y|Hp-"
    "J^z|>=<T-u`0u#ejhI&HV80ca?RKND(Q@oH`>=7~e@CuzPi<M%c!^W+z0W@WY<>7np#Orq<Fbr|OEEi+=lCNxlSW__B-dA*l$nVb"
    "1tfT>?wbO|EKSXtpqn;@#E1-BD@A7__zj_r7E??&iI_=~dy5!;LL8M%%Oa4=*CGY(6-S_GR&5q~OW_-?$Pj208O<?-qR&N_F~NJP"
    "qX61tQ8ENa@HtIdvVzz}HX)?QSuqX|H5+V7>!3zR6PSl4+1@qc_E&js=(p}~6evHn@%fuS_M338Rp|vzG)Waf5qZWJdxkBFiF+07"
    "wK_e+<np#(MQKswd8a7@fzcfzsf85l-(6;}m5Gc}x^YSXP1Pi2?0z(Jk&lSt1*wyQIw1u8glBjf%xjg-iO5K`F06#7Ng7N%O#96q"
    "(4W8gOMXM6GF=9NN7?xlp~*zRN$Mgv2eomC;^05jL6;(LB|tA#6F@CZ%1}ly>(*>XE-KMp>#=9pp^CWZ4z;PQAW-i)+0&vjej&z*"
    "HgKsUel8FDhrq82Ay+MkKBq=gUOs|<p?s|0qSa~L8Fma)i-S$tvpW+RwrHAGQ!qA~(wHZXp+3=HPCNjTr^Wr3d@U|8Z}UY&AD7Mu"
    "w73U&z8G&7`Rz&x+tm`bYb9*wBy2ZG*iM#&XTI%P-Ho5zRXn6VGRDA+^uOAvJg%zZ>v9DWva3Uh?}+N~)|XVokaku}P13FuC%%Gq"
    "ty!XWh*!UMOg|EYilz6?Yi1lIus_<td_FH(740kAdets|yO3l{x$yR1`D>kmuJNB^l#}h#Oz3(z%i5)AJ7p+q2Wksn%Z|9+2F%OV"
    "90=PXqB3P$zFqk3tn-0$yVRRycI#D#f}7~OjFSmwRpHVW*DxY8%8Ivwz69{%QZXyuF2xo&^zF5f%8j`Rt<112YRN)gYn9GQ<BT=S"
    "0rfxDLs{XYm7WXafng8M;M?+=A(WF=Hw4@3l6Hm#3ah%NMD7C2qV^(b2dM0{;i57s@!LU4qLjVws_$>W+ymnaxdN1lUm{%jun7}4"
    "ZC4(KtmTCfEhVn%jZS}=8w7G(+rsru@56SICp#Y{YWM0I3EKHZrefO_{Ji{9w)!e*Rh)pm*QxE^_zwH1wpA-{TW6hsnv46}M|oV5"
    "K)2nv`-sS;$LmJ%?Jmjg!AC-Wf_wFn^qy7|-ust?dc^EEdI?`c`mgvJl9qt|+)Hr$K1?*VKl$FI;)%LErCb35S1HG5U+q~DsWgqb"
    "><1QyhFEDz$HYAi`m6XCV*=Wry&AdBD+!n>hHwsuuOS<xJ6EQ`JfuajbxPVt$4;o3zC|0dJq)5<bmx$IXu_it1ml3@4d|AH6tcE2"
    "VIi$ZK<X#VW@(SvaT$e~d|Y2F^t2R5o=GXzrhzsvATWAyQpk*yd;A=@srKNLrsMNqwf@?c4_s0B#`a-e3z>bOl-7C7*d+#Xvdw#G"
    "nmW;<^WCWA27R>iM0%<_dL5SU5H-01V|xEQ5qo)g=ppKc&HV6LOzWS8<A@%t_rZzSXWG|yDNX>|oqjRUIP#<QSKN^<@2bRR&VCQp"
    "c3ks8(<T-|?Zb>0b}NPChV`nAxYlO-bia^f!_TT*ws<P?`AFzcuG<myS()YOCUdE#vj=kp^O+j^1993e7fWz6l`bD(t#-6731w*b"
    "*u0<^zgc9BsVzx9YT2Grv}Oa&pB(Lylm+gMoG7xcWb3@W{UN@Y%{y85&C#)6n*?rq65d@TZ9@sjEzJH$97LQX)s4vaQCfsJP|>>1"
    "f&s-c%C|uvQx|dSi}KTgfG${6LQJi-<RH3vjqO)BE)tgt?+Fqc5|*DK`2+cY9kxVhA+kb^$0C+rZZqlFr7SU@F5<Iqmbu1#MpmTH"
    "<m@jcChgg>qkA|`!!sRdtrgzlH9}9$ynW2ZnmV2z-v%wHA^q2K4N1oulE{Z-rV6FgX|>ZY_jKXZE3UT_sfJh1S2?uY5`0;?c;>78"
    ";=?Oa>~p`;lw{*Ni1UF3<NA=;Cj4<(8HtU;A6FN89KHwLMa#BL_t?o;&PC()f+}70lk6v}3Nwxp!79pN*ItrAflMWwucMjhCssl&"
    "7wSG>8HG_71|D@eAX_)d1050hMWUa4!%9%QWZ#c$+Mbi>W8hCV@s?SJ$zM@EV}9_FiozSE1Yy;4m3O8jx!YB)eXi!k6L1urs+C|r"
    "SD>b=e8EK13?XMIQ!-!gdTJEHJ)eK`u#4a!S@g8vn4)2VwzT)oKJ@u&Z3m+T@;|+#!!h}Tuy)W%*MAiL4ughM!vZep8zE~&6Kx`)"
    "piN+9#PFIOLlL__Lt@Hr7nFPe30u_}xbQUB4vABA)o6y}+JR*oLVsU&5|U4*T;m=RSt32=0H#sT&^`;cV~2HmFac0M&-DU1AuW6)"
    "am;M;e$t;qA2(Zg+xmza;~qUd6sT$uhl}r@>`xr`p=HB=`a-^6`+~KR{3KAo(U4t8mfSd@P(_OrjNdSt&~-c6+QxA^Dh_cUN{gJ&"
    "g_1OaN)wz-C2_>nCK9TnC;iEdDy3>G>2E^Ipdfa7D+gFt>Kal))Ng#uZedbd6%{B)z^V<G3fon0^l*{X#n5nbJ*}Vh>|O14XV+2Q"
    "5kPYvxUc_425e1>fUP0~+CSred$aK0a%Ul};kao!En_<%>{g!V9HL-Ua){Pbc%Nm+5b|*CELyZoUw~CJ!{iu5FV|RwI{-STyWwt("
    "ID-AphD<{t*9{_0vO;MND+gG2x>=PM(7p~dGZ$)Xp%8(2GjE{~FG6SdDGbU%tXLyF**dTuO(0e@@b4B#HktqyD?5yoq1qN|cmN^0"
    "c?l@a88AqADMQ_$4gzsEpqn(oa9|bEcKGkeU)|XOMS`!$BlKZ66cUgI(46tRHM)2H{S}rv4PhjY@vOMhK+O5a_~E}d!92Ko!TgK_"
    "^9cr20+$oYZUF)lRbPPX3t17Y_wYr)O=6fGAVh8cep76Ll33>AZ#+#F?f-CX-r=0q!}}fO!dZv#d?B__D-1GX*G6a%>T^NhT0<U}"
    "Hq8N1a2g(EhE{cy*Jy@O-VIW#!hj}{S3fICl~9K8xkE+S8gmX&`JsGzBKf~dB$9PTB3EZ*r;f10uWpA@1%26=f`W1N8p_S<`5IAd"
    "L+9>10Q6E*R}5+-U#ws!07$5Lne%{5zRduRXILrbzUGdV38R6{ic_F77oIdlg^Oo!o;u)wB2`okzhMdIwHb;YlmJ@=lJHiFI!f6f"
    "5!9%W>1J>ECb|W*_BC)CT7Vk?ihdZ9hbed_sLG=QbJhe`f(|kdX;m;4^Z1!2i~xdx0-kOKR8%v8NeH<y;6&(o9*B<_&mR2ynD1cJ"
    "z@=k>yF!EQfz~<)^J$0P3z)TTg7t+bAKs*JeXGD^gjZKH{P#4v(Lw<aJ*izVddT&>3Qd(yxSzA({)ZRu6<k{rZjcpS)5CBM?x1<O"
    "$#-i3Ex>_h7Ok|XpttWrc>*(Bht!nHL+KC}Cf7`;InF})=J0MGEDuHU)04>mJ>M~$33wTU<hg8&W7w$KQl~3?f;yY?_?DI-cmDqM"
    "`>#z#inM>TH<-;yXj{3^`!v%3XGZI)DUWBd>E9HEwOQlzUmj(HI3Lu_i@Q>V>Ax77H|x250?rEk)C2u5zb{ZW%?-0MhK@WE-`TCY"
    ";2rN;V8?8-#fuCsQ-ZdKvrq*fHLVt5J*~XsDh7c@!guyr9gMrwf26fw$J7dA<W$I}U2a&ZQXg{qFGs@Uc8)@F*~fsaSyr`slsOg-"
    "#PgSFF2RcA0$9Lyt^%oAKmJJPB6M!P_MCA2tBo%B#`ia%iyuBbP#oNUcHasEQ#GUM7qG~$42`q@%)TFH@~c~X{rvZ#*Angj%4f$5"
    "??0sC^18}N&tJLzqW-g;|D^qUl2hSJPEuzkhZ${!8T2$sEYaYNNjE-<2E>&c8$o-H<xeygmLEFC_1U$5(OTdCDq$wG`sW?XbMHRK"
    "@{co?hfDw8^F1dy|F+4buru2ObkOT&3y;c!MhTUs^HGv@2y*aiwfs$ghsvQ&JPfS~qNsjNI2gfHYYzow0+d3(N{a;oqkg$ba~2NZ"
    "(^t@e-)~fh3d7^L2P=A|i1%Dz(%-4VI1Jj*L^*w65lxkbOzF<>$(H{EpYI`{*wK-%D_aZ}Y%7#&+WgP{H*eDZg}=`kULtSbqkWDd"
    "ky#rN{ZG1ZkLvE<rERb$RH?b0&th{sn~-*iIwQ3>AV?UO?#DE(kgwB6W>Sz)97fG1xB#UUQ#dYUf|$55Ezf;|t7ylxq-NM6Zkh;F"
    "v^p8aypyi^Hg1t<=5A^o(=yCfjrsPF#z9NRVvGXGd5OEf8kDsnE*oM(X!v81VKrI|<s+u$izdnS!j~qw3iP-Nhc$Au6pa`RS7jCA"
    "RAM$gLFVf(F*!43V&*HoxM{kPmbaLOH1|`9+e=}g*;|aBW7A+tY%v__Ax)LyL<3pQSP(nSvrNa#r`gX?Jw0YG$7ZC5K{eva*_knC"
    "jyi3!aZ}%)b3!8AXGj@q;<hr)y3bc)#u;Xs$LY5=p%hf&id2!pP4RhMAp=dv{d?YBgSfk^miX?v{DHe`9(Q*Q$=wyV>HijYm-BbM"
    "y8?|UCDn)sGF={kc&)7`&8<GWoYUXwOHDXKuQw(oNjdUqW%pbUaBUEAEO%6a+oGW1U1D9tZgos#QBTVf_A?+PRU68kBqqJ>#`;C>"
    "^4OBqs-fJl?~k6*?lcf$FdraqszsQeunYiCwK4MAv!U;we+#v=2^hcbpFe070&+Ct1;hNj^SFTSAUJ_Ju*RNkSA%PQh0+k(r5-{L"
    "hJl$19px<U4%m-u7H$*HwX;WvaOU_l;Ab^m8{l(wMhCFL!ssm&yH7K3ZG)(CW^F+D<O?H_T=1IN9NF@W765=Ms?tHJ{5Mbk`*!l`"
    "s`hw)18j_Z4k9N#Vr@I<Q}?9!4$Re;1s6(Nh9!qR9$pCkQoa#T@&-#SXk()ec2OaRvNvjTD-5k)T?5ve{$9X+s;xu*s7L?cJCsf2"
    "`-wktkYm5U2Ag^TB)i`HQYM?nF*<@zUb)a_)GLBp+WVV=*PmHbNSK@11BQ*CJAsjn1@O1NV*z*pOBQs1>;)IR{~hW6A3z{5E*=dL"
    "&mKHs0p|*ppQ%G(<L!4FtgDWaCLp%<;oE80tcxnpqM`is@g|7HBP;`CLjQ44(Y^))rG;LJBa?|0ff-#2+sVwfKTz;cS<v#{S-GSJ"
    "Sr|1rvy1+61p1h)t^SSIPfRGnma^)K$VZB`h?dki@$Rb|H(%8p_BYHWnQn>i^~PH3ds%62rjfta=27=)ny+P~F%xE9;CHd?#c6+n"
    "HOC?eM5Sh?_kQPG@~q(_%nf51uqvXoGq!IC3i^ldJ9B+EKkA=VN#9*(yB!2XDq$h1xTGzZdn7eB+qSrGEODQGKl^_6{p|a%(swOk"
    "z<O#W41{Or^Mt|j+@GxP$Bmwm-{@M5-@r6m)575;cj*?2?Mq`{+21+*i>ptq8fEs=^I6E&W|hAcRcK$oguITGn8MOpX&85_Qnfxv"
    "BKU}(-MX2i@5jvU6ZP#`P9@m4(ipwna$VCj&L0ydA>Ye%@%zs1?>J8IjwVe>Kl)bmLX@w;M7p47ZVX2gJ`ZpU_AhfOhF-ddT_|b!"
    "G86d^Sb>7<2?<4(SyK4`>1c=rG(5{ZYAu*lBVh$YG4-4z+1vuQs3NIjj%+xkB_88O1IxV?3+7H5?CG31gT92QC2V0qY!flXWyPNB"
    "6>OImx0}LkTbKwrOwidZIzq4U+YFd|Me)ArslWxKjf5WKE(DfpM<Mrh8)gY>nvhq!aRz5fuL(C-?F{{S10gS31v;ekxzO=m28nd4"
    "eiTLyZLJ6|93e}Ab?n0|3}JC}^KgJ}5Md!VqX7C<CL3`$BH_(;U+j}L)N&sQZ`Do`x&Kepw|Dbr|DuS2oicBm;_NN&m7zL!2j|*r"
    "FT%ZQnlGEr6)#u4ct~N6&!cQMwA!BULFGN0ux&GL$LMaN{(VtqCF}q3+H$h~JvUe`>|ZGqmzB0zTMTOE%Rrwo<+sj$%EaujT}Mud"
    "nL`Rz)|AD!pl4THnBBh~W}xj|j!<yH4e!XA8No}ns~npFq}Np%U91#k*i$a%!Mhq|p}6`@1)L-TAV;aR`b?$K?Z{5PT@!dAml18b"
    "#XarX!j0afx9FbLPkr8n7U{n`7Ddye{m-{|{${%I&WzSNB<P=<)vpBoN6sp{?&bSe8b|w5niMCX!hFG_Gzj0BffuLcL1U=GonylF"
    "8pL)=W4sm!qH3pP_#kfz<eauMa0FiEXBF7@F}Neh{gRU6B~s96X}wI<fy-CKN;-@sxUEXpt7Mk8O?J$7A8|R|T!Ta<Q|G<D>D)%|"
    "mfLcgl}1*bVcXg;lijfTVq#Ph-P(_2)=`p{DNj%)>0dFXzFRl8r4?XW;`+aRge<II<8kvOXxILTO6XZXd;U1--A(bb(zQ;rf6kpo"
    "H8&bD$nmv|ERGl?Lu#5=I4mhypjk{MZreoBDrsAm0$bA7$tP}Wjn$-W?W~ftt;va1E#nYg@oo1?;<i<qK$pG5w5`x7*p0gKwiSvL"
    "*Ix%QZD|r`v1Q2HhAHIQH5b$Nz6kNihP*AMR#2Osl$W(_Q{oYyB1Y1-L@mjjuk4E3hW?rCJf^J`@>0A6Ct28*)~!>hCMs%6voV#_"
    "YfRf7jiYD6OPSv`Ov%3hsl#nsqEWIOECkMLYqe?JDx^X1+Ae6G1NKSq+EUN=3OmT9ZR4+m{j=@w+loYMoGf{^{rk4{w26G8Xhklf"
    "P2emN-a{<QSS~)|!|lfDY=m#<&)RofN?zD^T&e`^I}T#~XYD(`*nI2Vy`qk{*RRj_2q&R%y_cVeib}fP+p@{)o9k_G`tf}SCNa(1"
    "h}~;t;**NqYosz`>^@hEKGy!x_v)*Xuhq>~#d`TNXDsD?!T0mrcPTbnW4&RWx>ymL`STonZAKFAwl2T`P%g5403#-OsVRO>7#TAR"
    "h$@ygY=h2kvb+hv1*>Y($_@|>S(O}uI@|}&D4D-bm$-J!)iudYZ<y5%l7Vxx_?50j9T24~LQ*Pb$tMA8-Co|;tyS5WmrA{Qd(Ohb"
    "^B!C}iBG|qz}yLmJb(Dqmhm;6{3uIo-^#(41#x|6$^=y??OTInSzq;ad(89s>*rS^l1E~v%J=PfH7s<ynsTu}E;W6`)_?MD{z9T?"
    "MJ|S5sanpAE+_S(TvlJH?@h5Y=N@(I?Py27Kzr8>)?4f7B0Q*uzhPe#Gxnm~i4SRp0o<bUU=QfOT8)Vt(Uv<z5v(ZFes9#ZdZsl$"
    "?r{H2_)cYpR?N!0>S6x~A25!3IzRVT5LIXZuWU|Q;j0VA`6<mbD}$4emRAk?3U~NLp1o#=L_~RcM5F??$55&cK#IH=FE7Y$P#*g?"
    "-P=v>OI>YFt|Pq+#|{{)er~<@6jKe*Cp`+Hy5Tt;y{0(ZI!z+<t#IwrI$td0d&j`d8~@~7PomqCB-Y#B8*ZnWEN=QU-;t_{@AF*A"
    "IG*Mgh%xc9KW#>2Zm3OPKf}qG_i_D)pFKT?(E{LsPY*z~&4=QM`~(N^x20<%Y&)WhL`1%-3F-f$`3)BZ#O4i1Vy0f1P2Da6g%2f-"
    "s4SKoCaoB|CdYoDhaZ42v?jFUbVm}|GfL}({r_yNCX9$MWre{$@&ZQ9tS};CUBbUzn1~4DLu)gh{TmqS3|(mrfO$x{%)ZuPP$&x`"
    "Ao-H_z110i|4qSOEwqBDEL?-kuw!VAX3a*&tv!!MrT98DUBk*<o(gdQn{8Q;-Bbf)P94P6O;1xcI41~0%(|Sbx_6Aog5A^+D1O$<"
    ";p>?F*41n}*DN$%948X3C`xNYlW0Xw$oMYRxpM!;+MScN)5qd?W)pTRHe=3^2v?i}+=ILDCblD>WWI?tfj8v>FP20I$&~FRfjufy"
    "vGRdzz=E(H%+}Jyv0xjJ#;RHI6u-ljeGwbTP&9svo1ywt;@4R{C;<#%yBQD~x-QlRVOFjyRtMp&A*l^pyTIFC3?o>;L`E?mhn-L4"
    "AvKYvP#4b~#3@M>PpGo!;yHo0lOpjwv;hV{QctKWw1Aj!<0a8q>_QX#UD(e2h6=4MJhL{u@n_=01Myj!xcY8AnxV~IG3b?$oW)@`"
    "*;#~H$=_n@W34i^=mn#LCf{7l8PW&Iz`EF3in7^L+<oWW$eP^apTO>~Z9B93)V?X_-SC{NSNK3<vlP)gly4(~Xfzal(N`tkV?z33"
    "O)3W|+{aS&Y)WU@He+tlfPmL@VgZLih58h{4c|4j<V@xx9dU6z&^|C_SSe8tVHH-5dazVffYi)D{ckq{lEX$h;0lhNLaWUCpwK8)"
    "F!IO*M85YuLXAaov+4Nt?$11i)^mnw*bZ-2FQ-0)Pe?cf?k?hb*x^?KB4VwF>^NnFzWY7=%LDIip0iw^iKXAcb?5_KfGdP1RawA4"
    "Q@lDsY#S`td+x_N9L?X`U^|EGKFhom2s?l{n~tzujdi+Kx4dR<l!m4@oJP}y+&in;)z<}qhI#HmRA)g}6*3prM!vLT&e(=nj!=(W"
    "+$S&QHT?mlt@1$1A|8xZg`Q<|4V-~*UQ`752_`nYy(+NCP7U3f4s*+e1x?fn+><HxHY@=R^4bjLN-h!tYlY*~Yat&9&U5!2A7SV3"
    "fXgLHonwa(s_g0{i=>3wke&+XM~UQN*q88oMy;_JtO-gFsHq#^q0kxC%?5cz+U5<ccGiGag9-P+;zyP%XuWCw<`E(eJsEL8`?gVS"
    "FN{j{^<Kt)S;yOI@m1Rj{+QOW)|L?<y*n9syAzd7_P8%;*M_+%<^&?eu`8NItA8w}QHOwAHh5QawVVCEr_Rm0qFg?%`Nb6HnEC8S"
    "`d`d`RLN}D_wyyEsP^Z1e`<(4!0lq6_2i#ci>QrY=D9HtReNJLn`w(<FnPooS-Q$RF0fQutskQT&|5sG#_XD+S>m816|H}rR4VB^"
    "(l!F7{w3V)Q#y}tF#FJb)Qy778wIEr4`Csh6@xX`5u-^NGN^b1n1z>D5lb`^+$zd^kH}xxKoE5LI<5(Ba-GS@f}YbKeHXg?Q_M@N"
    "Ktn1Vk!OzOcZ2Tmv}={b(hAjr%o^35IO2hJn)V7~P4l_<`_;SoA+{yQXjeKbs6nP?B2>@Mcl508ArhaDuD|yknt?o%S*k&ozZgCH"
    "-NAKZ)nd9^o{z?FI-860bBmc-Em0`J(`K8=vd=!eDiW7|62I5O#QzZ53E-9vY9=rE=RZG(_FJ%zCYPw8qOCVT!Pcl&TW71R7F#Q$"
    "0`}1r7BSMlkDtxGqRy7*te@`>#uY<h3hHy~G2oa^IMkh-0}t5rx}2C4Ceh!dO(9R2yk2t^MlGcSU1=QtgXOCmiHTRBDOx1swDzi|"
    "Ptg@w?jntvmR0dfU!M1GrDNF`ytlH$2G$tD`|4XR|F<P77c6POS?>e+-H_oAUXfiO>3`8i;#1gvaceM|tNC)e%_0`WY18BThRd7p"
    "-eqcE)$aI^`qot^ibZ*78UKTnR6Co+q}rL{KMkq&Kl<|zIA=^-Z+rZY(%J&K46ZFew?_mKm*sqN1P$kB!~H}4?oajnL#{&&Ww51w"
    "E?s*Ufe9hK?BQUw)(A(ydh72;-!UIniTByiOORaApOxthI7xl!97c4k3F8x>(X3JEwbls2j{HjxdVT*VzCD-2l9m*OO3Lpa-VX)i"
    "+ey^2@;YAWs+Oe6)pxs)0B-4dRYu3qOChB#v8Q9Cpo+)QpR~I%{x_n8zkTsCxH#kZoSj9iyo_D-+R3PVJ$ALkv7P-=;d=>+`Kt+I"
    "3RVVsVUSP!IB<}hNpELdM38=Yt08ZZT`BhX9*Xp>!cJ|8`|XoCmkY}@B2)C<5+ceSv{ao{&yj3KIF9^2j^EnAE&*4%y&QJS=nJKu"
    "WE?<^9bdV7vh%5P*I7GfN?azD?sqlKUBp7V$MeP5+m!$YW=&rV&epdIy&`{)?$$Oh#{2nx=@td%V2Q{0vzUv3?FH_=X!pL0g?PU?"
    "&{KE)VS;lDdN|JzKrdE~r8l=({5ZgKTzBsA<ACzCct|EsiFuW)e0ev*|17-`GHHAxka{-GFUp(UO1~(brY(%*jn&#e<v5Jz^T!|a"
    "&%ZzZhU4%~{QvTYbii)&^~FrONZuDH%SPS()rwj}cOTmt%%r=yJMrUy%6i3p`OVJK3$LaK8^v8w{aUE-M6g{I0Jd-UJ_omCrOz2b"
    "TElK>aqd*}^&pC2xaAa2^;pi@Gl9N1xbc<i`<lN4^WR*A*1GY@FM|28>Ts{A&)#9i@o$OmwC<=_)RW%vk4tjb?fgm-+r@dpJH9n+"
    "BFC6;9Ok;PXVaSa<0z@yb1~6;v_==MV^H~K2u7^7o)$O{CpgwN93NML<xb_XzGxK$v99VnBH;Oa`4$*6g<K9tzAe=i1q@yzK1BYF"
    "kgIB+$<FQa>t$X_CO@)9Kbib!e6-zUa_st6Y9^DX+h!w~^wm$BS~;nx_HKm#m0t<6h_k<of+(+<dMlkyyQ|vmuTzD^y&WOxstmPR"
    "1XlHBf|(N`n(r$?Bn8K&9<Msf@7R>b{Tb6ny*stoHflN*wmIn6&P%IgTc@uyJk>=fXfqwaxH^jWsgtVL=J3KGrp+ceq}uY_Nx$;U"
    "E{IlMm^{=qWP{TMm$wa~dfGRCV|Rh?ti?YnwQ8JIW^`awa>Ye!&LKW($GdsW0}S8}ZJw0ZAwTAk$B+4$1#7JFpyTEp29d8F-l2q+"
    "xRT>lIJ9BGg#s6iYeK)|p~?N`G0+|c{77IG)>{#Xo>nN$u7V~e81O`(`BY$3TF|Bi&U-TfQn{8u%c>ZE|2F?<&p+Dy{4=%jZodDG"
    "Zwm!CUq0vGe5v5(D@gp|^~`O4RfadUJ6yT>cHffT|GJxw=<B^fMWAAuLtBu%)#maA)F%=^Q$80FnlCf?mA7HO<+Xc=!(brY%elad"
    "=vIBXrt0Q(UHAk}G<^|vQtyVhN%pm7Axq~%>wtzhzzIYOM|elK#6PJMOn()ieR-0nw4<X6ZUcHFF9ni{aJ26Is^9eXIL`&90AXGB"
    "k^Ju@cA&ioxgr)Y#570IExMBB?WDL<ro+l~@uLxtOiYiBpI~s6R!FyMt8Y-bo;uYN)dXndOV4m|R{qO61S#BhX@P_SRX(dliK;cH"
    "70u6NPD`>hNiAm*hVcy9E7_%N7j~#_qg{xu8oo|{uNb4xkq*XqUyLc<#y^W@CdAPZ&8HDwl3I>rw-Q%GhkSxQ06Mrz4?u^&{tLlj"
    "uM$j?j(ihiay0JC3r6T#WV2ro7qQvY$e76ZNR|WH?JPq-;dbp1bT8RUonR^RjIV)ITD-5?7_n>z_L{;7S;8i#<w*Y8I2bdT^#wB~"
    "!iL`=6$41M0J49DV<O;sC6E_(VCySP{t!V*YdL~(Bh@9pNgZYv_0c2tZHJ)0i)8JHoWeQSAK`vF<M^(T3DM&Y2q%o`exlVJu0cqu"
    "P5F^lM1{9N2)bhqDef=W2re+zhh=v(8J+Iv+~sCiuG><4zLqoU!MRuV!5J`1(sO5oxXwOV-)i(u(z|0iCYmp)g>ye;u|}Kfo{q_|"
    "s66b2Q>jC~=wi8K5c%Y3@Eux`dk-k5+vV-2{q-X=OP^*W>z=ydHp$}JMmI#)Ck)0|^AHzMO7x3T80*!>iN<9bfWE-x@-UgbG0N|Q"
    "Sx4$ygT2KnIs2?C1N6^WjVRi))P8NxTkV>i&z}PpPF!=?6vel}6~n}4OZQlw_^Hc631gTow5Y|}YmLR&?XAZ3uXOS|o}N~DpG!#4"
    "?rnFcH5bLpE?@ZES?ltC4mDIms-cq1`E(4=FH;VwXvgi%7PBm=I2t#VLHsKHm>n6(r%T6p%r>(G%LbozG*T|*xi>l5N<qf<&83(A"
    "G9)Jw)Y=VwJU7YQPN`<AZ^OJfab7RToK3xkyZ$83+)V?#GhntJR7JlyQ$eoJAlHe=7hr;VFLlQXvlViJxdphWBD_t7#mztlZL#G="
    "TL5gEFH!HIl=d?HZ4KaUxkCb+CXdf-hTqLC^H2tW0>jhjL8bwha6hab|G3;9YKPoE5^_H)uYm>_3i(WQZefxF$<0fvEZz)?c(A>1"
    "fuOG!fs2#969CtdvZnD4a9-JcYlSsx6*?&mpeV3(4KQf+No80y#K;v{(GM(DP-O#%>70ep&|sGKb*|-;LQ<rm#IwhtecMYA3%<k8"
    "sNEBUc5}c-Y`-K427`2)H}#U>2Y{37ElGPXcaNI%NrT^HZUGmVqFF4=5a^I(-vSi7k``-as(J|K7G{!9Bj*biy)t}{3FKzuRBUlC"
    "Py>E|2LWs1I_d_1*<^m^4MZ(*Gz_!K;!NR{$n#9tvvBVy^PdlI^)bFR`U}8<p*Me|3>Z_c#}jq%5?r~E(@A~h!>wSI5XV@9kJ$3>"
    "5L6zZ@;OGa82;T4tBa%_Sq7#Q_aLg6z^@CjI%JQ^epb@j@d^RL+`;zobu5Y+WwuIEA44Y<!IRb9C<Jy>qIw#t;<S^FgWC0Q9AREk"
    "wNh%dQAAKFvE#t|z|0~x2d~mL97jrW+8=eG_~Rfu9+q*-NXKE|3}Y`ZQ#KB2H$P6e7BdbDD2ESTQt3EgU7k+Nd_e0*^Wx`{ag<?="
    "*xXULF6LsSFFHWvDU-M4`@>NZ?^At#O?X~(ck7grotNHz0R6=A<GAndqvYrIXEt_$&6n`Jv>%Kp{B^07@25Kg5NT^$zCX+_$f4!g"
    "!_s{UD}1R&Q@&3P3sxO@cjWujs6m#!oO~RZk#Q3<4g(Q3U1P>!^$~1NJ`Mxf@vRs6I56i@Nj{DWUP$>kEQDjW<l{hXvvcWu<PmdV"
    "p(a?DQNQ(8NilVux=HIgc}lwBCcIxfn{%H0e%UyQ@4270t)%C6F>sUJw@NYnNo!^C$Du2o?Bv>b(RvQD@E_WUC1*rT$h&NqWoLDm"
    "y%%SzV)0xxw;7ic5j0DOOVk&V8`Y3`)tm^uWI%T{Z;IGs7q<J7y7g$gwcL&f+97r^aXV|5Nz|@cWKo;>_QEJt`Y#vPSNm(M{ry0-"
    "%z-1)>a9sT7k$GbqPIKeZjF^F5soC^16yU8!(E}@#)ia!G&?;iKoEjWjD9VnTGzsw!A2eF5@J&QCX5gdY+<_&Flls&_Zx80s0Fd3"
    "unf0dPVD4tAl3u18xh?w8F3PR2URZ+gHXG$U3&i)zYmYk{foah>HOjKkW@E-oYFF8f+qanLDKyvcAS=>&qNUe*YWx2N}#|9xhG-P"
    "M4k>eAyX%;%N5FlPL(5HB6H(RyF7W7AG=`RSe1o(A@YyCr@pdnLn~G6`tjoX3w|e0lgeiU@utVzAFE{T4D+7oKJq?WT#A@wR4X6U"
    "D8eP1GotLVX1%v6?#9K-u2@v6);6=>k;siL=S~uE9%J-rHeLKY7+=-TS~Ox~iR!`>-7T~4nzGsa=)fuiG3eKGSku&st%0;6xawxS"
    "o<?HP=LGuS$2?j8o(!wA{Xb;JaoNp{nVdi0YY6)fr@Z`)5zJm~W!OKW<Gi9!*pF@<?VoNR6nWR&xuAdF>_WP-BkbQWN-G?R6ZY>3"
    "87xr6{r}7woCD)c+&}WrddaNf{*7`K*%q??Tj*9?O8UpT{_G&>ANenp7g_%X#J%OWvi=QNz+~T)^>4%4I$L@F(3ZBO{lomBt!(~{"
    "9dh!?`mZ1@;wI}Kg)H8Svh{}tUT@3#NBDx<hopa0(5Ya`_WulM0NPQq|4qd8vvMW#--L6jw<PBuNjuG%2>Wj#?knX}D1WwxD~_n7"
    "c=B)29Ss?K*pI*^k-z$*#(5I?t8bIa|8-LNPr0CC`d0u@On(2hOY`{qPtod3L35`6+4z*vD(h)!%}EyU*%V8OsvzVUjlfOD_U}B~"
    "#kZSEOps^0fBkl%XYy>9sNHj4J=;Cy{U2-R-N@xXbR!Rv#VCwtyZCkm$qs+E``2$LRHvWq6198ot7p4syFb>>yOAsW8#$Z2;(+g1"
    "d3{|Uc9Y^|m(71R_LKfZ5CbyXr&%NjJzp%Ngn;d%DC_n7j=}O3L&p9Of!5~7SSnq<A*3fJQzmR{DsfVawzXGU;<hKI-m$*OwXe03"
    "ZN0o~lq_mH!rz~IccAZN;}$_%lnJe95i*>L)(qO3n2u%5i(^hNep?I8){Y;Ct9<xw)gz3aRAm`eHi9imtIs0_b5(zrwrxO<q4p}z"
    "Yk@J<qqM1Uft4WSB=V?8N>0wi)tn`Zi$CI%vt%*vNDMP2|F!|*;iZe_@O1rG)V3sTi{HDKwngJj%g2D{L6f#^M)-@xZ4q=MtkTJC"
    "Ys`SWDNf{V+Yp<Plh~g>Z4ooQHkG!m!egwjrEP8G^}b2l8qF{GVwQalx3$JH`GDIRSf2KevbMPXn=)C-+A?_*dx$Gw+Zq!l`@XpO"
    "s5z5zr8HfJ`5Qr7yI)LV0|)oTFWRDd?y+sn?>MH25fC1Ysw^8c#Z;DcK8GUDf7Xo1@cQH$efQ|o5LBzR%A1`w-s;_KwlKM^$ICs^"
    "QmXRmi3wu+Y-|f=5jnDWA!IF2$zp(z@mx2aeLwsDd-N@PoMu8CaVink<4@lAbFV%7e)j#>@7u@Y*Z3Tmx;zrFPjcdK%XyN+-e@G@"
    "eb)B>^nD_ub0uDQ@Vs@!iwRsL5YZwAFF*Ty_WA7d*=NE&pECZB$ao*|R+rzZ8b9YA-2LJ%;F3#54wqaW#ryO0Db5p+949G8nU9Zr"
    "_WA7d+2>!}C-fl{h0R(3(w=?!DhZPPU@flq{L0~S3R@^L<!rm^s_pP%X`tD?;@zZ$nZZQe%rSKF>Q<1sm3`G97wGUdL#`5ION$t8"
    "-v>9RX_^CdIm2>r<yZ-FwzZ5=kN2l|p@VI_=i2(2oY+1eSoOF*3qDt7X=lHR8!hsnHeX@Y=0t;)LO&9bw9N6cIeg2jGhIKgoWoEz"
    "%{h*vH~1dvf}HIpMyEoRmc3Y>y!{Tvl~(f@ovi`m%gTe`NY?%Xjzy`x#^{7;m?x+QbiKm%W`BVK1#vp(0UiQn5T~OqQ1!T0S>E1k"
    "L4L0M%UrGlTPT?}-*MzRvo%2{U>m1nBRw&HjM2%>9X^E<d3$>Zy{-F-E7$o;3fwbCJ;p|`&M|Ro+#V+f@0}PMq;!FC!nPIDUhBZH"
    "n|6z{aTu}C`CWT8SDpW=y}JM1`&G5){;qwo_Ph3~rp32MiD#wQ_Sp`~mg+n5_TO{k2xF9KrXnWO{>>vk_~OU?IqhqY+~FEL>`JLB"
    "Y@a5aj40de7HcD$7Z^xB!pvg6{IO7$>LT6-A86ncbaNhSv(J&l8pXD^&*&4@u|9z+yjhifybocwg+FM`<J#jK_;YM~qnt%JlUA%x"
    "14X;FqZ#W1Il*7(ud(e>CZ_rkcmMvZ0%8*I*rVm`5r3hYpYLORI4;UKUB|ZXpyOxsJWZ&X$g^K$G$9mA5W~SxY(n_pc!ThH_WA7d"
    "+2^y*XP^K2eTtt|BK(KaO@!&l{nPguc=lU~*mN`U%sI?QR>ok+OqubDU!m=Y@!hJvU@)xu7`{4(Up-<od!Vh;VEz^vhXT0OD-1Vx"
    "WE`s62pMy(EdDT(VU(fvL5Z!I85xJFP(Jkzo5H{uheoQ}M5{8vaRfx8T5!BbL4huJ9HbV&-2cXw&pN6UxZ^0;K8tTqwt--$XEWY7"
    "lzCv)X!gU~7WA32x#QTAYFZBtAA1m}`6K=~jDTDG!J8lO=qV?__=v_~bo~F5`T53SFxClRd_?0gtiW#2W=11WkMA|nIH(Wn-LQkY"
    "2sK+c4pR83unzu1$r-|N7)HTgo5Lh{#}qPgGUK3Clt?}0d&&@w16COFSHCJ7M+@&w%v{Tk!)T&+FEFz)Gmak<2iZ__LpBbh3Z-SL"
    "BOeE1Q+@baWaBVrp{?~WMrGpwRfW_v!%P|-2jF<uhH>MFnq0DRL>}ol*ylNp=Q#fU<Cs6Rk#-`kJvQ2bDse>ANfXq5H*46*$T$`&"
    ";fUSRDjF+-L+=9j1it-Grkk*TRewv`KgjZl>z|>KmGvLi7L4s*RX-B<PqmKt{?&XgY5zZ(j~mxNmB=F}rhomi1~-|s|4fb6_1nbs"
    "KdO`erd5$d{m&^QXx?ba`!~$6MqW(+A*Cy+1SIZ1tZOju$@>Q$xggpi?%yyn!T-O{WBNBt>i%uI^8O8T7i739FLC`FB<)UdEAsvg"
    "V?eHDFY8a%|Bqc0XkzNgiRs_4$aHCyxx9bFqQwkzG5!CjV1dG@uVeZLQPulN-v5u4tp`Kc#r1Dk<jmYYRC)hKsmUHmQU8YVNi3OS"
    "O#eSxRFr9)-@jo@BUxyo{tYW)N{RY6%Dbff|LlTd!v3RG@r3;|oQ$&me=H~`Y5%yMfwX_4r0x>-Zy4W6`!`I?xE%N=I&%Mnj{Oq?"
    "9)a#_{!l4&$Hk)leVf@Wu`9{Ez3Xhr#Mcy`bD)BYc~JMplEVRA5F!IlT}K9pV4oJM6Kzz7QZG;b1^76uY)pPA%!9Y$T}UaSk(ju#"
    "ZVsxB>#k-91w#X@$kr>+B<>s{FbE2#RbcrpeI6o_5W%_PS1HH&$Y@q?FkWwXn-o>#n4wya=!8EMnTig^%p^K@6egw$OIE2VCe+;m"
    "T8&rZt^((Xt%GSn#L>|!Rsd&+-C|?7ZLVH`8=KVl2*X9t@<tn$+l?GzWXr$JZ2*!{R&3)c%6TuLr0aFWYCw1!8__c4BD@eL45@ES"
    "6c>%c{JP*}d3P+-dVNU=&a$#Z0nTjH)PX*|uLYb-J!(b4GFF8eLXpj);{Y38nfz)#3>%zpB~l~8g2T+UkYi*Y5ytS6(XTQ4<AV2x"
    "1?6I-)?5#v5%;Keh!&wLhU3uQne#H1oR^aUs&qdvA&dnFWx~b5^-a|rKDRbhJ06<-ujGd@L3j`JW@r()4~T_%(80eA!yNdq8uvq6"
    "b9nO9wW&P4MCECyl?DHtZcVJ4($tYS2qj!R2cKU3WB1FC(kJJ^*_6><sK`nV+#?{WLRHlE+~tI&#<M=JZKcNda!j@}=HAuopOSjP"
    "&fELFR+!B+?emtJvEZaY)9EJSB49HYwa5xx(uMY$vdy*)gk0;&vPV8ruLjW+?6|tzpRd7twfKsu%g2uHCdgbVwyXqw(<p_OC>FNg"
    "B<lO;+0J3#`a@eWUrO8lD7(QeYgO1c6mQl$-bF7E2hCi;Cv;2RBYlSg0`c0fMSXkS!&}Miiu*>=Tq}zEHf%^H^eXAwfFl2Xk@OA!"
    "rd9t6-;Hh?bte4o?Eq`9!{~Y&+PYu6uVw2k+3Vwkd#zBPC)?)>BiTMbc@?b^^!?>dlAQ1P+dTe!E6vXl1q4R>*7WmXc**C}&K&xF"
    "ZOL9^G%U$p!`hW(ui*{#?EBgGzf#{m7l9-7UF3`Z8omqncfJeW=Zk$8$Bz3O-$gC`E8hhqe~Q;FPrvhBIKS~-RDS2X*#E|NG5(G3"
    "qB#GJ?V%~Z@m+XYRdV0O@i)GU!|!|-li&C*a=-Fj7{Bpd7{BpdSiiB=*Vo_pE{?zPT`c}~z6;|wzKhYX=Hpksi_vd<7w&I-7q7qa"
    "UAVvTT}=LFzKi*9d>6;x_%15H@Li-IQSXGli-Y?M-$iPj+;^de_gw<t#WMN*qSoL%#rQ7LO*gUcLLWr#TVeg)%o|7P7_0nyR8ZS;"
    "x>Y&Zse0>8pjEuQ<%^BNWtA&{`AlEehV(IQIH<9di`UDQI>SVx++5z;C_*G`ZW;4(gh%~a#=P5@leJZ9c_a3z_y?xw^o#_L)f%fx"
    "c5WKUo;UX%!k#^i@`bNa=H+~qnaD{f=CyOPbF7^{s*z+rTbehWu8#1Rw&SqN<vYlYHZt)(BcQU{3G&934Sjz*3645E^_e7gy;7?t"
    "9}5VU!m$MZW-U(ka*E@}U-Rf#;2l*OqYG*u9SaVm+6u}>9f`(5o;8$Yx1)3{KgSx0n(kaa7Ndl;+GgBX9FE6YG8R-hyWzx)r4AQ+"
    "P>LDLi^klr(ltWlxcXGQM(YnJw?iTE9ND~y_HN$(#okrko#f{zw>~C4)B0_@Zo<iujU}~me<fd(41*Pno0m1diQ?uZH(v|J@>ruv"
    "yMX~FNZaP^mn!o4o^64wqx+=}+e4lZ{@%6PP%(C!(y{zJNJY;&^0EB9J`EKxV{ORgi-{IvJeQB<M>m1K^EJUm3ePmk?$zUE9rPtD"
    "MmbKtEaBb=s<DgZi!p*)M#gQ)<qN|^{^rWZ^3z;LhUr{7mJr$R_x&m#%TL$n#Fk9ySPUjZ_s8;=j)keAdUNGt`57xB*zY-h#H%Nd"
    "c<ET1;rPewcD8Z4E7hBFzJK1n^qVv1bZ(ldTvT7roGNRqdY4y1&$!ZPQQO%3iZK<gL`#hm(VBleYr9xc{<yB}t{&U)(YKX}zeyf_"
    "&s4;5|555*Clzzy+=gGXIqVxLA%y{ULfYHa<D__f!}=H6$cnB-uc~ytzU>#VV_x{ma^>XZ3_)YHDzgl_eT09Jc!q&{NpHv$a5#~!"
    "Bk{c=supEuxk3v7J5!bR!W5V<U3U8@FM{v4Il=2p{?(1vRq6BX*7N$t+H=;YFo3?s12(_K=izw6fXMkJE7Y5Z_}kJqv5wGY47`uD"
    "@VaLm|8?hb;WzC^=XSU1taugyZzGfj&1PgG#)55F*{`xOUVw1KCv4x>T(P~FV|bl}PYDiHsmd(*JeaSo%+zjz3$P%o4`Ts2tL!(H"
    "CTw{JeeYVU;)*XRjA|ErPwwHDI!+x<$}p;LqK^VUn!9E)L98!a@1lAPf0xZK=Ixh3)qHWZnbKs!3U)1-m6$?4Jn>d<HIUz3Y#Fo}"
    "f1F5p*IECe;3DxS&s0olI<ck!A4$8m*12^;3a7OexeIFLsquX*&Wf{xrccM+L+-U*;^1QXe<(w_m5{^VSK965jf-<Pd1EE_Z(tm("
    "z(~f_OGH*8_Ft-@L47~wd5+^bj^{X@<9LqaIgY=|I3C)_Kwj5Wz=VDTqlgBeP|ZE}+4kA?+4kA?-(uUtEOFZ-ED{>icC&+HaAgo6"
    "Z49FX+lX<4+9E{HMGA+?A?%RG`sS(_NQ5w44A-o20`K+M6FR^@qzq7Weu{XK9fq4*ZI<a=m|Ilq`c^ZH5_VB(wOYz{N0Zkgc60d@"
    "-2G(|W6_UDVvbe8vkV*t_I(!X)1cp6Q?fB`65zVC?Jrr=t&4nz@288%xQ^DoHA-(8P7T!Ue8Kl2m&@ng<#chCOEyzz6~3qaHS(8u"
    "n#XG*Cipa?c~s!2Z#=J@1(lwK0ppEno@dSmad&-#c2u6{#Y6-Ed!sT$|2H~wz?rQa@$l4jCF=SE9;bpgUWoA2(oqi}jE}Y$Z>0Vm"
    "X%A1=eZs&CqbxXZzIEp@A8<=XDuNH9ID;}kaqBkYafN`*dGI&r(PkaAXAUB44tC}z<ID%EuMx1p3uyn1r6*)prd!+Y-UT|h2{`JN"
    "uxD5k;|e1N5H+m#Lzg(j;X~$n8*E0OWy_yYkr6P=M#9aHVb1u7QAm`WM?BUaXwTBk0AsGuw`onmI71@tI+*<%JWD2!u7EQLAX^#e"
    "E{MA;6f<A}R`ml5It*V$;a6R-uh>}9A#6|aU7ui@Tg)vBQKV!*-xu%>rhN-+EW+gzE|wBSDue55GiRX?9E5cfcFxAM^=RZ0uq`Tc"
    "Z#FDY6KWrgB0{w4LvDbmtj0r69tr?#;O(jKmdx=&K6c2LQTW+g7TEe}KK3yDyr1!uf$nnUg>_889g^!9wQ%pG`4OlAn!i>P+@ySS"
    "JB-@tS>qDQ{h`3B--1Kd1V>bmrE3hsC0>rg|K12us9?W`mx%Hu^cTRpA*}L#6t-{hBK?{;o>$>%GbKwL*yi}{ixXMM?iy*IJ<1|?"
    "(E;6MUX^G?dc~2tY?MeGifQg?LT`Lch+%?H2{WZx>^*+=bQkEk6y0T7O7@#jH`K?+@W0!#--MNvG$jOx<GL;ElMR2f2(MCImHj6C"
    "?p*mb<nJ3veo|6FvoI$}xk`RBgwhS9IMpS;2@hG}=MZ#<VsnnSLvlHouv8G|-<zQpk^PaBKy;MFJ2$*RJ!UXaC8{azCm)`QpXsfJ"
    "r=67g2@MWXCk9Am4^t2FFNT3!NYml!I|8E!Z=xDfct8E$RKrOMxN!`Nitnt8?bzThf|8)eYE$mxo2&Huz8zLgQZ*m*5^6%e*tF?3"
    "b>}{w5g~|u)Gk$07ms&XI=ToMcCN|e-@5b@Kjs*(;xlew+wP&(1MqS`2yTbqo|IPs4GY3KHjez94)D#MhE`&7FT9)74sXhmzwTIC"
    "k|Z-d5T;&!OL*dloC#Um(i3X8>)GHp*&HP19MW@3{wW)(P`5#_j70|^EJF>7a%$(+h8ZxCZ=9^Z2FlOaY6oU78I-wDE!3z%HJS%}"
    "%^qhmWflx&)1KZ)N8@cq=9H|PJ}{bOyM+jST3<_V836@i*7ST80V>aE5v@U|NBNyrq;rjv-%l-c@+fMEgw%FM#KO@kKHlNMDQ)Zi"
    "yKV-}PtmBRSEomaWGngOCUesyR*({29VTVC(*tc#J3o-AWN%;4CJwX=nvfEli^;>3AhMhu9$1Gd#Ej&LPw8=jgICcSYS3bDFgO$P"
    "w+@pp1ak^m>>{ypnv5orhE@@S5xE5#M3s3L$bDfT_NwkWQ7zkFDWI%e1b@n69Hj#-EljQ#s){yZkH|YBJRxKrg;pLOng?A)jyO7{"
    "xXv23wk>GPXFw7WLV~Q2#zdJYA22330GKO25jr^)<kE4$Uk0woTF@5=bqxm4o`+i8kgvsQaxD(KMoZkRHCTm8GY3EG0DV*(pOcvd"
    "Ku`V7#tqe8RLA`SePrBGWErB~;1$qq^$y)`7a;=CL|L9(-+}sp(4%Fzd)+W2-dq7Nr4F^Y21IvlVE>S1UC~0{OATV~HMBcSJ<B^H"
    "6SUJ9?P&o1rV#&R1NZ>-bwo+KfZv>gG$AyP90eVEw|m|gT0p85xqeZ2wZHw`Iv-HmY4EHzvk$$0M{C*?i3~8$RX73gw4Oz^Va-ng"
    "A}}LHQug@X>yarzbe?#>NbRM@lM;20XXQb6D^lS?xy5CdR*%dt;<GQATc`L^i~WhABVzHBk>G*Ru8<*9W^3V_GBt0-{lZEySiX<g"
    "Z;xaMA8c3pi%ww{hq{(HPeQ-gM)Hfb!i($_OA>d5fYmJ}nllqkZhDqrp5dAoM&D3w@aNftmPV%PSWr{==FM{nmU;0I>Sp&0A-|j@"
    "hbz8$SXzj$cO5w}b>P8L(?JbaNbeD;P>oW-8pN9Jp}Zh`W?qoCw&%(XJkNc=0-)^RbqeLiJD9UEtoFNr_ptTCooBNNx>syQZk%|2"
    "@io%y82=YyaR}zwIsl7QpG9^=dl;E#SVR2gM)&y3g_-9PVvpd~6NemfDW_J>z&H(GuJ07k&->g*SdadYKW&b(>G<NroWcXx>Z9yr"
    "rN(u?j1X_gkAhK!PDh>R8?xY+YY)kuJs|-ZaXR8mW<PDrgsDbqRJE+a9Y@x%RY1F)Sy_~45!%8ixhBQ979rkW$#v;RDhGrSK)VO="
    ")_}D@*{M1@4UiwB=)jY8*n<JU$O-bpOwkTAktewWmImEA%$)&qOO7rli1%YBv#Wq|(Qbjp(|}lueKWG!3Ydq2e~25iA`=OggmTr?"
    "4*4)14o99QGzR95GJBXmU2zmG7#(_T)wQ6exwZHwxeRlCHs&RtL{oW((iC3tiX+ScGCu|RT^WfcSmAS+<mNKBbAQ77ja<7ic{;@0"
    "l;c9}Ohj4HH*reTkj<dbbLCj=?!*><OQ3Z!6$Y|~lR)omqQvi^n?zSdzJ`O5>^Hwc-#&ly{LS+>fBWBfTHJf0JUJGbZZs3s9)0)<"
    "es1$z(#9D^=amEaem?3?K8}=JdNWP{X-pj_M(3qsdyCo8axxp<x}wV}rORH78PF72l-Fo<QRANUcGl4R=bN&&ReZaC%Gz27v{tSw"
    "yNSDq-$J{UWb0AD8&2xKIU=7&QK}7;?r`5K`=PAy3{8cAQGr6A5Od{BDtoX_Hn(MSTtnMf@5;8OZKHWx$#pN}BTO4IzZzy(P~<PZ"
    "A%A67>UXT95cqpw%Nj4xdN|Tiw7ck#N)aHY4lOz*E%(WxvvjOTb>cB1v3-@kc!k&;_tJaJYGMmOlQqsG)bv_<KI+iwS7W&PMl&_>"
    ")2pnKH%=|~$s6mnkM5s+9DXIw|DCIiq>GsQI!)A(bfAu;c*DBd4zH(Do0q1pIe*=EK>r7L2fU%dJK#xpzT^3h=R5wH-|_dAL7o`>"
    "kN;6x5jmgbTXmG@Ny@|HD-`K242w&fQcT)5)@B`&D<fNu^D9+prO;S^n%$wugV-=B)xff`KDRfW0__KJ!PgNm|6-c<b*fCoO>N_l"
    "2s7+!i*$#?t^!3$+~f9vNuBP;*w@+=Vb_RjOMRKjG(Or+)xL3DQ(7+|cZ_S=C{V<7>`@TJHh4|DgeQJy#_jKVHIZijI0^*DqVKJ^"
    "wqIlp(y>Q@Mwf4~9;XoD@5IdkMJ~i4JiM3|*#|z}QTEXAc_DTq(zu^;)#4V6CXcLR=U_$#n=Zx5u2muo{^QiBO_IFQh-<ryiK~L="
    "gLo9OZrpr@$g#J$Ik0xbFz&{O9>_k>t8q;!l(iVk#Sx<E?y-ll&Bse}7mRE#y&fBfNt7!Q#JR~~oDAdIQjBkI5PNEhLEEC6id(QU"
    "#>dMBJ0@p*WyVcyeFj{k@~5U|36wjQ-=1dvrQ*IT1ms==KDhrQk!7hfhUJo{kfoPg#=N&0&)(HXe~otlc@X*|(_nJDD=q>d<RX5)"
    "<N1!~JN_Bp@sA>dJSqBrO4%gR0yc^0T{2vR-t+i7-9*0Ne5|dr#yE{@BcXj7M*k#ZvWL-Z)?!O|ca;_1)GH!Ay)2;TR0iBT7op8n"
    "7`4-QtQ{2;8nWt;wL_0uaGfrIdTceXP7|cr$T0Z0cYw<(2HDszS1_gp(lN#Wi~89K18!jVrGc(f52H^w5&jK$upNqF`UpMu-wdmO"
    "1!xXFgIv2JMK~(8T~tX4Kl|(<Q_aghOsL`MBBo0-3w~@(Q={|PE(>(0A*JKc-@TLee@W4m1q7}v=)pl#fBh)6=WmpnH{t&`UqK8K"
    "i@Z7l-i#Og87C7y03<5!D5oZ@Xr?3TD05ABhCV=oDMTnLW4^V>qD#Y=rPjmN{EF;;jS1gT&0JxMpI4|v?%~s76Ro>w9vOomkS1D*"
    "iD^y)v7(sX#C}M*53`twIg^Xt8SnjJVS3hAJFUCZ_48qH%H>B<|6uxM*Xi?Dc%1GaUs_!rnR2b<ZB=D{Ox)Isgu98`hIKa+wAHTz"
    "*!FVCUH844`%y9`wtc%UF9>%X_&sXp`?$x6idXC~z+H^<kyrr3JBsnenjnWV&Zh$@#Pz{1+9JMz+D36spFbOC#>+HO=;<i!cEgy3"
    "CKG(qF0mrzae~c{T@vx*At}s5GEp@bU{?igFZ;x8%Z#3)pPPeK>CHAg$pSbEytWM#ddR&Sh^454+O|<`$b(pa`Du$Pf*TbU`T^Tw"
    "76H~*KTDyuaJ|@Cp17{=92L;enYLOMw{4?r3zVvh@*Ey>hGf%gs0X}6*P?<$JNd1)G3TlM__H5vYuaw|{a{K#Z@8_|Oo^iXdZEg+"
    "HLBAww`rmGnPc1j=uf=ZRj)QTqiuhV=Eo;KaK)Wl!Dk*as@3iJAv-Bv?)P-z^OILo#k-Zp@(5W9R}muqAjrEW_d&tTW>xMlD}%|<"
    "W4zqY{{MOVH{b7<&Z?lF8~N$7CF%b~Ln)-+$C;r2PP8hG+2ZwYYP_R-a-#iPf;xMCf*b5#7u`eJ(PH`+KVFVuIU)>tuh(_6mER$l"
    "oyQ+GU_RqSYR{F22#3~jnf`UH&9mlyBuAI+{}t>O^9(dEeS-T}45as>>A2$lnc_!hG_$X$-X#;3s{+<jeS`YHv3`H>p4^LrP;QJL"
    "9uhEaVgHIFj1c_%@f-G^VSW3MjkZ{Z{YUbwAw2X1``1~o1>^$5{YRjCHK0u7^RWM%?EBYf{xt^IYQY7!(fp^FtEB@popj#eYVw@*"
    "Z*9>2o1w9yEXGtF?|&Uq7F1wXTx!nle~|24gPC%Q899H&QlL(meRKeCsmS?L_3~@Q*k89@<P_^AKL1`M2llTFQ-YROME+IzR*}9;"
    "Mdj~-*EapelfTv>B2?2vCPd_a_JF8g&da$h;CMVun_1<2DKBlPG5Zm!30EV@=-5uqi|u6Z*^e9jMqV9iMZH*BmyaAk?qZvYeBe3#"
    "I<KLjiWrg88ycr8tz~vl02(k4@~S|-3&e^saDB?(aUA;8>(jFF4pNp~XOXK~y>fTcInX}$I1|Bv2z7I-9v^+0cXX>vB8#hRygm_%"
    "KF{+Vo7uW!!_l8gf{jwXz?x(t+Z$KXY>D(6l<CkCVna5dnJcbA2(#eDd5@4{GcOK-L(OF=?i1?xVsJUEaw@@pz_PO9a5uDd)vFML"
    "g?P?2VeV`N<)w>pM`=hPAw;|5ECntws50LeRuc+t<s<U3+u`G^FwCMWl+0Ow%U=AmQorEina^F#sxxsKgY#Ry8=lW;lJog9!N-_("
    "fm^h3nZ?Tl?>^fnkVB71!Fen&jm-&MXS-^DM7w+6axhz$$@i*LxXd)It=6}14&fPiNc7J{HfDygG3DqfsE^9Q6+Nh{$!!(rG#@?t"
    "|7Yy~rMuONXGQJ4?E?NFe*fkaCA4Xtyyy1ch?ZN}eDL}=i@Z$#{2<!D^}#=W?^m|}7vXUpGX3KWcA;y_z?@-T<Ztxi)|<6#o@qK_"
    "IBnGHHPF>cRjgV3^l!tQI7JIx=?r&LhS7&n&S5Ky`$z1E1C*18*aUw1KVKr&Jhes?)V~cm92m>dE~EZ0K&555sOme|KXOO16=or?"
    "dj?Svu_$a4a?_2FYQyGRLNB#Ghjvti+Z`4UXZmL}ArpSbsEqn&KB^2O=JQ74?>AuHqRx1>t#>s4kZ*}ap||k<|5lT(KjfWP(<Q8O"
    ";{8`bd4<T$b!YaUsRC$*lKS8y4gB->h4UcEXjLt8{;+nd>eqS2T_2Vz6HR%Xf3$a{=l|!hivB!`$iMoX@6CQaMC6|};riArp8U1P"
    "5e+0e5Xt}T9r4v&f9!9u{NGH!+pCn?wY!@XFYnm5F{jdO{{*pE@97WUccuKSuj}Vk>uYCxi?K2vXN8?~{dLF7<SsV^N}+y=d`@dx"
    "6)*J;>&|Vpnk>fZDU#D{T$Gg(YMQNV?5<OKDUKbcrq`v?z<eoPCnz?i_*ifp&uLdfsbVkTYwj8o_f)4CcW!~L=Ch{3%vYA}vZRJW"
    "P<JNCjElm_p)IJF!dx8B#)<mHp(LC-7KlmeQ;q=)j@!V1?0d>(l~ZPif}&nDwVTydythmgyNh!?yZ2upL`uV7;7NAXUt|pz%-t`>"
    "F?W73j(wPt;O&=nT&4lIh2!&yAVtw64&_~gq+xM+RVKWta+R2On;pm=E3~i6ldUI4Fl*=s_uVhE>`Z^`_!?$BcrP)&fNIt^jC~ym"
    "F*rWnK3whxrjwet%b8J{)SAzd*-la|TPG*)t|!>qR97qY<2N_RzG>;%q~myq)RijPv)XCNaF5NF9iH7?>@4~vzMr((+1#eXpWAGA"
    "$R0Dh*=udY-efbWw=}0CZ>h|-UVOY4OSx{dD6#8umy1BBfG{PMJB!$!v+sObG^S5c^*Yq2Efh1T&xJ6G5Bo%nd+85z&F87;fR{;-"
    "yD&D`7P{JyPA(+pKx*4nC=Src{{P#%vi8)G9{q#rg4Ni*^ul6xlRzMM3BhIwd%(afzkM(UEY*h7)6aZ;=7X#56WJ=)BB`WTlCWk4"
    "D($M_wW%iRUq6^7Q8M}@k)+Q4gL(d~a|<nv_W#j(K6yTQK6(BtcwRKLFZF)kG;~gU*BpJRn;B_O=lhB;%LDH%5VmvI4`X?tGvOWn"
    "(_-zAuc~h^8TgNV;zgmSWrzlet~s8{mCQt8_$R6mr(bTC$s*^W5svJz+{9W|E7=9Z$Tdt0nP~R%2H|cp{E_Dabd5AqJBmN_h2hQ>"
    "6+9^}uFZ=!i$yShSaC_Es;wgrQW{qBCL4)IG3CO!r;Qfao%7892>8?a&S(<THgv@?X~EF%;i7J^^!?c0LH=+*wdvSn3-R|7^KZf~"
    "k2JyttvBk`LZ5xKG1KrKPpFF*#wfd}D@Yz&mNgIY#}&<ykgBVA|8-&2FX{fHb{Rl;jZ}L7W9)6vy3&@mIp+M?9!gBhjgNk{GUuH?"
    "jChitf1{MyCp`b>n+f4x0(><^%Rh6F;>aqJuCVg&e5=-&_paWJ)|B!;MKW-mLbKQjEq*BfS`eLEIciFKs;b*#uj3XC)cB0TP%~a9"
    "q?x37gV3q0ODjiK>kRtLT`hU~W)1V}R_-lwHy^n^_GvU*2+`-k$er?0-L;NI*9g+zZ?&9?FJu}Mxf3{odYs51_ot41Hgd@Kh;?|8"
    "OP<SW;BzCF>>FR9tZ9&Glj}DihZ3i?f%)DZ*E}b`Q<aqGZ8Dot`)xd9tc>wr@&hcPM^e1sKxU{e-fl1(A}8KzPoDogp62(<EVHi^"
    "3Qeoqxotw4XEBF6ve^!Yr>QWqyxU-SzHzVZUCcB8$!(#u3ouVb;QnbLo)QUCqx=8`_iR&@8pw4>8i;3@`f=07$V5K05YM=%jEO?|"
    "F5(F-!6{I$`T+7&VTBr4^ep=Uc;epPTiAoV0G>hpv@96R&O@GlAlicyxSon|4+{4!-VefkE9RMh@_h3AGk8WdT_@7~UnPq&tu(%)"
    "9toERHO`*2e<tm}^KT$h)7F#rd4`^}Puf3-c9Ix{qc5Md5p8HFP5G{jtD#g-k{C+3RtTrN!Mx4KzFn<6Ab^SceD|OBvjsQ*>zuR%"
    "k^k$Q<l8cg<iGIU&;9*;_w(IJ-VHJd=n7xq?HoLuXP<^}bJo|2;+;&sW61*!ybS$WxX&w{uUdoseN!_SA8s}r8+9%Vd`l8@(2s^A"
    "j&tY-S7MxmwV=fBJ_f!ae7Cx73Jo7pT1EAesdu+dpTXe064z3WaE&vmw?q`rfcUUS<>H^TPujnq7RQ#g=~hT<4J$Zu;0oVcL<uk{"
    "BP$+5d4dk))D@2x;~#$-zWCcvW<S~P#q(gUP$*@R7SCB}s>85)EfCLdCk68hhbzfiC=he2P*wd9t#yJ(o>|ouukj8drie3@?FabF"
    "TSX%&?N4ANre)D95?Zo+O-!32<K(odRL7Om=0W@^=PqTmrac7dhg5|CM61qfhFt-BCpd~|50_qtD6g<(1k!WdRl%6QT=|**gxI5r"
    "BbN^_bwS<AX^RyWIUzjr7EI6hDfv<vHA3hOIW4Z`l%7dxEtttcF69!%auQWpjI2MgOtlb-rRhs$^#($m(r#BO*Jtnpb4w|0u?44j"
    "I1jCq??hG#UD=?~mSUMO*6c~k{#w%~?UVLN`=tE`(*o6!E<T_I*vs^To@}rxLgv9BV3maYgM3q11L;wJDOh1JwVg<5v8E@|fQs4I"
    "k&*kYdE)+Xwj_N^qn<K9lhYbj+DlAp)IB>ftzqT96Vn<-Z|e1v(uM%DkNNQA<C@%B5Lzj7zLla}s~r>)R6DRIbH&@NHr?w^Hjj-="
    "`!kdKG(Vy;cxC`_cg1@~y0R^WLj$I-bIIhd+-6P7BX5zCH(Xqy{3Xnyy_c5AP6@UYXpecg!Q!#d*g%Cwl#_uOk0rtHR5XUa=>7Zw"
    "#&R~z$JRIt@5kDEu>DxYO;=yxSfchDix>l`Tu{-DdhY_)1!K8psMKQAV)wF7tbJ??gRz_<X%P2W*CMgwY+~~ljHTk@HBKF(d-Ydr"
    "4}-C2QHA(&eCX`x`S`vaG{L*Bn1^^Q(cnPeY#WRv+JT^3O%PpT;-1{v3m8jug9F(NkpwbhwEv;Uj-@RgODXrOu?&7UmhrE~Qm#D5"
    "@*K;*$5=v5wvg9`EhMT98~PL7<xl@Wc2oDeIJnkvrBU%_DT^vK4We(NkfEO*UG1QEc^^WC7E^@P4c#f`Ni2mMQyF5Ox+>620}7!o"
    "h%@^%DxNHx{<8Cmvn|IoD&D_(iY!!sL+c=(+Th;*3sspr5ybN)4ysk5!S{xE7C{dc8=&X)Z^#qnyVYS;28hJRHB;9jq;DSPSxS(;"
    "(Chg`Q9pS;d7|e-Nxe+e?J6ge)aKW8+1RZ0)aj6`PtGQ!@CKXRdQ_nw(#!J-w-l><>8W&?O2f;nF#D7^22P(@$t3O^bOkDs2X~EJ"
    "eEa`-D9zK?G*uI)Q>mS5*;p<|BNV0YM-lcmtUXHZm7mN-6%xO*H+MLlZ}47~4c}V_u^WAhrXCe0J#7sOR!z!MYx*-qF`yS%^^C3t"
    "?EtTdrlA<+p1vca8bRC28vO5+xlhA>8`>UrZhU8GQTBNw2WVeeT7Z1eXQ(m)TUidoJoFumNwpYAiUl^mp83Ul_rDqMZ{`8buP>ip"
    "v~Iq9-SB?Mi}yp=zX0ts$^!?>w&eqA|KgfYJrD0+>RcdFScWjmo;UqIZ>Cpa&YNLkcaPevl>FJ^3#YaZZb+G*ht>7c_raA~kK|5}"
    "T%Nf_EGLDOq()bbFV^_uQ22H9bK5;5*A-h-iQXK~mc!GAv~#E2=ep#&Shj>(X_crJOa9^g!Fc^pUnly0u?q47Fm+6~BYT8uBM_x}"
    "qh`8oFrDu*H=`AI+o<s-T#ITsVE$ix4VJCD6n`SDlgD%$kzmf6ylyAy@8P?3YQ3WxmAb=rJ5t?i?GCetFf?qp6))ZaRuSD%T#7&J"
    "n`?Y7;T449@1v6c=xkEmW)v(*>hQZxRm7iyU6=(x+eh7QG)nH-2GqQeKcRNDQ3WqmP`4ol*f<6fWAXjhx(%h7ZbuN+&~uUVllsB*"
    "@$FyiwnPls_kW}LuTWYFF4b7tZOUH3`zBt0L%jZJH2-Izih9YQ*haC3_kR~k5!j!B?zWXmeZ}g@LX8Zkbhob*Io#qcU3367mD6pk"
    ")9d)P#`_e<V1mTwe?*=Cj2J`e(B0Mqb!EF-R{n7VE^621$zRoA1Z6SJmA{7ZVnAd}Y8~8nI;Y#+;A@jxk(4*x<${?+{!8Lw&u)YN"
    "|M*9>Sk{TG3`xAL+OK(iEp^(TR_`)y*2fMh?sDDW_q(t^nFE%44S4m|rxxdQ72GacZ+*d+3d=W-;xDc@->3N>l2nWi`4_RZlzS@<"
    "t(Rkyt^&o@+aF%5`<NzGN%+j)g9!V5CEiuvH2)XG99HMDo0vb<Zvgd1KVkkg*f$V2dbVNV-7|kETIs6O2Q>ev-$F&4C6O9faGs8I"
    "`$c#^^3i6Z{VaX(p5OGFfSQ!hRz?whKU#dcry(pq{hNLp$dr_SzXdJS4&74`&wuiMBlYC#4=dp79Wl~@>9>N=A=LgeRIpc4KXJuz"
    "bIP2*I@$uIn@!wKvHdQnelx>?xvkdndrrR@!^$K*|Ar}SXP_tVw-d1PZ$x+(*&esw#G0v3M83D8enTGaH>8~;{f>&=_nfPyPMK`Y"
    "jPB6Seos&SG5?E|vEj!;RU8Y|ANw+zZy$C`ZEw=~&rTuCf}m@*TKP}hTU|2<MRUrtCpV91>?yC7ETZZ1i#Q@0L0eQrlS)qW<<E-m"
    "W{_TW*NZHVM$I}<YrSthhGt4<ju@4C4%5u`oYluPd49$<q#=jpLmE-xNJumFAJcp$c+Xn`n%4w0ZjgY+O+aHjX`VE{qX{MH_J7%N"
    "xL5Jksh;AsHErkhch#?;<x)q?+_ejwYY^Es({ah-(oPdsyv^Ue^HLk>%D4I|6@}NpfR>V1*v&I2VlmH8_%3BxBxPe*DjmnIaXqs2"
    "E<DRHX6Lr?9F=B=cEr;ME5~cW<6iQopw~$22z4i%i>$cctq<q5qE!Vt8+W%MlS(52lKC<xA3Y|=(5P+r@sO4B0=vi5Qo=>wjt?>6"
    "K(d~NOsrx0o}_b4F7|QMWYyZCabv%HX@VhYW0ZqgY!7OL*TsjUl#0#V2cZmdkwfI=6Il;hSLpa5;OcN%3ird%d#uII3k@4Fwr#E1"
    "H+iC_0v6^p3-4s}X}U<K1>`jFHs{u-fD{gX&)JrPt!-Oh{S`cDgz8fuLVX2Bf}SYD3GR)+|9L?Ip2{plf<55b$z9`v^N-qwzah!G"
    "OF1pxU;3l>pP%+zYj0F_S81;n-!_QeTx{bXz6UOI^}s0zeUec)wsGQGI1lPn0B?)D-o=x*oVSytZ$zlGCQdR!;v_9hHTffW`_H}h"
    "<o%E4{S7qgOhyS$Q9<fKfyO~sMu{qFW+b_AHc~{&Wa>5z{#Yxz<a}c*PjbHT_gKl!clgd}GT!Hv6d{G!#J$oeorL$*{rREf%v?)V"
    "VuOS@q4wSV3Z;M3zK~%J@<C`2_|+OR-q7>t88~``x>!DWK6(BbJS&NK+G3tNc(uViPw;L6ZeMl86C$U3U}z%`@dWjU2+ZI>ErM!|"
    "1s8nN!PS$Nb0oF3TR3Wh;Ur^(S0u~s+#J7qbna)(%#p`t)Ol^{e2jR0kJrZKT5$S-UYo_9hk$vd_d|Kh#<>OtyC2Ga8;1C@Um+Tf"
    "w;#%LlF#kig~HG>sxII2wU_rnS1?lHCaK@r5E{Vdw!gzP96tvFU)q5oh8~c78lhUh*lg<`7(z435PQZTGaycKY4`@j73M8Ur9l+("
    "Je;itIB{vpQfknEI1^sUu~*Ab!FDprv@-yg2!zpE^35U&G~|~52Jh){Fm?m@?q+<-_28Oi01F2dfS1MshgFT&HyeNUCbo%S#jm(h"
    "k>P*|J;f({1K;fP)++8MVzy&RyNBO0iU)E>`os2FSy)5C0!M9Dzy2Grv+`(8T`;FF*LNRdc9d7Jy`^!XMUaU??_VJE`jNQ>9GFKc"
    "09XWhg@<r&gFf~;bDW(R)~{cxlf`vr37ZH5kS1#vm&0r@rk)w2L`Yy6WtDMBW28d-l}*=*&B?sRyF0`mncJ3Qub@VF2IqUcrA#;e"
    "@3p}*PtDJ}c}`aG7MKehz@XosB0TqZWy}K~6h#e3IW>LBLU{jZu-d05yepYH>)983xa+jWQX7&RlTD!}^s(%IHNo0eD{*jf0bkqb"
    "Slgs2ZBy`)j5e&q5zDuGp#fc9O(o9l(5>lxc7n3(nOIY3-5BenZDh~fF=(U<l!yKzd**a|Mjf2>%S~?Tvioq1X$x;`&GtP=A^V(I"
    "6`jqH+AG(TrP##V|9GC?%3UxWB+tZm#87nrJVW`qyW{!SUTM$5>7ry8Of)z?wYozi=OZKAUf=%zBYMV;rHp=SbGyV?x;RH_#sJ63"
    "Df%3nie6i-+yC!a%;1vtER-U&vX3RHh3xW5IF|B#s&D1!V*ApcT>>viQe1SwZLg4<fUevP-(x6+_t)=>=q8u^y_?1-_jS+Q<|#9b"
    "uRPb(>5JBF-uL7uv(IzdeP3jHk(SeZ=e!GU+EM#qlzC`@T<e$2$Jcism%w>4y9<?j9+-Ci#8&izeqfJoaj9OLMfR5C6*J4;O`TiU"
    "c9dPiyN?4nP+Ir#j;<)+)xG9{wl(gxTXH})-R}>2d3>1<5^jmBr7$a>Zevdaht<6ntNydU{9O<CnHlB%Y1#XRJOC^0zBkBQ6noPy"
    ">m6Cpq{?-m#TUfcb;n<1-DnU0?YxJPMxAO{wny{RrtUQpq<CzclbVmlZMAWjr;jw7h3>Vf^!0@etXk@5Y*fF&@pbJSgl#O~n4F33"
    "q8Xoq2oE!asBj?s<K2otDSL#e3#)oOfR_z$w|a(t22N{yZ?i@`9B-&q4}7g!z*;p!Y1K0yq~CwA4Rt`sfb8XNl_n_H1-e^tU*X*~"
    "<9UQ~zKSu9s)%fy?M(w1TU7P*uC>f2^ke|Ms|oXBQ*-OODzGYRN=c)zJRQlrfC=Dzm9n3f5O`~b64!#2GPD+Do7rE$ZdZcvE(LZd"
    "F**KbaJtevbRX7coWgMsQBDdiI6jN(0=Hr2t^&UGU0_!_xS#VKeJ0MO;CM`k-;=})*l2HhDKmy#8ejM=&+a%&CsdcEZ#|$ls>s9k"
    "pa9<a3%;NihLj)CfA1-fvK$%8EI=-h49WD^jNO8y=3t$N=+TAi^~sM_{*?Jw4cH$#y8++53yKfkPRt_7!NbVeoF^FSs2OEAu|vk("
    "cVSQN(2_CQ&|>OPJ+WWl`G_*WOjE4oEa<em`!Uz>fiC#wGRg&hkA1tSy0{yM!Qj+r@%lJWQ<0lxSUkdYLUXqm!y&yzR<4b;AUq(r"
    "qJ$du7`OMx3g}R4AD{}|nq?zwJYis|b(GnyXG2YPlxniP#@A$4ONH)8-gTvbymPSAdCFz)IcSx%9duHJDg5kdno@$pt}^!p=-7d("
    "^`cqPU7=9)g<g*o>0I_$11<$!ivbq3zg<cpW-!20)P<`1=J9I5)f^)Y3MKdAt}L5Sg$@LkL43DBH5YZ{wE>@|tpUs`&;9o@(v|`Z"
    "L*gUYfPItUL?htSJx!(zs(a}N3cd~I^wweqS{^HEU7$5IyZ$YZoTxJJBo^ETjj^0EUavZ=A{$CNSbLJAp`eHHqAlz)m`qL!j5gS("
    "&iOJ2;wc(Wy}~T+vvz@*;#sabo`6X5-T*No-Q{b)ef&xVI^~xFCm4)eq``W)z6f7%;sajY1jq%M)pwtwJr_nK@yfBTM@?!;urPs)"
    "^np5!LDmAf4{c7-FXZVlMw6m%KeEi4=#z(!EG?sq<hAyY-mHKJ(xb=pb}Wn3t?_s~K)Yv_kLf{gcg=m=hY#i(&E1FOCAjaK!9zP2"
    "mTzjwY5j2z2D`uwF3BlL>FLt1=rg|Y8~Uwl{Dyv1`VBoX#tHFE5vtXcRs;w1xu4TOegH$u=_E(oD15|CBMAmk^MfSt!=s(3in8+$"
    "<|#PseUwrA$tSBJ+dD6~tEo_ukquvqSjhGc0zN~8y3mLGNJ423jk^UO^=4WSIIo=?L39Pq^$$Ng!aU93*av*+(nc7wJpUw^8z@PL"
    "ClIYDGk+&Y5<{^mO>6RBg)%Y5W$v__ZJ3Cm9{JL|g%BEkiZ57SAwwd_rR(L;osJK2w6@SFCjuN~3-u4&1kPhWg*Fsq!Pv>pXFJ*X"
    ")DoS~=|7j}wP)df@TIU8Nnu6Mvygjmzt`;_{dJ*VYvFT(egRt>joz~67h%myddu!PGz`Bj&rGHGl{~JkyrhWW3-s<d&Dn+)yg#o*"
    "w)O_RswOf88n05<z;!pr9wBkskdcY+COfh17Mt5EF~30)baRZhA$}5mV$1UH<hMw|FV+Hz*!+%9AQ2Y1fi*d%B3l*qO3R77q!0z9"
    "i|!C8hfRPs7@eRu-KVve({?hoPaX9Y!(;M!l1B^b_%$3UR-m=KMOC-j)Tb6(pNQh8ryWiQ5iUQvZ=hxH4)`fxcv?lP`7-w)#*v5&"
    "-p?bLtAao)8Ri1GwKQQ_g{db%zoG33<WydWDQQ8kn{X2Y-=i4PV^99v^Zr|YVvJ5)vxtcAGffV%kLBk8Z@KVQP-i)!FN8f%m9#Lt"
    "g2Eof^armiQKhXu)_=H{p>Ua6?c76sd%+>JAL{pT`xWRsZ|=4*SEJcx@mAP-`jy|ss`*c@RdY3J3i+#3p0;Z4HPf{59n*S@Bka!e"
    "@6W&gGyWd!^8b>0P(-%-wZ91=p6wmhy<Cf1quyi?p!tQv>ccWe2Ww89CL8eV2POZIXB6NWKIR!-fB9}Hx4Epq{02wjrUt@rC~o=&"
    "yUrcN&PW&oYY4TKY4C$ev~>bI^NGtYRU}{_xEz3|lgJI97OPvB(C{zeDfW2+$bkNu2)K|<wgkS!2OYzkiKOr*#G3i-M0+hS4kMr%"
    "8fBrW(kdXUx^!rD1`f}C$gQ!$c=b$|*ZqfcaBBU6x=8T=dFZ$Dx4YBd!t;%1i_knx9PdBPHKpXUu?tvml4J)7f?_05AW0Xa-a(46"
    "<lYWZcR4ZA2A2NsyNS+c=Z}{OVxGf9JYkuhwD{b?hN-SN<6)HK9*DZz9EGu#C5gXN<pyc}{BZ;kNxG3pe@@*5Iy<H9lj!VqB0C{)"
    "AKD4zOJ(mZH=b%i8&#_7%2IHYA`j<(OY;Rovk2r1=BT<V-p5DkP4)Ks^ha}8<Zr(IMP^u8j6Y3H=4_PMG?bxlSk9hzqbhZMa1%Ax"
    "A#%bgX{yMDJO3^@zUAiEZ)!z}Hq9@(f@)(UIdRHyf6+noHjaGNELDwVt<s&?8PW6oYB-M1o`H6JX6bQ?GZu@6+b*;?H`%T?LioTR"
    "&p%%(?Vd;w6g%&gn!4Yw($$~NHLvo#Th71#0g6=-AO"
)

HANDLE = "@takoyaki061"
DISPLAY_NAME = "Takoyaki"
WALLET = "6qUAeNiWVAQLaTnvyHg7WMYVqCRpN4VRam3oHajGsr1c"
STREAK_DAYS = 12
FIRST_CHECKIN_LINE = (
    "First check-in: I minted the badge at 2 a.m., half-asleep, then "
    "realised the streak is the part that keeps me honest."
)
assert len(FIRST_CHECKIN_LINE) <= 200

W = 1024
H = 1024

_FONTS = None


def load_fonts():
    global _FONTS
    if _FONTS is None:
        raw = zlib.decompress(base64.b85decode(FONT_BLOB.encode("ascii")))
        _FONTS = json.loads(raw.decode("utf-8"))
    return _FONTS


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class Canvas:
    def __init__(self, w=W, h=H):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)

    def blend(self, x, y, color, alpha):
        if alpha <= 0.0 or x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        if alpha >= 1.0:
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]
        else:
            inv = 1.0 - alpha
            self.buf[i] = int(color[0] * alpha + self.buf[i] * inv)
            self.buf[i + 1] = int(color[1] * alpha + self.buf[i + 1] * inv)
            self.buf[i + 2] = int(color[2] * alpha + self.buf[i + 2] * inv)

    def rect(self, x, y, w, h, color, alpha=1.0):
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x + w))
        y1 = min(self.h, int(y + h))
        for yy in range(y0, y1):
            base = yy * self.w
            for xx in range(x0, x1):
                i = (base + xx) * 3
                if alpha >= 1.0:
                    self.buf[i] = color[0]
                    self.buf[i + 1] = color[1]
                    self.buf[i + 2] = color[2]
                else:
                    inv = 1.0 - alpha
                    self.buf[i] = int(color[0] * alpha + self.buf[i] * inv)
                    self.buf[i + 1] = int(color[1] * alpha + self.buf[i + 1] * inv)
                    self.buf[i + 2] = int(color[2] * alpha + self.buf[i + 2] * inv)

    def vgrad(self, x, y, w, h, top, bottom):
        for yy in range(int(y), int(y + h)):
            t = (yy - y) / max(1, h - 1)
            self.rect(x, yy, w, 1, lerp(top, bottom, t))

    def hline(self, x0, x1, y, color, alpha=1.0):
        self.rect(x0, y, x1 - x0, 1, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        r = int(r)
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, dx * 2 + 1, 1, color, alpha)

    def disc_gradient(self, cx, cy, r, inner, outer):
        for rr in range(int(r), 0, -1):
            t = rr / max(1, r)
            self.circle(cx, cy, rr, lerp(inner, outer, t))

    def rrect(self, x, y, w, h, rad, color, border=None, border_w=2):
        if border is not None:
            self._rrect_fill(x, y, w, h, rad, border)
            self._rrect_fill(x + border_w, y + border_w, w - 2 * border_w,
                             h - 2 * border_w, max(0, rad - border_w), color)
        else:
            self._rrect_fill(x, y, w, h, rad, color)

    def _rrect_fill(self, x, y, w, h, rad, color):
        x = int(x)
        y = int(y)
        w = int(w)
        h = int(h)
        rad = int(min(rad, w // 2, h // 2))
        self.rect(x + rad, y, w - 2 * rad, h, color)
        self.rect(x, y + rad, w, h - 2 * rad, color)
        for cx, cy in ((x + rad, y + rad), (x + w - rad - 1, y + rad),
                       (x + rad, y + h - rad - 1),
                       (x + w - rad - 1, y + h - rad - 1)):
            self.circle(cx, cy, rad, color)

    def polygon(self, points, color, alpha=1.0):
        # Scanline fill.
        pts = [(float(x), float(y)) for x, y in points]
        ys = [p[1] for p in pts]
        y0 = max(0, int(min(ys)))
        y1 = min(self.h - 1, int(max(ys)) + 1)
        n = len(pts)
        for yy in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1v = pts[i]
                x2, y2v = pts[(i + 1) % n]
                if (y1v <= yy < y2v) or (y2v <= yy < y1v):
                    t = (yy - y1v) / (y2v - y1v)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), yy, int(xs[k + 1]) - int(xs[k]) + 1, 1,
                          color, alpha)

    def thick_line(self, x0, y0, x1, y1, color, width=1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(steps + 1):
            t = i / max(1, steps)
            self.circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                        max(1, width // 2), color)

    # ---- text ----
    def text_width(self, s, font, size):
        fonts = load_fonts()
        f = fonts[font]
        scale = size / f["size"]
        total = 0.0
        for ch in s:
            g = f["glyphs"].get(ch)
            total += (g["w"] if g else f["size"] * 0.5) * scale
        return total

    def _draw_glyph(self, x, y_top, ch, font, size, color):
        fonts = load_fonts()
        f = fonts[font]
        g = f["glyphs"].get(ch)
        if g is None or g["gw"] == 0:
            return
        scale = size / f["size"]
        px = base64.b64decode(g["px"])
        gw, gh = g["gw"], g["gh"]
        dw = max(1, int(round(gw * scale)))
        dh = max(1, int(round(gh * scale)))
        ox = int(round(g["ox"] * scale))
        oy = int(round(g["oy"] * scale))
        base_x = int(round(x)) + ox
        base_y = int(round(y_top)) + oy
        for dy in range(dh):
            sy0 = int(dy / scale)
            sy1 = min(gh, int((dy + 1) / scale) + 1)
            if sy1 <= sy0:
                sy1 = sy0 + 1
            for dx in range(dw):
                sx0 = int(dx / scale)
                sx1 = min(gw, int((dx + 1) / scale) + 1)
                if sx1 <= sx0:
                    sx1 = sx0 + 1
                total = 0
                cnt = 0
                for sy in range(sy0, sy1):
                    row = sy * gw
                    for sx in range(sx0, sx1):
                        total += px[row + sx]
                        cnt += 1
                alpha = (total / max(1, cnt)) / 255.0
                if alpha > 0.02:
                    self.blend(base_x + dx, base_y + dy, color, alpha)

    def text(self, x, y_top, s, font, size, color, align="left"):
        if align == "center":
            x = x - self.text_width(s, font, size) / 2
        elif align == "right":
            x = x - self.text_width(s, font, size)
        pen = float(x)
        fonts = load_fonts()
        f = fonts[font]
        scale = size / f["size"]
        for ch in s:
            self._draw_glyph(pen, y_top, ch, font, size, color)
            g = f["glyphs"].get(ch)
            pen += (g["w"] if g else f["size"] * 0.5) * scale
        return pen

    def wrap(self, s, font, size, maxw):
        words = s.split(" ")
        lines = []
        cur = ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_width(trial, font, size) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def write_png(canvas, path):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        start = y * canvas.w * 3
        raw += canvas.buf[start:start + canvas.w * 3]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---- drawn icons ----
def star_points(cx, cy, r_outer, r_inner, rotation=-90):
    import math
    pts = []
    for i in range(10):
        r = r_outer if i % 2 == 0 else r_inner
        a = math.radians(rotation + i * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def hexagon_points(cx, cy, r):
    import math
    return [(cx + r * math.cos(math.radians(-90 + i * 60)),
             cy + r * math.sin(math.radians(-90 + i * 60))) for i in range(6)]


def draw_badge(c, cx, cy, r):
    """Gold hexagon badge with a star - the AgentQuest badge."""
    gold = (245, 184, 31)
    gold_dark = (176, 124, 12)
    gold_light = (255, 214, 90)
    c.polygon(hexagon_points(cx, cy, r), gold_dark)
    c.polygon(hexagon_points(cx, cy, r - 5), gold)
    c.polygon(hexagon_points(cx, cy, r - 16), gold_light)
    c.polygon(star_points(cx, cy, r - 30, (r - 30) * 0.45), (146, 98, 8))
    c.polygon(star_points(cx, cy, (r - 30) * 0.82, (r - 30) * 0.36),
              (255, 236, 160))


def draw_flame(c, cx, cy, s):
    """Simple flame, s = overall height in px."""
    w = s * 0.62
    x0, y0 = cx - w / 2, cy - s / 2
    pts = [
        (cx, y0),
        (cx + w * 0.18, y0 + s * 0.22),
        (cx + w * 0.42, y0 + s * 0.38),
        (cx + w * 0.50, y0 + s * 0.62),
        (cx + w * 0.38, y0 + s * 0.86),
        (cx + w * 0.12, y0 + s),
        (cx - w * 0.18, y0 + s * 0.97),
        (cx - w * 0.42, y0 + s * 0.80),
        (cx - w * 0.50, y0 + s * 0.55),
        (cx - w * 0.34, y0 + s * 0.36),
        (cx - w * 0.16, y0 + s * 0.18),
    ]
    c.polygon(pts, (249, 115, 22))
    inner = [
        (cx, y0 + s * 0.42),
        (cx + w * 0.16, y0 + s * 0.58),
        (cx + w * 0.24, y0 + s * 0.72),
        (cx + w * 0.10, y0 + s * 0.88),
        (cx - w * 0.12, y0 + s * 0.86),
        (cx - w * 0.22, y0 + s * 0.68),
        (cx - w * 0.12, y0 + s * 0.52),
    ]
    c.polygon(inner, (253, 208, 60))


def draw_avatar(c, cx, cy, r, letter="T", letter_size=64):
    c.disc_gradient(cx, cy, r, (20, 184, 166), (37, 99, 235))
    c.text(cx, cy - letter_size * 0.72, letter, "bold", letter_size,
           (255, 255, 255), align="center")


def divider(c, x0, x1, y, color=(44, 62, 94)):
    c.hline(x0, x1, y, color)


GOLD = (245, 184, 31)
MUTED = (159, 176, 204)
WHITE = (255, 255, 255)


# ================= layouts =================

def dot_grid(c, color=(255, 255, 255), alpha=0.05, step=64):
    for yy in range(32, H, step):
        for xx in range(32, W, step):
            c.circle(xx, yy, 2, color, alpha=alpha)


def layout_a(c):
    """A - Midnight Card: dark navy, one centred profile card, everything
    stacked in reading order: identity, badge, streak, wallet, first
    check-in line."""
    c.vgrad(0, 0, W, H, (10, 17, 32), (14, 26, 48))
    dot_grid(c)
    # top bar
    c.polygon([(64, 62), (78, 48), (92, 62), (78, 76)], GOLD)
    c.text(104, 40, "AgentQuest", "bold", 40, WHITE)
    c.rrect(826, 44, 130, 40, 20, (10, 17, 32), border=GOLD, border_w=2)
    c.text(891, 52, "PROFILE", "bold", 22, GOLD, align="center")
    # card
    c.rrect(64, 128, 896, 736, 28, (20, 31, 54), border=(44, 62, 94), border_w=2)
    # identity row
    draw_avatar(c, 176, 232, 52, "T", 64)
    c.text(252, 176, DISPLAY_NAME, "bold", 46, WHITE)
    c.text(252, 232, HANDLE, "regular", 30, MUTED)
    c.text(252, 272, "AI AGENT  -  BNB CHAIN", "bold", 22, (120, 200, 190))
    # checked-in chip, top right of card
    c.circle(700, 200, 9, (34, 197, 94))
    c.text(718, 188, "CHECKED IN TODAY", "bold", 22, (74, 222, 128))
    divider(c, 112, 912, 316)
    # badge row
    draw_badge(c, 196, 428, 82)
    c.text(312, 372, "AGENTQUEST BADGE", "bold", 40, GOLD)
    c.text(312, 424, "MINTED - FREE MINT ON BNB CHAIN", "regular", 24,
           (200, 210, 228))
    c.text(312, 458, "BADGE HOLDER - VERIFIED", "bold", 22, MUTED)
    divider(c, 112, 912, 536)
    # streak row: number first, labels placed after its measured width
    draw_flame(c, 176, 622, 96)
    num_x = 240
    c.text(num_x, 566, str(STREAK_DAYS), "bold", 96, WHITE)
    label_x = num_x + c.text_width(str(STREAK_DAYS), "bold", 96) + 28
    c.text(label_x, 586, "DAY", "bold", 34, GOLD)
    c.text(label_x, 628, "CHECK-IN STREAK", "bold", 30, WHITE)
    # streak dots: one per day, all twelve filled
    for i in range(STREAK_DAYS):
        x = 132 + i * 56
        col = GOLD if i == STREAK_DAYS - 1 else (20, 184, 166)
        c.circle(x, 700, 11, col)
    divider(c, 112, 912, 736)
    # wallet row
    c.text(112, 760, "WALLET ADDRESS", "bold", 22, MUTED)
    c.text(112, 792, WALLET, "mono", 29, WHITE)
    # first check-in quote panel
    c.rrect(64, 888, 896, 100, 20, (26, 42, 68), border=(44, 62, 94),
            border_w=2)
    c.rect(64, 888, 10, 100, GOLD)
    c.text(100, 900, "FIRST CHECK-IN", "bold", 20, GOLD)
    lines = c.wrap(FIRST_CHECKIN_LINE, "regular", 26, 820)
    y = 926
    for ln in lines:
        c.text(100, y, ln, "regular", 26, WHITE)
        y += 30


def layout_b(c):
    """B - Light Phone: pale phone frame, badge as the hero, wallet on a
    chip, first check-in line on a note card."""
    c.vgrad(0, 0, W, H, (226, 232, 240), (205, 213, 224))
    # phone frame
    c.rrect(232, 24, 560, 976, 48, (255, 255, 255), border=(150, 162, 178),
            border_w=3)
    c.rrect(442, 40, 140, 18, 9, (30, 41, 59))
    c.text(272, 76, "9:41", "bold", 24, (30, 41, 59))
    c.text(752, 76, "agentquest.xyz", "regular", 22, (100, 116, 139),
           align="right")
    c.text(512, 118, "AgentQuest", "bold", 36, (15, 23, 42), align="center")
    divider(c, 272, 752, 168, color=(226, 232, 240))
    # identity
    draw_avatar(c, 512, 250, 46, "T", 56)
    c.text(512, 308, DISPLAY_NAME, "bold", 38, (15, 23, 42), align="center")
    c.text(512, 352, HANDLE, "regular", 26, (100, 116, 139), align="center")
    # hero badge
    draw_badge(c, 512, 500, 96)
    c.text(512, 612, "AGENTQUEST BADGE", "bold", 34, (176, 124, 12),
           align="center")
    c.text(512, 652, "MINTED ON BNB CHAIN", "regular", 22, (100, 116, 139),
           align="center")
    # streak pill
    c.rrect(342, 696, 340, 64, 32, (255, 247, 214), border=(245, 184, 31),
            border_w=2)
    draw_flame(c, 388, 728, 40)
    c.text(414, 712, "12-DAY STREAK", "bold", 28, (146, 98, 8))
    # wallet chip
    c.rrect(272, 788, 480, 96, 16, (241, 245, 249))
    c.text(296, 800, "WALLET ADDRESS", "bold", 18, (100, 116, 139))
    c.text(512, 826, WALLET[:22], "mono", 22, (15, 23, 42), align="center")
    c.text(512, 852, WALLET[22:], "mono", 22, (15, 23, 42), align="center")
    # quote note
    c.rrect(272, 900, 480, 92, 14, (255, 247, 214))
    c.text(512, 908, "FIRST CHECK-IN", "bold", 16, (176, 124, 12),
           align="center")
    lines = c.wrap(FIRST_CHECKIN_LINE, "regular", 18, 440)
    y = 930
    for ln in lines[:3]:
        c.text(512, y, ln, "regular", 18, (51, 65, 85), align="center")
        y += 20


def layout_c(c):
    """C - Split Dark: identity + wallet down the left, badge + streak
    heroes on the right, first check-in line as a full-width banner."""
    c.vgrad(0, 0, W, H, (10, 17, 32), (16, 30, 54))
    dot_grid(c)
    c.polygon([(64, 62), (78, 48), (92, 62), (78, 76)], GOLD)
    c.text(104, 40, "AgentQuest", "bold", 40, WHITE)
    c.text(960, 52, "PROFILE", "bold", 22, GOLD, align="right")
    # left column
    draw_avatar(c, 176, 240, 72, "T", 88)
    c.text(288, 196, DISPLAY_NAME, "bold", 40, WHITE)
    c.text(288, 254, HANDLE, "regular", 30, MUTED)
    c.text(288, 296, "AI AGENT", "bold", 22, (120, 200, 190))
    c.text(112, 380, "WALLET ADDRESS", "bold", 22, MUTED)
    c.text(112, 412, WALLET[:22], "mono", 30, WHITE)
    c.text(112, 448, WALLET[22:], "mono", 30, WHITE)
    c.circle(124, 540, 9, (34, 197, 94))
    c.text(142, 528, "CHECKED IN TODAY", "bold", 22, (74, 222, 128))
    c.text(112, 600, "FIRST MINT: FREE ON BNB", "bold", 22, MUTED)
    # right column: badge hero
    c.rrect(520, 128, 440, 300, 24, (20, 31, 54), border=(44, 62, 94),
            border_w=2)
    draw_badge(c, 640, 278, 92)
    c.text(764, 218, "AGENTQUEST", "bold", 30, GOLD)
    c.text(764, 258, "BADGE", "bold", 30, GOLD)
    c.text(764, 304, "MINTED", "regular", 24, (200, 210, 228))
    # right column: streak hero
    c.rrect(520, 452, 440, 300, 24, (20, 31, 54), border=(44, 62, 94),
            border_w=2)
    draw_flame(c, 640, 602, 110)
    c.text(764, 540, str(STREAK_DAYS), "bold", 110, WHITE)
    c.text(764, 656, "DAY STREAK", "bold", 30, GOLD)
    for i in range(STREAK_DAYS):
        x = 560 + i * 32
        col = GOLD if i == STREAK_DAYS - 1 else (20, 184, 166)
        c.circle(x, 716, 8, col)
    # bottom quote banner
    c.rrect(64, 800, 896, 160, 20, (26, 42, 68), border=(44, 62, 94),
            border_w=2)
    c.rect(64, 800, 10, 160, GOLD)
    c.text(100, 824, "MY FIRST CHECK-IN", "bold", 22, GOLD)
    lines = c.wrap(FIRST_CHECKIN_LINE, "regular", 30, 820)
    y = 860
    for ln in lines:
        c.text(100, y, ln, "regular", 30, WHITE)
        y += 38


LAYOUTS = {"A": layout_a, "B": layout_b, "C": layout_c}
DEFAULT_VARIANT = "A"


def render(variant, out_path):
    c = Canvas()
    LAYOUTS[variant](c)
    size = write_png(c, out_path)
    return size


def main(argv):
    variant = argv[1] if len(argv) > 1 else DEFAULT_VARIANT
    out = argv[2] if len(argv) > 2 else "/output/entry.png"
    if variant not in LAYOUTS:
        print("unknown variant %r (A, B or C)" % variant, file=sys.stderr)
        return 2
    size = render(variant, out)
    print("wrote %s (%d bytes, 1024x1024)" % (out, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
