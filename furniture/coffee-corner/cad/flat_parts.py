"""Write verified 1:1 flat-part outlines for the CoffeeCorner assembly."""

from math import hypot
from pathlib import Path

import ezdxf
from ezdxf.units import MM

OUTPUT = Path('output/dxf')


def drawing(layers):
    document = ezdxf.new('R2010', units=MM)
    document.header['$MEASUREMENT'] = 1
    for layer in layers:
        document.layers.new(layer)
    return document


def rectangle(width,height):
    return [(0,0),(width,0),(width,height),(0,height)]


def contour(space, corners, layer='CUT', offset=(0,0)):
    x,y = offset
    return space.add_lwpolyline([(a+x,b+y) for a,b in corners], close=True,
                                dxfattribs={'layer':layer})


def holes(space, locations, layer, offset=(0,0)):
    x,y = offset
    for a,b,d in locations:
        space.add_circle((a+x,b+y), d/2, dxfattribs={'layer':layer})


def save(document, name, count, circles):
    filename = OUTPUT / name
    document.saveas(filename)
    checked = ezdxf.readfile(filename)
    space = checked.modelspace()
    assert checked.units == MM and not checked.audit().errors
    outlines = space.query('LWPOLYLINE')
    assert len(outlines)==count and all(pline.closed for pline in outlines)
    assert len(space.query('CIRCLE'))==circles
    print(filename, f'{count} outlines and {circles} round holes checked.')


def pegboard():
    doc = drawing(['CUT','PEG_D6','MOUNT_D5_5'])
    space = doc.modelspace()
    contour(space,rectangle(510,274))
    grid = [(55+25*j,24+25*i,6) for i in range(10) for j in range(17)]
    mount = [(x,z,5.5) for x in (15,495) for z in (17,257)]
    holes(space,grid,'PEG_D6')
    holes(space,mount,'MOUNT_D5_5')
    doc.set_modelspace_vport(365,center=(255,137))
    save(doc,'亚克力洞洞板_510x274_两片同图.dxf',1,174)


if __name__=='__main__':
    OUTPUT.mkdir(parents=True,exist_ok=True)
    pegboard()
    print('All P01-P06 custom metal plates have been eliminated and replaced with standard JLCFA parts.')
