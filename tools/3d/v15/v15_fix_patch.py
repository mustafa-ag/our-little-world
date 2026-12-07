import sys
s=open(sys.argv[1]).read()
def R(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
# brighter moonlight and night fill so she's visible on the ground
R("sunI:.42,sun:0x9fb4ff,hemi:.09,exp:.9","sunI:.8,sun:0x9fb4ff,hemi:.26,exp:.9")
# Damac/Yas villa windows: less blown out at night under the new exposure
R("m.name==='TH_Win'?(on?1.3:.06):(on?5:1.2)","m.name==='TH_Win'?(on?1.1:.06):(on?2.2:1.2)")

# shop interiors and Frankfurt windows were blowing out under the night exposure
R("vec3 em=room*mix(.42,1.3,uNightF)*ao*(1.-mul)*(1.-topSh*.5);","vec3 em=room*mix(.42,.72,uNightF)*ao*(1.-mul)*(1.-topSh*.5);")
R("FW_Win:[.06,1.3],FW_Glow:[1.2,2.8]","FW_Win:[.06,.6],FW_Glow:[1.2,1.6]")
# a soft light that stays with Juju at night so she never disappears into the dark
R("function setNight(on){night=on;","function setNight(on){night=on;if(!window.JUJL){window.JUJL=new THREE.PointLight(0xffe2c0,0,14,1.6);scene.add(JUJL)}JUJL.intensity=on?7:0;")
R("skyFrame(P,dt);","skyFrame(P,dt);if(window.JUJL&&JUJL.intensity>0)JUJL.position.set(P.x,P.y+2.6,P.z);")
open(sys.argv[2],'w').write(s);print('fix ok')
