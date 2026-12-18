import sys
import time


def simulate(n, a, steps, vector):
    size = n*n
    w = [float(i % 17) for i in range(size)]
    dest = [0.] * size
    grass = [1.] * size
    energy = [10.] * a
    pos = [(j*7919+j%13) % size for j in range(a)]
    if vector:
        import numpy as np
        w = np.array(w).reshape(n, n)
        grass = np.ones(size)
    pairs = 0
    start = time.perf_counter()
    for t in range(steps):
        rain = int(t % 5 == 0)
        if vector:
            m = .5*w + .125*(np.roll(w, 1, 0) + np.roll(w, -1, 0)
                             + np.roll(w, 1, 1) + np.roll(w, -1, 1)) + rain
            w = .95*m
            grass = .97*grass + .02*m.ravel()
        else:
            for i in range(size):
                left = i-1 if i % n else i+n-1
                right = i+1 if i % n != n-1 else i-n+1
                m = .5*w[i] + .125*(w[i-n]+w[(i+n)%size]+w[left]+w[right]) + rain
                dest[i] = .95*m
                grass[i] = .97*grass[i]+.02*m
            w, dest = dest, w
        count = [0]*size
        for j, p in enumerate(pos):
            q = (p+n) % size
            if grass[q] > grass[p]:
                pos[j] = p = q
            bite = min(.1, grass[p])
            grass[p] -= bite
            energy[j] += bite-.05
            pairs += count[p]
            count[p] += 1
    elapsed = time.perf_counter()-start
    if vector:
        w = w.ravel()
    check = 0.
    for i in range(size):
        check += (1+i%31)*(w[i]+3*grass[i])
    for j in range(a):
        check += (1+j%19)*(energy[j]+pos[j])
    print(elapsed, float(check), pairs)


for _ in range(4):
    simulate(*map(int, sys.argv[1:4]), 'numpy' in sys.argv)
