#version 450
layout(location=0) in vec2 uv;         // rejilla densa, 3 vertices por LED como minimo
layout(location=0) out vec2 vUV; layout(location=1) out float vSale; layout(location=2) out vec3 vN; layout(location=3) out vec3 vVista;
layout(binding=2) uniform sampler2D sRelieve;   // profundidad 0..1 ya recortada a la figura
layout(binding=3) uniform W { mat4 uProyVista; vec4 uO; vec4 uU; vec4 uV; vec4 uNp; vec4 uCam; vec4 uTamSale; }; // uTamSale.xy = tamano, .z = metros que sale
float R(vec2 q){float t=clamp((texture(sRelieve,q).r-.30)/.70,0.0,1.0);return uTamSale.z*(.38*pow(clamp(t/.10,0.0,1.0),.6)+.62*pow(t,1.05));}
void main(){
  vec2 T=uTamSale.xy, e=vec2(.004)/T; vUV=uv; vSale=R(uv);
  float dx=(R(uv+vec2(e.x,0))-R(uv-vec2(e.x,0)))/.008, dy=(R(uv+vec2(0,e.y))-R(uv-vec2(0,e.y)))/.008;
  vN=normalize(vec3(-dx,-dy,1.0));
  vec3 P=uO.xyz+uU.xyz*uv.x*T.x+uV.xyz*uv.y*T.y+uNp.xyz*vSale, v=uCam.xyz-P;
  vVista=vec3(dot(v,uU.xyz),dot(v,uV.xyz),dot(v,uNp.xyz));
  gl_Position=uProyVista*vec4(P,1.0);
}
