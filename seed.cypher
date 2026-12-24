CREATE CONSTRAINT lokacija_naziv IF NOT EXISTS FOR (l:Lokacija) REQUIRE l.naziv IS UNIQUE;
CREATE POINT INDEX lokacija_koordinate IF NOT EXISTS FOR (l:Lokacija) ON (l.koordinate);
UNWIND [
 ['Tvrđava Kastel','znamenitost',44.7663,17.1905,'00:00-24:00','otvoreno',45],
 ['Trg Krajine','znamenitost',44.7724,17.1911,'00:00-24:00','otvoreno',15],
 ['Hram Hrista Spasitelja','vjerski objekat',44.7729,17.1923,'07:00-19:00','zatvoreno',20],
 ['Ferhadija džamija','vjerski objekat',44.7679,17.1880,'09:00-17:00','zatvoreno',20],
 ['Arnaudija džamija','vjerski objekat',44.7640,17.1885,'09:00-17:00','zatvoreno',15],
 ['Katedrala sv. Bonaventure','vjerski objekat',44.7766,17.1950,'08:00-19:00','zatvoreno',20],
 ['Banski dvor','kultura',44.7718,17.1932,'08:00-22:00','zatvoreno',30],
 ['Muzej savremene umjetnosti RS','muzej',44.7755,17.1943,'10:00-19:00','zatvoreno',60],
 ['Muzej Republike Srpske','muzej',44.7758,17.1932,'08:00-18:00','zatvoreno',60],
 ['Narodno pozorište RS','kultura',44.7744,17.1926,'09:00-21:00','zatvoreno',30],
 ['Dječije pozorište RS','kultura',44.7737,17.1947,'09:00-19:00','zatvoreno',30],
 ['Narodna i univerzitetska biblioteka RS','kultura',44.7715,17.1938,'08:00-20:00','zatvoreno',30],
 ['Cineplexx Palas','zabava',44.7702,17.1918,'10:00-23:00','zatvoreno',120],
 ['Gradska tržnica','kupovina',44.7709,17.1855,'07:00-17:00','zatvoreno',30],
 ['Delta Planet','kupovina',44.7781,17.1973,'09:00-22:00','zatvoreno',60],
 ['Gospodska ulica','šetnja',44.7733,17.1903,'00:00-24:00','otvoreno',20],
 ['Park Petar Kočić','park',44.7742,17.1907,'00:00-24:00','otvoreno',20],
 ['Park Mladen Stojanović','park',44.7778,17.1993,'00:00-24:00','otvoreno',40],
 ['Gradski stadion','sport',44.7682,17.1897,'08:00-20:00','otvoreno',20],
 ['Sportska dvorana Borik','sport',44.7747,17.2079,'08:00-22:00','zatvoreno',45],
 ['Univerzitetski grad','šetnja',44.7760,17.2085,'00:00-24:00','otvoreno',30],
 ['Gradski most na Vrbasu','znamenitost',44.7672,17.1945,'00:00-24:00','otvoreno',10],
 ['Zeleni most','znamenitost',44.7625,17.1925,'00:00-24:00','otvoreno',10],
 ['Banj brdo','priroda',44.7480,17.1800,'00:00-24:00','otvoreno',90],
 ['Trapistički samostan Marija Zvijezda','vjerski objekat',44.8045,17.2065,'09:00-17:00','zatvoreno',45],
 ['Plaža Abacija','priroda',44.7590,17.1870,'08:00-20:00','otvoreno',60],
 ['Restoran Kazamat','restoran',44.7666,17.1914,'09:00-23:00','zatvoreno',60],
 ['Restoran Mala stanica','restoran',44.7784,17.1979,'07:00-23:45','zatvoreno',60],
 ['Akvana','zabava',44.7815,17.2075,'10:00-19:00','otvoreno',120],
 ['Krupa na Vrbasu','priroda',44.6155,17.1475,'00:00-24:00','otvoreno',90]
] AS r
MERGE (l:Lokacija {naziv: r[0]})
SET l.koordinate = point({latitude: r[2], longitude: r[3]}),
    l.radno_vrijeme = r[4], l.tip = r[5], l.trajanje = r[6],
    l.otvara = toInteger(substring(r[4],0,2))*60 + toInteger(substring(r[4],3,2)),
    l.zatvara = toInteger(substring(r[4],6,2))*60 + toInteger(substring(r[4],9,2))
MERGE (k:Kategorija {naziv: r[1]})
MERGE (l)-[:PRIPADA]->(k);
