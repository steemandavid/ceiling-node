// Ceiling node v4: houder voor print en sirene in een plafondgat van 70 mm
// z = 0 is de achterkant van de print, z loopt omhoog het gat in. x en y zoals in het vooraanzicht van de print.
// Maten van de sirene: gemeten op foto's met schaalkaart (ca. +/- 0,5 mm) en met de schuifmaat van David.
include <printgaten.scad>
$fn=96;
deel="alles";            // "beker", "deksel", "pasringen", "alles", "model", "doorsnede"
// --- maten om bij te stellen ---
gat_d=70;                // plafondgat
kooi_r=33.25;            // grootste straal van alles in het gat (1,75 mm speling rondom)
// veerarmen: raken een gat van 68 tot 72 mm. Klemt het te los of te vast: veer_r of veer_d aanpassen.
veer_r=36.6;             // buitenstraal van een ontspannen arm (gat = 35)
veer_d=1.6;              // dikte van een arm
// haakjes in de geluidsgaten
haak_x=[23.2,28.8]; haak_d=1.5; haak_over=1.1; print_d=1.6;
sirene_rand=52.3;        // witte rand (volgens de pasringen)
sirene_breed=54.4;       // zwarte behuizing, ZONDER montagelip (volgens de pasringen)
sirene_h=48.5;           // zonder schuimpad, gemeten
schuim=2;                // dikte van het schuimpad op de achterkant van de sirene
schuim_druk=1;           // zoveel wordt het schuim ingedrukt als het deksel op de palen vastzit
steunrand=1.2;           // breedte van de rand waarop de sirene steunt (eerste draft: 2.4)
doorgang_y=14;           // binnen +/- deze y is er geen steunrand: vrije doorgang naar de geluidskanalen
rand_boring=52.4;        // binnenmaat rond de witte rand (pasringen: 52.3 spant, 52.4 past losjes)
romp_boring=54.6;        // binnenmaat rond de zwarte behuizing (pasringen: 54.2 veel te strak, 54.8 te groot)
pir_top=14.5;            // vlakke plaat achter de PIR-module (eerste draft: 16.5). Onderdelen van de PIR: tot ca. 9,3 mm achter haar print
pir_print=5.0;           // achterkant van de PIR-print, waar de vingers duwen
mond_speling=0.2;        // speling van de geluidskanalen in de print, per kant (eerste draft: 0.3, aan de PIR-kant 0.6)
schroef_kern=2.6;        // gat waarin een M3x12 zijn eigen draad snijdt (te stroef: 2.7, te los: 2.5)
// --- afgeleid ---
wand=1.6; vloer=2;
zitting=pir_top+10.5;              // hoogte waarop de rand van de sirene rust
beker_r=28.2;
paal_ri=romp_boring/2;
paal_a=[22,158,202,338]; paal_sr=30.6; paal_top=zitting+sirene_h+schuim-schuim_druk;
deksel_z=paal_top;       // het deksel rust op de palen en drukt het schuim in
kabel_ri=27.6; deksel_h=3; // binnenrand van de kabelopeningen, dikte van het deksel
function pol(r,a)=[r*cos(a),r*sin(a)];
module sector(r,a0,a1){ n=24; polygon(concat([[0,0]],[for(i=[0:n]) pol(r,a0+(a1-a0)*i/n)])); }
module boog(r0,r1,a0,a1){ intersection(){ difference(){circle(r1);circle(r0);} sector(r1*1.5,a0,a1);} }

// ===== 1a. Veerarm: loopt van een paal in een boog naar buiten; onderrand schuin, dus zonder steun te printen =====
module veer(a,s){ // a = hoek van de paal, s = richting
  nt=28; nz=16; z0v=zitting+1; z1v=zitting+46; boogl=46;
  function th(i)=a+s*(7+boogl*i/nt);
  function zb(i)=z0v+(z1v-12-z0v)*i/nt;                          // onderrand stijgt naar het vrije uiteinde
  function z(i,k)=zb(i)+(z1v-zb(i))*k/nz;
  function f(i)=let(u=i/nt) u<0.85 ? sin(u/0.85*90) : 1-0.25*pow((u-0.85)/0.15,2);   // uiteinde licht naar binnen
  function top(z)=z>z1v-6 ? 1-0.75*(z-(z1v-6))/6 : 1;            // bovenaan smaller: glijdt vlot in het gat
  function ro(i,k)=33.2+(veer_r-33.2)*f(i)*top(z(i,k));
  function p(i,k,d)=[(ro(i,k)-d)*cos(th(i)),(ro(i,k)-d)*sin(th(i)),z(i,k)];
  m=nz+1; N=(nt+1)*m;
  pts=concat([for(i=[0:nt],k=[0:nz]) p(i,k,0)],[for(i=[0:nt],k=[0:nz]) p(i,k,veer_d)]);
  function q(A,B,C,D)=s>0?[[A,B,C],[A,C,D]]:[[C,B,A],[D,C,A]];
  fc=concat([for(i=[0:nt-1],k=[0:nz-1]) each q(i*m+k,i*m+k+1,(i+1)*m+k+1,(i+1)*m+k)],
            [for(i=[0:nt-1],k=[0:nz-1]) each q(N+i*m+k,N+(i+1)*m+k,N+(i+1)*m+k+1,N+i*m+k+1)],
            [for(i=[0:nt-1]) each q(i*m,(i+1)*m,N+(i+1)*m,N+i*m)],
            [for(i=[0:nt-1]) each q(i*m+nz,N+i*m+nz,N+(i+1)*m+nz,(i+1)*m+nz)],
            [for(k=[0:nz-1]) each q(k,N+k,N+k+1,k+1)],
            [for(k=[0:nz-1]) each q(nt*m+k,nt*m+k+1,N+nt*m+k+1,N+nt*m+k)]);
  polyhedron(pts,fc,convexity=6);
}
// ===== 1b. Haakje in het uiteinde van een geluidsgat =====
module per_haak() for(sx=[-1,1],sy=[-1,1]) scale([sx,sy,1]) children();
module haak() translate([haak_x[0],0,0]) rotate([90,0,90]) linear_extrude(haak_x[1]-haak_x[0])
  polygon([[12-haak_d,pir_top+1],[12,pir_top+1],[12,-print_d-0.15],[12.3+haak_over,-print_d-0.15],[12.3+haak_over,-print_d-0.4],[12+0.2,haak_z],[12-haak_d,haak_z]]);
mond_z=-print_d+0.05;    // geluidskanaal eindigt gelijk met de voorkant van de print
haak_z=-print_d-1.6;     // enkel de haakjes steken uit
// ===== 2. Sirenebeker met geluidskanalen (print met de printkant op het bed) =====
function mond_x(uit)=uit==-mond_speling ? 16.9+mond_speling : 16.6+(0.6-uit);   // kant van de PIR
module mond(o,uit){ // opening in de print, groter gemaakt; binnenkant blijft vrij van de PIR-module
  intersection(){ offset(delta=uit) polygon(o); union(){translate([mond_x(uit),-40])square([40,80]); translate([-40-mond_x(uit),-40])square([40,80]);} circle(uit>0?kooi_r:kooi_r-1.1); } }
module beide(uit){ mond(opening_l,uit); mond(opening_r,uit); }
z0=0;
module beker(){
  difference(){
    union(){
      // mondstuk: loopt door de geluidsgaten in de print
      translate([0,0,mond_z]) linear_extrude(-mond_z+0.1) beide(-mond_speling);
      // kanalen tegen de print
      translate([0,0,z0]) linear_extrude(pir_top+vloer-z0) beide(0.6);
      // trechter naar de ronde rand van de sirene
      hull(){ translate([0,0,pir_top]) linear_extrude(vloer) hull() beide(0.6);
              translate([0,0,zitting-1]) cylinder(r=beker_r,h=1); }
      translate([0,0,zitting-1]) cylinder(r=beker_r,h=7.5);
      // palen voor het deksel
      for(a=paal_a) paal(a);
      // dichte wand tussen de twee palen aan elke kant
      for(s=[0,180]) rotate(s) difference(){ union(){ translate([0,0,zitting-1]) linear_extrude(paal_top-zitting+1) boog(paal_ri,paal_ri+3,-20,20);
          hull(){ translate([0,0,zitting+1]) linear_extrude(0.1) boog(26.8,paal_ri+3,-20,20); translate([0,0,pir_top-1]) linear_extrude(0.1) boog(26,28.5,-20,20); } }
        translate([0,0,zitting]) cylinder(r=rand_boring/2,h=80); }
      veer(paal_a[0],1); veer(paal_a[1],-1); veer(paal_a[2],1); veer(paal_a[3],-1);
      // vingers die de PIR-module tegen de print houden
      for(s=[0,180]) rotate(s) translate([14.2,-2,pir_print]) cube([3.5,4,3]);
    }
    for(a=paal_a) schroefgat(a);
    // binnenkant van de kanalen
    translate([0,0,mond_z-1]) linear_extrude(pir_top+vloer-mond_z+2) beide(-1.5);
    translate([0,0,1]) linear_extrude(pir_top+vloer) beide(-0.7);
    // vrijmaken van de haakjes: sleuven opzij en ruimte erachter
    per_haak() { for(x=[haak_x[0]-0.7,haak_x[1]]) translate([x,8,mond_z-1]) cube([0.7,8,pir_top-mond_z+1]);
      translate([haak_x[0]-0.7,8,mond_z-1]) cube([haak_x[1]-haak_x[0]+1.4,8,pir_top-mond_z+1]); }
    // binnenkant van de trechter
    difference(){
      union(){ trechter_in(rand_boring/2-steunrand);
        intersection(){ trechter_in(rand_boring/2); translate([-50,-doorgang_y,0]) cube([100,2*doorgang_y,100]); } }
      splitser();
    }
    translate([0,0,zitting]) cylinder(r=rand_boring/2,h=20);   // zitting van de sirene
  }
  per_haak() haak();
}
module trechter_in(rr) hull(){ translate([0,0,pir_top+vloer-0.5]) linear_extrude(0.5) hull() beide(-0.7);
              translate([0,0,zitting-0.5]) cylinder(r=rr,h=0.6); }
module splitser(){ // dak boven de PIR: verdeelt het geluid links en rechts
  rotate([90,0,0]) linear_extrude(80,center=true) polygon([[-17.7,0],[17.7,0],[17.7,pir_top+vloer],[1,zitting-2.5],[-1,zitting-2.5],[-17.7,pir_top+vloer]]); }
module schroefgat(a){ // in de hele beker uitgespaard, ook in de wanden en armen ernaast
  translate(concat(pol(paal_sr,a),[paal_top-13])) cylinder(d=schroef_kern,h=20,$fn=24);
  translate(concat(pol(paal_sr,a),[paal_top-0.6])) cylinder(d1=schroef_kern,d2=3.6,h=0.7,$fn=24); }
module paal(a){
  difference(){
    union(){
      translate([0,0,zitting+1]) linear_extrude(paal_top-zitting-1) boog(paal_ri,kooi_r,a-10,a+10);
      translate([0,0,zitting-1]) linear_extrude(9) boog(26.8,kooi_r,a-10,a+10);   // stevig vast aan de beker
      // schuine aanzet vanaf de trechter
      hull(){ translate([0,0,zitting+1]) linear_extrude(0.1) boog(paal_ri-1,kooi_r,a-10,a+10);
              translate([0,0,pir_top-1]) linear_extrude(0.1) boog(26,min(kooi_r,28.5),a-8,a+8); }
    }
    translate([0,0,zitting]) cylinder(r=rand_boring/2,h=80);
  }
}

// ===== 3. Deksel: houdt de sirene in de beker (plat op het bed printen) =====
module deksel(){
  translate([0,0,deksel_z]) difference(){
    cylinder(r=kooi_r,h=deksel_h);
    for(a=paal_a) translate(concat(pol(paal_sr,a),[-1])) cylinder(d=3.4,h=10,$fn=32);
    // kabelopeningen: twee brede bogen, voor en achter, over 84 graden tot aan de rand
    for(m=[90,270]) translate([0,0,-1]) linear_extrude(10) boog(kabel_ri,kooi_r+5,m-42,m+42);
    // sleuven voor een kabelbinder, aan beide kabelopeningen
    for(s=[-1,1],t=[0,180]) rotate(t) translate([s*5.5-0.9,20.5,-1]) cube([1.8,4.5,10]);
    // minder materiaal
    translate([0,0,-1]) cylinder(r=9,h=10);
  }
}

// ===== Namaak-onderdelen, enkel om te tonen en om botsingen na te kijken =====
module m_print(){ translate([0,0,-1.6]) linear_extrude(1.6) difference(){ circle(50); polygon(opening_l);polygon(opening_r);polygon(lensgat);polygon(sleuf1);polygon(sleuf2);} }
module m_achter(){ // klemmen, C1, C4, pinheader (hoogtes boven de print)
  for(b=[[-20.1,-13.1,13.6,20.6],[-11.8,-4.9,13.6,20.6],[4.9,11.8,13.6,20.6],[13.1,20.1,13.6,20.6],[6.6,13.5,-20.6,-13.6]]) translate([b[0],b[2],0]) cube([b[1]-b[0],b[3]-b[2],8.8]);
  translate([-3.9,13,0]) cube([7.8,2.6,8.6]);
  for(x=[-18.6,18.6]) translate([x-3.3,-22.1,0]) cube([6.6,6.6,7.8]); }
module m_pir(){ translate([0,0,-9]) cylinder(d=22.8,h=12); translate([-16.2,-12.05,3.4]) cube([32.4,24.1,1.6]); for(x=[-13.6,13.6],y=[-9.6,9.5]) translate([x,y,5]) cylinder(d=4.6,h=9.3); }
module m_sirene(){ translate([0,0,zitting]) { cylinder(d=sirene_rand,h=9); translate([0,0,8.9]) cylinder(d=53,h=3.5); translate([0,0,12]) cylinder(d=sirene_breed,h=16.5); translate([0,0,28]) cylinder(d=53.4,h=sirene_h-28); translate([0,0,sirene_h]) cylinder(d=42,h=schuim-schuim_druk); } }
// ===== Pasringen: welke binnenmaat past het best rond de sirene? R = witte rand, B = zwarte behuizing =====
module pasring(d,t){ difference(){ union(){ cylinder(d=d+3.2,h=4); translate([-9,d/2+0.6,0]) cube([18,8,2]); } translate([0,0,-1]) cylinder(d=d,h=6); }
  translate([0,d/2+5.1,1.9]) linear_extrude(0.9) text(t,size=3.6,halign="center",valign="center",font="DejaVu Sans:style=Bold"); }
module pasringen(){ m=[["R",52.1],["R",52.2],["R",52.3],["B",53.4],["B",53.6],["B",53.8],["B",54.0],["B",54.2]];   // tweede set
  for(i=[0:7]) translate([(i%3)*63,floor(i/3)*71,0]) pasring(m[i][1],str(m[i][0],floor(m[i][1]),".",round((m[i][1]-floor(m[i][1]))*10))); }
module m_gat(){ difference(){ cylinder(d=130,h=95); translate([0,0,-1]) cylinder(d=gat_d,h=95);} }

module alles(){ color("#4f8fc0") beker(); color("#e08a3c") deksel(); }
module onderdelen(){ color("#f4f4f4") m_print(); color("#3f9f55") m_achter(); color("#cfc9a8") m_pir(); color("#c03030") m_sirene(); }
if(deel=="geen") {}
else if(deel=="beker") translate([0,0,-haak_z]) beker();
else if(deel=="deksel") translate([0,0,-deksel_z]) deksel();
else if(deel=="pasringen") pasringen();
else if(deel=="alles") alles();
else if(deel=="model") { alles(); onderdelen(); }
else if(deel=="doorsnede") difference(){ union(){alles(); onderdelen();} translate([-100,0,-50]) cube(300); }
else if(deel=="doorsnede_y") difference(){ union(){alles(); onderdelen();} translate([0,-100,-50]) cube(300); }
echo(totaal_boven_print=deksel_z+deksel_h+3);   // met schroefkoppen van hoogstens 3 mm
