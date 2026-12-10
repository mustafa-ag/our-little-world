// ---------- v18 look: an optional cartoon grade over the whole picture (richer colour, soft bands, ink edges). Menu → Look ----------
const LOOK={on:true,pass:null};
{let pref='1';try{pref=localStorage.getItem('olw3d_look')??'1'}catch(e){}LOOK.on=pref==='1';
 LOOK.pass=new ShaderPass({uniforms:{tDiffuse:{value:null},uRes:{value:new THREE.Vector2(innerWidth,innerHeight)}},vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`uniform sampler2D tDiffuse;uniform vec2 uRes;varying vec2 vUv;
float L(vec2 o){return dot(texture2D(tDiffuse,vUv+o*1.4/uRes).rgb,vec3(.299,.587,.114));}
void main(){vec4 c=texture2D(tDiffuse,vUv);vec3 col=c.rgb;float l=dot(col,vec3(.299,.587,.114));
 col=clamp(mix(vec3(l),col,1.4),0.,1.);
 vec3 q=floor(col*7.+.5)/7.;col=mix(col,q,.4);
 col=pow(col,vec3(.93))*1.03;
 float a=L(vec2(-1.,-1.)),b=L(vec2(0.,-1.)),d=L(vec2(1.,-1.)),e=L(vec2(-1.,0.)),f=L(vec2(1.,0.)),g=L(vec2(-1.,1.)),h=L(vec2(0.,1.)),i=L(vec2(1.,1.));
 float gx=-a-2.*e-g+d+2.*f+i,gy=-a-2.*b-d+g+2.*h+i;float ed=smoothstep(.9,2.,sqrt(gx*gx+gy*gy));
 col=mix(col,col*vec3(.22,.18,.2),ed*.7);
 gl_FragColor=vec4(col,c.a);}`});
 LOOK.pass.enabled=LOOK.on;composer.addPass(LOOK.pass)}
function lookSet(on){LOOK.on=on;LOOK.pass.enabled=on;try{localStorage.setItem('olw3d_look',on?'1':'0')}catch(e){}}
function lookTick(){if(LOOK.on)LOOK.pass.uniforms.uRes.value.set(renderer.domElement.width,renderer.domElement.height)}
