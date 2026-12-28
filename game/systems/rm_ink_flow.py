"""Local wetting of a sheet of paper for one dice check."""

from heapq import heapify, heappop, heappush
from math import cos, sin, tau
from random import Random


SIZE = 104
WET_CELLS = 3650


def paper_grain(rng, spacing):
    # Interpolate patches of favourable fibres and pockets that resist wetting.
    knots = SIZE // spacing + 2
    values = [rng.random() for _ in range(knots * knots)]
    field = []
    for y in range(SIZE):
        row, fy = divmod(y, spacing)
        fy /= spacing
        fy = fy * fy * (3.0 - 2.0 * fy)
        for x in range(SIZE):
            col, fx = divmod(x, spacing)
            fx /= spacing
            fx = fx * fx * (3.0 - 2.0 * fx)
            k = row * knots + col
            a = values[k] + fx * (values[k + 1] - values[k])
            b = values[k + knots] + fx * (values[k + knots + 1] - values[k + knots])
            field.append(a + fy * (b - a))
    return field


def spread(seed):
    rng = Random(seed)
    fibre = paper_grain(rng, 8)
    broad = paper_grain(rng, 19)
    # A long film loses pressure along its fibres. This is a drag, with no stopping line.
    head_loss = [((v-SIZE//2)/27.0)**6 for v in range(SIZE)]
    resistance = []
    for i,(b,f) in enumerate(zip(broad,fibre)):
        drag = .62 + .85*b*b + 3.7*f**5
        loss = head_loss[i%SIZE] + head_loss[i//SIZE]
        resistance.append(drag + (.80 + .52*drag)*loss)
    # Ink goes round resistant fibre bundles while contact wets them through.
    cells = SIZE * SIZE
    bundle = [-1] * cells
    pin = [0.0] * cells
    hold = []
    turn = rng.random() * tau
    for n in range(5):
        angle = turn + (n + rng.uniform(-.28,.28)) * tau / 5
        radius = rng.uniform(13,23)
        cx,cy = SIZE/2 + radius*cos(angle), SIZE/2 + radius*sin(angle)
        rx,ry = rng.uniform(4,7),rng.uniform(4,7)
        hold.append(rng.uniform(7.0,12.0))
        skew = rng.uniform(-.6,.6)
        for y in range(int(cy-ry),int(cy+ry)+1):
            for x in range(int(cx-rx),int(cx+rx)+1):
                i = y*SIZE+x
                u,v = (x-cx)/rx,(y-cy)/ry
                core = 1.0-u*u-(v+skew*u)**2 + .35*(fibre[i]-.5)
                if core > 0.0:
                    bundle[i],pin[i] = n,16.0*core*core
    releases = [None]*len(hold)
    arrival = [float("inf")] * cells
    contacts = bytearray(cells)
    wet = bytearray(cells)
    # A dry guard outside the working sheet allows eight-neighbour transport.
    for n in range(SIZE):
        wet[n] = wet[cells-1-n] = wet[n*SIZE] = wet[n*SIZE+SIZE-1] = 1
    queue = []
    center = SIZE // 2
    for y in range(center-5, center+6):
        for x in range(center-10, center+11):
            if ((x-center)/10.0)**2 + ((y-center)/5.0)**2 <= 1.0:
                i = y*SIZE+x
                arrival[i] = 0.0
                queue.append((0.0, i))
    heapify(queue)
    steps = ((-1,1.0),(1,1.0),(-SIZE,1.06),(SIZE,1.06),
             (-SIZE-1,1.04),(-SIZE+1,1.04),(SIZE-1,1.04),(SIZE+1,1.04))
    order = []
    # A little dry paper beyond the last deposit gives the renderer a continuous shore.
    while queue and len(order) < WET_CELLS * 1.20:
        t, i = heappop(queue)
        if wet[i]:
            continue
        wet[i] = 1
        order.append(i)
        for offset, distance in steps:
            j = i + offset
            if wet[j]:
                continue
            contacts[j] += 1
            # A pocket approached by multiple wet neighbours fills faster.
            cost = distance * (resistance[i] + resistance[j]) / (1.85 + .16*contacts[j])
            k = bundle[j]
            if k >= 0:
                if releases[k] is None:
                    releases[k] = t + hold[k]
                cost += min(pin[j],max(0.0,releases[k]-t))
            offered = t + cost
            if offered < arrival[j]:
                arrival[j] = offered
                heappush(queue, (offered, j))
    stop = arrival[order[WET_CELLS-1]]
    footprint = order[:WET_CELLS]
    xs = [i % SIZE for i in footprint]
    ys = [i // SIZE for i in footprint]
    bounds = (min(xs),min(ys),max(xs)+1,max(ys)+1)
    # RGB is opaque data. Two channels carry the arrival time; blue is local paper resistance.
    data = bytearray(b'\xff\xff\x80') * cells
    for i in order:
        value = min(65535, round(32768 * arrival[i] / stop))
        data[3*i:3*i+3] = bytes((value >> 8, value & 255, round(fibre[i]*255)))
    return bytes(data), bounds
