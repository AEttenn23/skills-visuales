#version 450
// Holograma LED en relieve. Version GLSL del rasterizador (scripts/fotograma/ras.c) usado en la escena.
// Se aplica a una malla cuya cara base es la pared: uv = posicion en la pared, vSale = metros que sale.
// La malla se desplaza en el vertex shader: P = pared(uv) + normalPared * vSale.
layout(location=0) in vec2 vUV;        // 0..1 en la pared
layout(location=1) in float vSale;     // metros hacia fuera
layout(location=2) in vec3 vN;         // normal, espacio de la pared: x derecha, y abajo, z hacia fuera
layout(location=3) in vec3 vVista;     // direccion superficie -> camara, mismo espacio
layout(location=0) out vec4 salida;
layout(binding=0) uniform sampler2D sVisual;    // el visual, en sRGB
layout(binding=1) uniform U {
  vec2  uTam;        // tamano de la pared en metros
  float uPaso;       // separacion entre LED en metros (0.0095)
  float uTiempo;     // segundos
  float uGanancia;   // emision (2.2 - 3.4)
  float uTrama;      // 0..1, cuanto se ven los puntos (pared 1.0, personaje 0.5)
  float uContacto;   // 0..1, fuerza del toque
  vec2  uMano;       // uv de la mano
};
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
void main(){
  vec2 m=vUV*uTam;
  // glitch solo alrededor del contacto: filas enteras de LED desplazadas
  float d=length((vUV-uMano)*uTam), cerca=uContacto*exp(-d*d/.09);
  float fila=floor(m.y/(uPaso*3.0));
  float salto=step(.72,h21(vec2(fila,floor(uTiempo*18.0))))*(h21(vec2(fila,7.0))-.5)*.16;
  m.x+=salto*cerca;
  vec2 celda=floor(m/uPaso), f=fract(m/uPaso)-.5;
  // un color por LED: se muestrea el centro de la celda, nunca el pixel
  vec3 c=pow(texture(sVisual,(celda+.5)*uPaso/uTam).rgb,vec3(2.2))*uGanancia;
  // punto con borde suave segun su tamano en pantalla: de lejos se funde y no hace muare
  float aa=clamp(fwidth(m.x/uPaso)+fwidth(m.y/uPaso),.02,2.0);
  float punto=1.0-smoothstep(.40-.10-aa*.5,.40+aa*.5,length(f));
  float trama=mix(1.0,.22+1.75*punto,uTrama*(1.0-smoothstep(.45,1.2,aa)));
  // volumen: la emision se modela como si la luz viniera de fuera y de arriba, y el canto brilla
  float cuerpo=clamp(vSale/.12,0.0,1.0);
  vec3 N=normalize(vN), V=normalize(vVista);
  float luz=max(dot(N,normalize(vec3(-.55,-.35,.75))),0.0);
  float modela=mix(1.0,.07+1.75*pow(luz,1.9),cuerpo);
  float canto=cuerpo*pow(1.0-max(dot(N,V),0.0),3.0)*1.5;
  // pantalla usada: modulos de 35 LED con tolerancia, juntas y LED muertos (solo en la pared)
  vec2 mod_=floor(celda/35.0); float pared=1.0-cuerpo;
  float tol=1.0+(h21(mod_)-.5)*.18; if(h21(mod_+31.0)>.965)tol*=.05;
  vec2 j=step(mod(celda,35.0),vec2(.5)); float junta=mix(1.0,.4,max(j.x,j.y));
  float vivo=step(.0006,h21(celda+3.0));
  c*=mix(1.0,tol*junta*vivo,pared);
  // desgarro donde el volumen arranca de la pared + resplandor del corte
  float jag=h21(vec2(fila,1.0))*.10; if(cuerpo>0.0&&vSale>.001&&vSale<jag)discard;
  c+=vec3(.75,.05,.06)*exp(-vSale/.035)*step(.001,vSale);
  salida=vec4(c*trama*(modela+canto)+vec3(.006),1.0);   // LINEAL: bloom y etalonaje despues
}
