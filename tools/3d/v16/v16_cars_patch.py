# v16 cars: procedural shaped cars (sedan/suv/hatch/coupe + taxis), instanced parked & traffic cars, spinning/steering wheels, lamps at night.
# Anchors (each asserted unique):
#  A1 "car=mkCar(0xf4f4f2);scene.add(car);"  -> her car becomes cvHerCar (coupe + headlight spot)
#  A2 "||mkCar(paints[i%paints.length]);"     -> traffic uses trafficCarV16 (instanced bodies)
#  A3 "parkedCars(city);streetV15("           -> parkedCarsV16
#  A4 code block inserted immediately before "// ---------- Story: people, quests, places"
# mkCar and setNight are reassigned inside the block (other callers: Oadby driveways, Yas villa, food trucks).
import sys,os
s=open(sys.argv[1]).read()
code=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'v16_cars','cars_v16.js')).read()
def R(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
R("car=mkCar(0xf4f4f2);scene.add(car);","car=cvHerCar(0xf4f4f2);scene.add(car);")
R("||mkCar(paints[i%paints.length]);","||trafficCarV16(paints[i%paints.length],i);")
R("parkedCars(city);streetV15(","parkedCarsV16(city);streetV15(")
A="// ---------- Story: people, quests, places"
R(A,code+"\n"+A)
open(sys.argv[2],'w').write(s);print('cars ok')
